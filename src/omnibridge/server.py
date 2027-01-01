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

INSTRUCTIONS = """OmniBridge containment mode: live model access is disabled.
Use cad_apps for the static supported-app catalogue and cad_skill for reference
only. No live availability checks, scripts, modifications or screenshots are
permitted through MCP until project-bound authorization is implemented and
verified. A client's permission prompt is not a server-side authorization gate.
"""

mcp = MCPServer("OmniBridge", instructions=INSTRUCTIONS)

_COMMON_SKILL = "_common"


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
    except KeyError as error:
        raise ToolError(str(error.args[0])) from None
    header = (f"# {found.name}\n\nLive model access is disabled. Reference only; "
              f"scripts below are not authorized by MCP.\n\nApp id: `{found.id}`. "
              f"Script language: {found.language}.\n\n")
    return header + _skill_text(found.skill_name) + "\n\n" + _skill_text(_COMMON_SKILL)


@mcp.tool(annotations=ToolAnnotations(title="Disabled: live read", readOnlyHint=True,
                                      openWorldHint=False))
async def cad_read(app: str, code: str, timeout_s: int = 120, instance: int | None = None) -> str:
    """Live script access is disabled during containment."""
    raise ToolError("Live model access is disabled: script execution is unavailable through MCP.")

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


def serve(transport: str = "stdio", host: str = "127.0.0.1", port: int = 8765) -> None:
    if transport != "stdio":
        raise ValueError("Containment mode permits only stdio MCP transport.")
    mcp.run(transport="stdio")
