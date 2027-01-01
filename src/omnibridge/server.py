"""The OmniBridge MCP server: five tools, every app."""
from __future__ import annotations

import json
from importlib import resources

try:  # mcp 2.x
    from mcp.server.mcpserver import Image, MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as MCPServer, Image
    from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations

from .registry import APPS, find
from .synthetic_aec import QueryDenied, SyntheticSession, valid_batch_targets

INSTRUCTIONS = """OmniBridge containment mode: live model access is disabled.
Use cad_apps for the static supported-app catalogue and cad_skill for reference
only. No live availability checks, scripts, modifications or screenshots are
permitted through MCP until project-bound authorization is implemented and
verified. Explicit operator startup grants permit only built-in fictional
synthetic reads; use cad_read operation=list_projects to discover granted fixtures.
No native CAD access is enabled. A client's permission prompt is not authorization.
"""

_COMMON_SKILL = "_common"
_synthetic_session: SyntheticSession | None = None

# Validate at the raw registered-tool boundary before the SDK's permissive
# argument coercion/validation (which can include caller data in its errors).
# Exact types deliberately exclude bool from integer fields.
_OPTIONAL_TEXT = (str, type(None))
_OPTIONAL_INT = (int, type(None))
_WIRE_FIELDS = {
    "cad_apps": ({"only_available": (bool,)}, frozenset()),
    "cad_skill": ({"app": (str,)}, frozenset({"app"})),
    "cad_read": ({"app": (str,), "code": (str,), "timeout_s": (int,), "instance": _OPTIONAL_INT,
                  "operation": _OPTIONAL_TEXT, "project_id": _OPTIONAL_TEXT, "revision": _OPTIONAL_TEXT,
                  "targets": (list, type(None))},
                 frozenset({"app"})),
    "cad_modify": ({"app": (str,), "code": (str,), "summary": (str,), "timeout_s": (int,),
                    "instance": _OPTIONAL_INT}, frozenset({"app", "code"})),
    "cad_screenshot": ({"app": (str,), "width": (int,), "height": (int,), "instance": _OPTIONAL_INT},
                       frozenset({"app"})),
}


class _StrictMCPServer(MCPServer):
    async def call_tool(self, name, arguments, *args, **kwargs):
        schema = _WIRE_FIELDS.get(name) if type(name) is str else None
        if schema is None or type(arguments) is not dict:
            if name == "cad_read" and _synthetic_session is not None:
                _synthetic_session.record_wire_denial()
            raise ToolError("Tool request denied.")
        fields, required = schema
        if (not required.issubset(arguments)
                or any(key not in fields or type(value) not in fields[key]
                       for key, value in arguments.items())
                or (name == "cad_read" and arguments.get("targets") is not None
                    and not valid_batch_targets(arguments["targets"]))):
            if name == "cad_read" and _synthetic_session is not None:
                _synthetic_session.record_wire_denial()
            raise ToolError("Tool request denied.")
        return await super().call_tool(name, arguments, *args, **kwargs)


mcp = _StrictMCPServer("OmniBridge", instructions=INSTRUCTIONS)


def _skill_text(name: str) -> str:
    return resources.files("omnibridge").joinpath("skills", f"{name}.md").read_text("utf-8")


def _dump(value) -> str:
    return json.dumps(value, ensure_ascii=False, indent=1, default=str)


@mcp.tool(annotations=ToolAnnotations(title="List static CAD capabilities", readOnlyHint=True,
                                      idempotentHint=True, openWorldHint=False))
async def cad_apps(only_available: bool = False) -> str:
    """List static app capabilities; live availability is not checked."""
    if only_available:
        return _dump([])
    return _dump([{"id": app.id, "name": app.name, "state": "not checked",
                   "live_access": False} for app in APPS])

@mcp.tool(annotations=ToolAnnotations(title="Read an app's scripting guide", readOnlyHint=True,
                                      idempotentHint=True, openWorldHint=False))
async def cad_skill(app: str) -> str:
    """Return the scripting guide for one app: language, predefined names, units,
    how to return data, common recipes and traps. Reference only during containment."""
    try:
        found = find(app)
    except KeyError:
        raise ToolError("Application request denied.") from None
    header = (f"# {found.name}\n\nLive model access is disabled. Reference only; "
              f"scripts below are not authorized by MCP.\n\nApp id: `{found.id}`. "
              f"Script language: {found.language}.\n\n")
    return header + _skill_text(found.skill_name) + "\n\n" + _skill_text(_COMMON_SKILL)


@mcp.tool(annotations=ToolAnnotations(title="Read granted synthetic AEC fixtures", readOnlyHint=True,
                                      openWorldHint=False))
async def cad_read(app: str, code: str = "", timeout_s: int = 120, instance: int | None = None,
                   operation: str | None = None, project_id: str | None = None,
                   revision: str | None = None, targets: list[dict[str, str]] | None = None) -> str:
    """Read explicitly granted fictional projects; no scripts, ports or live CAD.

    Use app=archicad and operation=list_projects for grants. Project queries are
    project_summary, element_counts and ifc_readiness (illustrative only); include
    exact project_id and revision. batch_readiness requires exactly two distinct
    granted project/revision objects in targets. audit_summary returns a bounded local trail.
    """
    session = _synthetic_session
    if session is None:
        raise ToolError("Live model access is disabled: script execution is unavailable through MCP.")
    try:
        return _dump(session.query(app=app, code=code, timeout_s=timeout_s, instance=instance,
                                   operation=operation, project_id=project_id, revision=revision, targets=targets))
    except QueryDenied as error:
        raise ToolError(str(error)) from None


@mcp.tool(annotations=ToolAnnotations(title="Disabled: model modification",
                                      readOnlyHint=False, destructiveHint=True,
                                      openWorldHint=False))
async def cad_modify(app: str, code: str, summary: str = "", timeout_s: int = 300,
                     instance: int | None = None) -> str:
    """Model modification is disabled during containment."""
    raise ToolError("Live model access is disabled: modification is unavailable through MCP.")

@mcp.tool(annotations=ToolAnnotations(title="Disabled: viewport capture", readOnlyHint=True,
                                      openWorldHint=False))
async def cad_screenshot(app: str, width: int = 1280, height: int = 800,
                         instance: int | None = None) -> Image:
    """Viewport capture is disabled during containment."""
    raise ToolError("Live model access is disabled: screenshot capture is unavailable through MCP.")

def supported_ids() -> list[str]:
    return [app.id for app in APPS]


def serve(transport: str = "stdio", host: str = "127.0.0.1", port: int = 8765,
          synthetic_projects: tuple[str, ...] = ()) -> None:
    global _synthetic_session
    if transport != "stdio":
        raise ValueError("Containment mode permits only stdio MCP transport.")
    if _synthetic_session is not None:
        raise ValueError("Synthetic session is already active.")
    _synthetic_session = SyntheticSession(synthetic_projects) if synthetic_projects else None
    try:
        mcp.run(transport="stdio")
    finally:
        _synthetic_session = None
