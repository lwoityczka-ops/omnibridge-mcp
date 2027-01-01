# OmniBridge MCP

> **AEC synthetic-only branch:** MCP defaults to containment (static catalogue and guides). Explicit local startup grants enable structured read queries against two built-in fictional projects only. Live availability, native models, arbitrary scripts, modifications, screenshots and network transports remain disabled. The original lower-level desktop adapters and privileged terminal commands are not protected by the MCP boundary; do not expose them to autonomous agents or use client models. Historical installation and app documentation below is reference only.

**One MCP server. Every scriptable CAD, BIM and 3D app. Any AI model.**

OmniBridge lets Claude, ChatGPT, Gemini, Cursor, Copilot or a local model work inside
the design software on your PC: read the model, draw, edit, check, and look at the
result. It speaks the [Model Context Protocol](https://modelcontextprotocol.io), so any
MCP client can use it.

```
 Claude / ChatGPT / Gemini / Cursor / local model
                    |  MCP (stdio or HTTP)
              OmniBridge server            5 tools, the same for every app
                    |
   +----------------+-----------------+----------------------+
   | in-app bridge  | automation      | the app's own channel|
   | (script runs   | (COM / .NET /   | (pyRevit Routes,     |
   |  inside)       |  JSON API)      |  Unreal remote exec) |
   +----------------+-----------------+----------------------+
   Blender, Rhino,   AutoCAD, SOLIDWORKS,  Revit, Unreal
   3ds Max, SketchUp Archicad, Navisworks,
   FreeCAD, Maya ... Inventor, Tekla ...
```

## The idea

pyRevit gave Revit a door for scripts. Tapir did the same for Archicad. OmniBridge
applies that one principle everywhere: **do not wrap each app in hundreds of fixed
tools; give the model a way to run a short script in the app, and a guide for writing
that script well.**

So the server has five tools, whatever the app:

| Tool | What it does |
|---|---|
| `cad_apps` | Lists static supported capabilities; no live availability check |
| `cad_skill` | Returns local reference documentation only |
| `cad_read` | Typed read-only queries of explicitly granted synthetic fixtures; all live scripts rejected |
| `cad_modify` | Disabled: rejects all modification requests |
| `cad_screenshot` | Disabled: rejects all viewport capture requests |

MCP client approval prompts are not server-enforced authorization. No live operation is available during containment.

## Supported apps

"Tested" means the authors ran it end to end. Everything else is written against the
vendor's documented API and needs a first real run: please report what you find.

| App | How it connects | Script language | Status |
|---|---|---|---|
| **AutoCAD** (+ Civil 3D, Plant 3D, Map 3D, MEP) | COM automation, nothing to install | Python | **Tested** (AutoCAD 2024) |
| BricsCAD, ZWCAD, GstarCAD, nanoCAD | COM automation (AutoCAD-compatible) | Python | Untested |
| **Revit** | pyRevit extension (Routes) | Python (Revit API) | **Tested** (Revit 2026) |
| **Archicad** | JSON API + Tapir add-on | Python + `ac` helper | **Tested** (Archicad 29) |
| **Navisworks** Manage / Simulate | COM automation (legacy API) | Python | Experimental |
| **Rhino** 7 / 8 / 9 + Grasshopper | in-app Python bridge | Python | Untested |
| **3ds Max** 2021+ | in-app pymxs bridge | Python + MAXScript | Untested |
| **SketchUp** 2021+ | in-app Ruby bridge | Ruby | Untested |
| **Blender** 3.2+ | add-on | Python (bpy) | **Tested** (Blender 5.2) |
| FreeCAD 0.21+ | Mod folder bridge | Python | Untested |
| Autodesk Fusion | add-in | Python (adsk) | Untested |
| **SOLIDWORKS** | COM automation, nothing to install | Python | **Tested** (SOLIDWORKS 2025) |
| Inventor, CATIA V5, Solid Edge | COM automation | Python | Untested |
| MicroStation | COM automation | Python | Untested |
| Tekla Structures | Open API through pythonnet | Python | Untested |
| ETABS, SAP2000, Robot | COM automation | Python | Untested |
| Maya, Cinema 4D, Houdini | in-app Python bridge | Python | Untested |
| **Unreal Engine 5** | built-in Python remote execution | Python | **Tested** (UE 5.8) |
| QGIS 3.28+ / 4 | plugin | Python (PyQGIS) | Untested |

**Not possible today** (no scripting interface of any kind): Twinmotion, Lumion,
D5 Render, Enscape, Shapr3D, Plasticity, AutoCAD LT (no external automation),
Navisworks Freedom. Vectorworks, Allplan and NX only allow in-process plug-ins and are
on the roadmap.

## Install

Needs Windows and Python 3.10+ ([uv](https://docs.astral.sh/uv/) recommended).

```bash
uv tool install git+https://github.com/ayoubmep/omnibridge-mcp
```

or from a clone:

```bash
pip install -e .
```

Check what it can see:

```bash
omnibridge apps
```

### Connect your AI client

```bash
omnibridge config claude-desktop
```

prints the exact snippet for your machine. Replace the name with `claude-code`,
`cursor`, `vscode`, `gemini`, `codex`, `lmstudio`, `chatgpt` or `all`.
Details and caveats per client: [docs/clients.md](docs/clients.md).

### Connect your apps

Apps driven by automation (AutoCAD, SOLIDWORKS, Archicad, Tekla ...) need nothing:
start the app and open a file.

Apps that need a bridge inside them get it with one command:

```bash
omnibridge install blender
```

Use `rhino`, `3dsmax`, `sketchup`, `freecad`, `fusion`, `maya`, `c4d`, `houdini`,
`qgis`, `revit`, or `all` for every app found on the PC. The command does the whole
setup and prints each step; then restart the app. Running it again changes nothing.

- **Revit:** installs pyRevit if it is missing (winget, or the signed installer from
  pyRevit's GitHub releases), attaches it to every installed Revit, registers the
  OmniBridge extension folder and turns on the Routes server.
- **Blender:** finds `blender.exe` (Program Files, Steam, PATH, or `OMNIBRIDGE_BLENDER`
  for an unpacked zip), creates the settings folder of a Blender that was never
  started, copies the add-on and enables it in the saved preferences.
- **QGIS:** copies the plugin and switches it on in each profile.
- The others copy their files where the app loads them at startup. Rhino is the one
  app that still needs a hand: paste the startup line the command prints.

`omnibridge uninstall <app>` removes the files and undoes the registration (it
disables the Blender add-on, makes pyRevit forget the extension folder); it never
uninstalls pyRevit itself.

## Try it — synthetic only

On an isolated no-CAD development machine, run the reviewed local project using stdio:

```sh
omnibridge serve --synthetic-project synthetic-pavilion
```

Repeat `--synthetic-project synthetic-studio` to grant the other built-in fixture. No flags means containment; there is no client-side way to grant another project. Use `cad_read` with `app=archicad`, `operation=list_projects`, empty or omitted `code`, no instance or timeout override. Then query `project_summary`, `element_counts` or `ifc_readiness` with the returned `project_id` and exact `revision`. `audit_summary` returns the prior 128 or fewer sanitized events; the audit read itself is recorded after its snapshot. All results are explicitly fictional, and readiness indicators do not validate IFC or professional compliance. With both fixture grants explicitly enabled, `cad_read` also supports `operation=batch_readiness` and `targets=[{"project_id":"synthetic-pavilion","revision":"pav-r1"},{"project_id":"synthetic-studio","revision":"studio-r2"}]`. Omit top-level project or revision fields (explicit JSON null is equivalent to omission). Exactly two distinct authorized targets are required; any invalid target denies the entire batch before result computation. Results preserve per-project summary, counts and illustrative readiness; no live instance discovery or adapter execution occurs. End the process to discard grants and audit records. Do not connect desktop models or use the historical [prompt examples](examples/prompts.md) in this profile.

## Safety

- **Containment is active:** MCP permits static catalogue and guide queries over stdio, plus explicitly granted synthetic-only structured read queries. HTTP, SSE, live scripting, modification and viewport capture remain disabled.
- **Privileged adapters remain:** lower-level bridge endpoints and local terminal commands have not been hardened by this increment. They can run arbitrary code and must not be exposed to autonomous agents. Do not connect real client models or enable network routes.
- **No implied authorization:** a local token, undo transaction, or client approval prompt does not enforce read-only operation or project-bound permission.
- **Future release gates:** structured operation allowlists, project identity, explicit grants, recovery verification, and independent desktop/security acceptance are still required.

## How it works

- [docs/protocol.md](docs/protocol.md): the wire protocol and how to add an app (about
  60 lines of code for an app with a Python console).
- [docs/prior-art.md](docs/prior-art.md): the existing MCP servers for each app, the
  vendors' own servers, and how OmniBridge differs. If one app is all you need, one of
  those dedicated servers may suit you better.
- [docs/status.md](docs/status.md): exactly what has been tested, and on what.

## Credits

OmniBridge stands on the ideas of [pyRevit](https://github.com/pyrevitlabs/pyRevit),
[Tapir](https://github.com/ENZYME-APD/tapir-archicad-automation),
[blender-mcp](https://github.com/ahujasid/blender-mcp),
[rhinomcp](https://github.com/jingcheng-chen/rhinomcp) and the many projects listed in
[docs/prior-art.md](docs/prior-art.md). No code from them is included.

## License

MIT. See [LICENSE](LICENSE).
