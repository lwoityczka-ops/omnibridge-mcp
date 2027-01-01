"""Synthetic regression tests of untrusted MCP containment; no CAD apps."""
import asyncio
import json

import pytest

from omnibridge import adapters, server


@pytest.fixture(autouse=True)
def no_desktop(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("live adapter reached from containment MCP")
    for name in ("execute", "screenshot", "all_status"):
        monkeypatch.setattr(adapters, name, forbidden)


@pytest.mark.parametrize("tool,kwargs", [
    ("cad_read", {"app": "archicad", "code": "result = 1"}),
    ("cad_read", {"app": "revit", "code": ""}),
    ("cad_modify", {"app": "archicad", "code": "result = 1"}),
    ("cad_modify", {"app": "unknown", "code": ""}),
    ("cad_screenshot", {"app": "blender"}),
])
def test_live_tools_deny_before_adapter(tool, kwargs):
    with pytest.raises(server.ToolError, match="disabled"):
        asyncio.run(getattr(server, tool)(**kwargs))


def test_static_catalogue_does_not_claim_live_availability():
    rows = json.loads(asyncio.run(server.cad_apps()))
    archicad = next(row for row in rows if row["id"] == "archicad")
    assert archicad == {"id": "archicad", "name": "Archicad", "state": "not checked", "live_access": False}
    assert json.loads(asyncio.run(server.cad_apps(only_available=True))) == []


def test_guide_warns_live_access_is_disabled():
    result = asyncio.run(server.cad_skill("archicad"))
    assert "Live model access is disabled" in result
    assert "Archicad" in result


@pytest.mark.parametrize("transport", ["http", "streamable-http", "sse", "invalid"])
def test_network_transport_rejected_before_listener(monkeypatch, transport):
    def forbidden(*args, **kwargs):
        pytest.fail("MCP network listener attempted")
    monkeypatch.setattr(server.mcp, "run", forbidden)
    with pytest.raises(ValueError, match="stdio"):
        server.serve(transport=transport)


def test_stdio_server_still_starts(monkeypatch):
    calls = []
    monkeypatch.setattr(server.mcp, "run", lambda **kwargs: calls.append(kwargs))
    server.serve()
    assert calls == [{"transport": "stdio"}]


def test_cli_network_transport_denial_is_clean(capsys):
    from omnibridge import cli
    assert cli.main(["serve", "--transport", "http"]) == 2
    assert "stdio" in capsys.readouterr().err


def test_registered_tools_over_local_stdio():
    """Exercise the real MCP boundary in a subprocess, not a handler mock."""
    import sys
    from pathlib import Path
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def check():
        root = Path(__file__).resolve().parents[1]
        params = StdioServerParameters(command=sys.executable,
            args=["-m", "omnibridge", "serve"],
            env={"PYTHONPATH": str(root / "src"), "OTEL_SDK_DISABLED": "true"})
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                assert {t.name for t in (await session.list_tools()).tools} == {
                    "cad_apps", "cad_skill", "cad_read", "cad_modify", "cad_screenshot"}
                for name, args, denied in [
                    ("cad_apps", {}, False),
                    ("cad_skill", {"app": "archicad"}, False),
                    ("cad_read", {"app": "archicad", "code": "result = 1"}, True),
                    ("cad_modify", {"app": "revit", "code": "result = 1"}, True),
                    ("cad_screenshot", {"app": "blender"}, True),
                ]:
                    result = await session.call_tool(name, args)
                    assert getattr(result, "is_error", getattr(result, "isError", None)) is denied, name
    asyncio.run(check())
