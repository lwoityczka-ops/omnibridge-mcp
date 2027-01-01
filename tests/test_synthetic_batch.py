"""No native CAD: test two explicitly granted fictional projects."""
import asyncio
import json
import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from omnibridge import server, adapters

P = {"project_id": "synthetic-pavilion", "revision": "pav-r1"}
S = {"project_id": "synthetic-studio", "revision": "studio-r2"}
GRANTS = (P["project_id"], S["project_id"])
SENTINEL = "untrusted-caller-value"


@pytest.fixture(autouse=True)
def no_desktop(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("native adapter used")
    for name in ("execute", "screenshot", "all_status"):
        monkeypatch.setattr(adapters, name, forbidden)


def run_session(monkeypatch, grants, scenario):
    monkeypatch.setattr(server.mcp, "run", lambda **kw: scenario())
    server.serve(synthetic_projects=grants)


def query(operation="batch_readiness", **kw):
    return json.loads(asyncio.run(server.cad_read(app="archicad", operation=operation, **kw)))


def test_batch_keeps_projects_separate_in_requested_order(monkeypatch):
    def scenario():
        result = query(targets=[S, P])
        assert result["synthetic"] and result["operation"] == "batch_readiness"
        assert [r["project_id"] for r in result["results"]] == [S["project_id"], P["project_id"]]
        studio, pavilion = result["results"]
        assert studio["revision"] == S["revision"] and pavilion["revision"] == P["revision"]
        assert studio["summary"]["element_count"] == 4
        assert pavilion["summary"]["element_count"] == 6
        assert studio["counts"] == {"Wall": 3, "Slab": 1}
        assert pavilion["counts"] == {"Wall": 4, "Door": 1, "Window": 1}
        assert studio["readiness"]["missing_identity"] == 1
        assert pavilion["readiness"]["missing_classification"] == 1
        assert pavilion["readiness"]["validation_status"] == "not validated"
        assert query("audit_summary")["events"] == [
            {"sequence": 1, "operation": "batch_readiness", "outcome": "allowed"}]
    run_session(monkeypatch, GRANTS, scenario)


@pytest.mark.parametrize("targets", [
    None, [], [P], [P, S, P], [P, P], [P, {**S, "revision": SENTINEL}],
    [P, {**S, "project_id": SENTINEL}], [P, {**S, "extra": SENTINEL}],
    [P, {"project_id": S["project_id"]}], [P, {**S, "revision": True}],
    [P, SENTINEL], {"first": P, "second": S}, [P, {**S, "revision": "x" * 65}],
])
def test_malformed_or_unauthorized_targets_deny_entire_batch(monkeypatch, targets):
    def scenario():
        with pytest.raises(server.ToolError, match="denied") as error:
            query(targets=targets)
        assert SENTINEL not in str(error.value)
        assert query("audit_summary")["events"] == [
            {"sequence": 1, "operation": "batch_readiness", "outcome": "denied"}]
    run_session(monkeypatch, GRANTS, scenario)


def test_second_ungranted_target_never_returns_first(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("result computation before all targets are authorized")
    monkeypatch.setattr(server.SyntheticSession, "_project_result", staticmethod(forbidden))
    def scenario():
        with pytest.raises(server.ToolError, match="denied"):
            query(targets=[P, S])
    run_session(monkeypatch, (P["project_id"],), scenario)


def test_stale_second_target_never_computes_first(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("result computation before revision validation")
    monkeypatch.setattr(server.SyntheticSession, "_project_result", staticmethod(forbidden))

    def scenario():
        with pytest.raises(server.ToolError, match="denied"):
            query(targets=[P, {**S, "revision": "stale"}])
    run_session(monkeypatch, GRANTS, scenario)


@pytest.mark.parametrize("kw", [
    {"project_id": P["project_id"]}, {"revision": P["revision"]},
    {"code": SENTINEL}, {"instance": 19723}, {"timeout_s": 1},
    {"operation": "list_projects"},
])
def test_mixed_or_privileged_requests_fail(monkeypatch, kw):
    def scenario():
        with pytest.raises(server.ToolError, match="denied"):
            query(targets=[P, S], **kw)
    run_session(monkeypatch, GRANTS, scenario)


def test_batch_disabled_without_startup_grants():
    with pytest.raises(server.ToolError, match="disabled"):
        query(targets=[P, S])


def is_error(result):
    return getattr(result, "is_error", getattr(result, "isError", None))


def test_actual_stdio_rejects_nested_coercion_and_extra_fields():
    async def check():
        root = Path(__file__).resolve().parents[1]
        params = StdioServerParameters(command=sys.executable,
            args=["-m", "omnibridge", "serve", "--synthetic-project", GRANTS[0],
                  "--synthetic-project", GRANTS[1]],
            env={"PYTHONPATH": str(root / "src"), "OTEL_SDK_DISABLED": "true"})
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as client:
                await client.initialize()
                base = {"app": "archicad", "operation": "batch_readiness"}
                for invalid in [
                    [P, {**S, "revision": 123}], [P, {**S, "extra": SENTINEL}],
                    [P, {**S, "revision": {"private": SENTINEL}}],
                    [P, S, P], [P, SENTINEL], {"first": P, "second": S}
                ]:
                    result = await client.call_tool("cad_read", {**base, "targets": invalid})
                    assert is_error(result) is True
                    assert SENTINEL not in str(result.content)
                result = await client.call_tool("cad_read", {**base, "targets": [P, S]})
                assert is_error(result) is False
                assert len(json.loads(result.content[0].text)["results"]) == 2
                audit = await client.call_tool("cad_read", {"app": "archicad", "operation": "audit_summary"})
                text = audit.content[0].text
                assert SENTINEL not in text
                events = json.loads(text)["events"]
                assert len(events) == 7 and events[-1]["outcome"] == "allowed"
                assert all(e["outcome"] == "denied" for e in events[:-1])
    asyncio.run(check())
