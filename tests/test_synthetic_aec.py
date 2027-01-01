"""Synthetic project grants and constrained reads. Never access actual CAD apps."""
import asyncio
import json
import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from omnibridge import adapters, server

PAVILION = "synthetic-pavilion"
STUDIO = "synthetic-studio"


@pytest.fixture(autouse=True)
def no_desktop(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("live adapter called by synthetic query")
    for name in ("execute", "screenshot", "all_status"):
        monkeypatch.setattr(adapters, name, forbidden)


def run_in_session(monkeypatch, grants, scenario):
    def run(**kwargs):
        scenario()
    monkeypatch.setattr(server.mcp, "run", run)
    server.serve(synthetic_projects=grants)


def query(operation, **kwargs):
    return json.loads(asyncio.run(server.cad_read(app="archicad", operation=operation, **kwargs)))


def test_granted_listing_counts_and_readiness(monkeypatch):
    def scenario():
        listed = query("list_projects")
        assert listed["synthetic"] is True
        assert listed["projects"] == [{"project_id": PAVILION, "revision": "pav-r1", "name": "Fictional Garden Pavilion"}]
        scope = {"project_id": PAVILION, "revision": "pav-r1"}
        summary = query("project_summary", **scope)
        assert summary["project_id"] == PAVILION and summary["revision"] == "pav-r1"
        assert summary["synthetic"] is True and summary["units"] == "m" and summary["element_count"] == 6
        counts = query("element_counts", **scope)
        assert counts["counts"] == {"Wall": 4, "Door": 1, "Window": 1}
        readiness = query("ifc_readiness", **scope)
        assert readiness["missing_identity"] == 0
        assert readiness["missing_classification"] == 1
        assert readiness["missing_quantity"] == 1
        assert readiness["validation_status"] == "not validated"
    run_in_session(monkeypatch, (PAVILION,), scenario)


def test_explicit_two_grants_do_not_mix_projects(monkeypatch):
    def scenario():
        assert [p["project_id"] for p in query("list_projects")["projects"]] == [PAVILION, STUDIO]
        assert query("element_counts", project_id=STUDIO, revision="studio-r2")["counts"] == {"Wall": 3, "Slab": 1}
        assert query("element_counts", project_id=PAVILION, revision="pav-r1")["counts"] == {"Wall": 4, "Door": 1, "Window": 1}
    run_in_session(monkeypatch, (PAVILION, STUDIO), scenario)


@pytest.mark.parametrize("args", [
    {"operation": "element_counts", "project_id": STUDIO, "revision": "studio-r2"},
    {"operation": "element_counts", "project_id": PAVILION, "revision": "stale"},
    {"operation": "element_counts", "project_id": PAVILION},
    {"operation": "element_counts", "project_id": "private-project", "revision": "pav-r1"},
    {"operation": "list_projects", "project_id": PAVILION},
    {"operation": "unknown-private-command"},
    {"operation": "list_projects", "code": "private-script"},
    {"operation": "list_projects", "instance": 19723},
    {"operation": "list_projects", "timeout_s": 1},
    {"operation": "list_projects", "app": "revit"},
])
def test_denials_do_not_echo_request(monkeypatch, args):
    def scenario():
        with pytest.raises(server.ToolError, match="denied") as error:
            asyncio.run(server.cad_read(**({"app": "archicad"} | args)))
        assert "private" not in str(error.value) and STUDIO not in str(error.value)
    run_in_session(monkeypatch, (PAVILION,), scenario)


def test_audit_is_bounded_sanitized_and_session_local(monkeypatch):
    def first():
        for _ in range(135):
            with pytest.raises(server.ToolError):
                query("private-secret-script-identifier", code="private-script")
        query("list_projects")
        audit = query("audit_summary")
        assert len(audit["events"]) == 128
        assert audit["events"][-1]["outcome"] == "allowed"
        assert audit["events"][-1]["operation"] == "list_projects"
        assert audit["events"][0]["sequence"] > 1
        assert "private" not in json.dumps(audit)
        assert set(audit["events"][0]) == {"sequence", "operation", "outcome"}
    run_in_session(monkeypatch, (PAVILION,), first)
    with pytest.raises(server.ToolError, match="disabled"):
        query("list_projects")
    run_in_session(monkeypatch, (STUDIO,), assert_empty_audit)


def assert_empty_audit():
    assert query("audit_summary")["events"] == []


@pytest.mark.parametrize("grants", [("unknown-fixture",), (PAVILION, PAVILION)])
def test_invalid_startup_grant_refused(monkeypatch, grants):
    monkeypatch.setattr(server.mcp, "run", lambda **kwargs: pytest.fail("opened with invalid grants"))
    with pytest.raises(ValueError, match="grant"):
        server.serve(synthetic_projects=grants)


def _is_error(response):
    # MCP 1.x uses isError; 2.x renamed the Python attribute to is_error.
    return getattr(response, "is_error", getattr(response, "isError", False))


def test_actual_stdio_synthetic_boundary():
    async def check():
        root = Path(__file__).resolve().parents[1]
        params = StdioServerParameters(command=sys.executable,
            args=["-m", "omnibridge", "serve", "--synthetic-project", PAVILION],
            env={"PYTHONPATH": str(root / "src"), "OTEL_SDK_DISABLED": "true"})
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                assert {t.name for t in (await session.list_tools()).tools} == {
                    "cad_apps", "cad_skill", "cad_read", "cad_modify", "cad_screenshot"}
                response = await session.call_tool("cad_read", {"app": "archicad", "operation": "list_projects"})
                assert not _is_error(response)
                listed = json.loads(response.content[0].text)
                assert [p["project_id"] for p in listed["projects"]] == [PAVILION]
                result = await session.call_tool("cad_read", {"app": "archicad", "operation": "element_counts", "project_id": PAVILION, "revision": "pav-r1"})
                assert not _is_error(result)
                assert json.loads(result.content[0].text)["counts"] == {"Wall": 4, "Door": 1, "Window": 1}
                sentinel = "synthetic-sentinel-123"
                for invalid in [
                    {"app": "archicad", "operation": "list_projects", "unexpected": sentinel},
                    {"app": "archicad", "operation": "list_projects", "timeout_s": sentinel},
                    {"app": "archicad", "operation": "list_projects", "timeout_s": "120"},
                    {"app": "archicad", "operation": {"bogus": sentinel}},
                    {"app": "archicad", "operation": "list_projects", "instance": True},
                ]:
                    rejected = await session.call_tool("cad_read", invalid)
                    assert _is_error(rejected), invalid
                    assert sentinel not in str(rejected.content)
                rejected = await session.call_tool("cad_skill", {"app": sentinel})
                assert _is_error(rejected) and sentinel not in str(rejected.content)
                audit_response = await session.call_tool("cad_read", {"app": "archicad", "operation": "audit_summary"})
                audit = json.loads(audit_response.content[0].text)
                assert sum(e == {"sequence": e["sequence"], "operation": "unknown", "outcome": "denied"} for e in audit["events"]) >= 5
                assert sentinel not in str(audit)
                for tool, args in [
                    ("cad_read", {"app":"archicad", "operation":"element_counts", "project_id":STUDIO, "revision":"studio-r2"}),
                    ("cad_read", {"app":"archicad", "operation":"list_projects", "code":"result=1"}),
                    ("cad_modify", {"app":"archicad", "code":"result=1"}),
                    ("cad_screenshot", {"app":"archicad"}),
                ]:
                    assert _is_error(await session.call_tool(tool, args)), tool
    asyncio.run(check())


def test_session_cleanup_on_transport_failure(monkeypatch):
    def interrupted(**kwargs):
        assert query("list_projects")["projects"][0]["project_id"] == PAVILION
        raise RuntimeError("synthetic interruption")
    monkeypatch.setattr(server.mcp, "run", interrupted)
    with pytest.raises(RuntimeError, match="synthetic interruption"):
        server.serve(synthetic_projects=(PAVILION,))
    with pytest.raises(server.ToolError, match="disabled"):
        query("list_projects")
