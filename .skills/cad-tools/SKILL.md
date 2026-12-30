---
name: CAD Tools
description: Comprehensive CAD/CAM engineering skill for AI agents: iterative Q4 SIMP topology optimization with Factor of Safety verification, 5-station 3D Part Studio (section planes, exploded assemblies, 3D caliper measurement, spatial pin annotations, printer build plate nesting, real binary STL/3MF/OBJ exports), multi-format CAD intake, FreeCAD socket and headless automation, parametric 3D modeling, OpenSCAD CSG compilation, CadQuery and build123d Python script modeling, cadcraft precision 2D drafting with DXF interchange and sheet plotting, Pali Ijo headless BREP modeling, and PhysCAD MCP driven CAD/CAM.
version: 21
target: .skills/cad-tools
keywords:
  - cad-tools
  - cad
  - generative-design
  - topology-optimization
  - build-plate-nesting
  - fea-stress
  - additive-manufacturing
  - 3d-modeling
  - step-files
  - stl
  - parametric-design
  - openscad
  - cadquery
  - csg-modeling
  - freecad
  - partdesign
  - b-rep
  - opencascade
  - sketcher
  - headless-cad
  - 3mf
  - manufacturing-audit
  - cadcraft
  - precision-drafting
  - dxf-interchange
  - drawing-audit
  - sheet-plotting
  - palicad
  - pali-ijo
  - physcad
---
​‌‍# CAD Tools Skill

A power-user engineering skill that equips AI agents with deep CAD/CAM capabilities across the full design-to-manufacture pipeline. Featuring iterative Q4 SIMP topology optimization with structural Factor of Safety verification, a 5-station 3D Part Studio, native FreeCAD socket and headless automation, parametric OpenSCAD CSG compilation, CadQuery and `build123d` OpenCASCADE scripting, cloud-based generative B-Rep generation via the Zoo API, desktop COM automation for AutoCAD/ZWCAD/GstarCAD, and a multi-format export pipeline (STEP, STL, DXF, 3MF, glTF, native FCStd), this skill is a complete engineering companion for autonomous technical workflows.

---

## Conceptual Architecture

```
User Prompt / Engineering Specification
    │
    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        CAD Tools Skill Router                          │
│                                                                        │
│  ┌──────────────────────────────┐  ┌────────────────────────────────┐  │
│  │  Iterative Q4 SIMP Topo &    │  │   FreeCAD AI Connector         │  │
│  │  Meter Engine (SIMP / FEA)   │  │   (Streamable HTTP / SSE /     │  │
│  │  (scripts/topo_engine.py)    │  │    Headless STDIO Bridge)      │  │
│  └──────────────┬───────────────┘  └───────────────┬────────────────┘  │
│                 │                                  │                   │
│  ┌──────────────▼───────────────┐  ┌───────────────▼────────────────┐  │
│  │   Interactive 3D WebGL       │  │   PartDesign B-Rep Engine      │  │
│  │   Sandbox (sandbox/index)    │  │   (Bodies, Sketches, Pads,     │  │
│  │   (Real-time Mesh Morphing)  │  │    Pockets, Lofts, Revolve)    │  │
│  └──────────────┬───────────────┘  └───────────────┬────────────────┘  │
│                 │                                  │                   │
│  ┌──────────────▼───────────────┐  ┌───────────────▼────────────────┐  │
│  │   Code-as-CAD Modeling       │  │   Cloud Generative CAD         │  │
│  │   (build123d / OpenCASCADE)  │  │   (Zoo / KittyCAD Text-to-CAD) │  │
│  └──────────────┬───────────────┘  └───────────────┬────────────────┘  │
│                 │                                  │                   │
│  ┌──────────────▼───────────────┐  ┌───────────────▼────────────────┐  │
│  │   Desktop COM Automation     │  │   JSON Interoperability Engine │  │
│  │   (AutoCAD/ZWCAD/GstarCAD)   │  │   (Parametric JSON Schemas)    │  │
│  └──────────────┬───────────────┘  └───────────────┬────────────────┘  │
│                 │                                  │                   │
│  ┌──────────────▼───────────────┐  ┌───────────────▼────────────────┐  │
│  │   Precision 2D Drafting      │  │   Sheet Plot & Drawing Audit   │  │
│  │   (cadcraft CLI / MCP)       │  │   (Layouts, CTB/STB, PDF)      │  │
│  └──────────────┬───────────────┘  └───────────────┬────────────────┘  │
│                 │                                  │                   │
│  ┌──────────────▼───────────────┐  ┌───────────────▼────────────────┐  │
│  │   Pali Ijo BREP Kernel       │  │   PhysCAD MCP CAD/CAM          │  │
│  │   (pali_ijo CLI / JSON)      │  │   (Model / Draw / Toolpath)    │  │
│  └──────────────┬───────────────┘  └───────────────┬────────────────┘  │
│                 │                                  │                   │
│  ┌──────────────▼──────────────────────────────────▼────────────────┐  │
│  │                    Multi-Format Export Pipeline                  │  │
│  │         STEP ↔ STL ↔ DXF ↔ 3MF ↔ glTF ↔ OBJ ↔ FCStd              │  │
│  └──────────────────────────────────┬───────────────────────────────┘  │
│                                     │                                  │
│  ┌──────────────────────────────────▼───────────────────────────────┐  │
│  │       Quality Assurance & Additive Manufacturing Verification    │  │
│  │    (trimesh Watertightness, DMLS Overhangs, Depowdering Voids)   │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────┘
    │
    ▼
 Deliverables: Engineering STEP + DMLS/SLS 3MF + CNC DXF + Visual Renders + BOM
```

---

## Section 1: Iterative Q4 SIMP Topology Optimization & Structural Verification

Topology optimization computes optimal material layout directly from applied service loads, boundary supports, and material properties using Solid Isotropic Material with Penalization (SIMP). Unlike heuristic sliders, `scripts/topo_engine.py` performs real finite element equilibrium solves (`K(rho) U = F`) and computes Factor of Safety (`FS`) against effective material yield strength.

### Solver Pipeline (`scripts/topo_engine.py`)
* **Element Formulation:** Exact bilinear Q4 plane-stress element stiffness matrix (`8x8`, `nu = 0.3`, 2x2 Gauss quadrature).
* **Linear Solver:** Jacobi-preconditioned Conjugate Gradient (`PCG`) displacement solver with warm-started iterations.
* **Filtering & Update:** Spatial sensitivity filter (`r_min`) suppressing checkerboard artifacts plus Optimality Criteria (`OC`) Lagrange bisection enforcing the target volume fraction (`Vf`).
* **Stress & Verdict:** Element Von Mises stress computed from `B * u_e` and plane-stress `D` (98th percentile stress reported to suppress point-load corner singularities). Verdicts classify results strictly as `PASS` (`FS >= target_FS`), `WARN` (`1.10 <= FS < target_FS`), or `FAIL` (`FS < 1.10`).
* **FDM Anisotropy & Infill Knockdowns:** For anisotropic polymers (`PLA+`, `PETG`, `ABS/ASA`, `PA12-CF`), applies cellular infill scaling for modulus and yield plus build orientation knockdown (`xy_flat`, `angled_45`, `z_upright`).

CLI usage:
```bash
# Run iterative Q4 SIMP topology optimization
python .skills/cad-tools/scripts/topo_engine.py --load-case cantilever_tip --material al10 --load 1800 --volume-fraction 0.45 --target-fs 1.5

# Auto-solve for the minimum volume fraction achieving target Factor of Safety
python .skills/cad-tools/scripts/topo_engine.py --load-case l_bracket --material petg --infill 40 --orientation z_upright --load 450 --target-fs 1.5 --auto-solve-fs --json

# Run built-in physics verification tests
python .skills/cad-tools/scripts/topo_engine.py --self-test
```

### Multi-Format CAD Intake (`scripts/cad_intake.py`)
```bash
python .skills/cad-tools/scripts/cad_intake.py part.step --json
python .skills/cad-tools/scripts/cad_intake.py --self-test
```

### Engineering Caveats
Always report that the built-in solver provides a 2D plane-stress linear-elastic single-part estimate. It does not model buckling, dynamic impact, fatigue, joint friction, or temperature creep. Safety-critical or load-bearing physical parts must undergo dedicated 3D FEA and physical testing.

---

### Additive Manufacturing Design Rules (DMLS / SLS / FDM)

Organic generative geometries require specific additive manufacturing considerations:

* **Self-Supporting Overhang Rule (45-Degree Threshold):** Surfaces oriented at angles greater than 45 degrees relative to the vertical build axis require sacrificial support structures in DMLS metal printing. The Topo engine favors self-supporting arch trajectories.
* **Depowdering Escape Channels:** Hollow interior chambers (such as internal bone cores) must include at least two escape ports (minimum diameter 3.0mm) to evacuate unsintered metal powder during post-processing.
* **Minimum Feature Thickness:** Thin struts must maintain a minimum diameter of 1.2mm for DMLS (aluminum/titanium) and 0.8mm for SLS (nylon) to prevent thermal distortion and recoater blade collision during printing.
* **Thermal Residual Stress Relief:** Massive solid blocks adjacent to thin organic struts experience thermal gradient stress during laser sintering. Smooth transition fillets (radius $\ge 2.0\text{mm}$) must be applied to all structural junctions.

---

## Section 2: 5-Station Interactive 3D Part Studio

The skill bundles a unified browser-native 3D workbench at `.skills/cad-tools/templates/studio.html` (live server mode via `scripts/workbench_server.py`) and `.skills/cad-tools/sandbox/index.html` (zero-backend CDN sandbox).

* **Station `01 Design & Inspect`:** `Shaded`, `FEA Stress`, `DfAM Overhangs`, `Blueprint`, `X-Ray`, and `Wireframe` modes; live `X / Y / Z` section clipping plane with invert; `0 to 100%` exploded assembly slider; 2-point 3D caliper measurement (`mm` + `ΔX/ΔY/ΔZ`); click-on-mesh spatial pin annotations exporting structured edit briefs (persisted to `cad/pin_feedback.json` in live mode); direct part dimension editing, quick primitive insertion, and snapshot rollback.
* **Station `02 Topology & Stress`:** Full iterative Q4 SIMP topology optimization (matches `topo_engine.py`) with live convergence sparkline, `Auto-Solve Target FS`, FDM infill & orientation anisotropy controls, Structural Verification Report (`PASS`/`WARN`/`FAIL`), animated elastic deflection with force vector and anchor markers, gravity/CoM tipping stability check, and kinematic joint sliders.
* **Station `03 Build Plate & Export`:** 25 pre-baked 3D printer profiles (`references/printer-profiles.json`) + custom bed wireframe, lockable workshop profile (`cad/workshop.json`), multi-plate 2D bin packing showing canonical unique files vs total prints, filament/cost/time estimation, and **real** browser exports for binary `.STL`, valid multi-object ZIP `.3MF`, `.OBJ`, and parametric `build123d` `.PY`.
* **Station `04 Assembly & BOM`:** Interactive step-by-step build player (`Prev / Next / Play`), live **Cut Sheet / Print Manifest (`Qty to Make`)** deduplicating identical parts into canonical entries with CSV export, and editable multi-currency BOM table with CSV export.
* **Station `05 Intake & Bridge`:** Drag-and-drop `.STL` / `.OBJ` / `.3MF` loader, CLI commands for `scripts/cad_intake.py` (`.STEP`, `.DXF`, `.SVG`), and detected local CAD kernel status badges.

Launch locally with live persistence:
```bash
python .skills/cad-tools/scripts/workbench_server.py --project . --sandbox .skills/cad-tools/sandbox/index.html --port 0
```

---

## Section 3: The FreeCAD AI Connector and Socket Automation Bridge

The FreeCAD AI Connector bridges AI coding agents and automated pipelines directly to FreeCAD across three primary paradigms: interactive GUI socket control, headless CLI batch execution, and desktop AI host bridging.

### Paradigm A: Interactive GUI Socket Mode (Streamable HTTP & SSE)
In interactive GUI mode, FreeCAD runs with its visual graphical interface visible while exposing an internal socket server over port 3000. When the agent calls tools, geometry updates in real time inside the FreeCAD viewport, allowing immediate visual inspection by users or vision-capable models.

* **Streamable HTTP Endpoint (`POST /mcp`):** Modern Model Context Protocol standard. Responses stream back inline as JSON or server-sent event blocks. The server issues an `Mcp-Session-Id` header during the initial handshake, which the client echoes on subsequent requests.
* **Legacy HTTP+SSE Endpoint (`GET /sse` + `POST /messages`):** Backwards compatibility for clients requiring dedicated SSE push channels.
* **Network & Security Configuration:**
  * `MCP_HOST` : Listen address (defaults to `127.0.0.1`). Plaintext HTTP is strictly restricted to loopback addresses (`127.0.0.1`, `localhost`, `::1`).
  * `MCP_PORT` : Listen port (defaults to `3000`).
  * `MCP_AUTH_TOKEN` : Optional bearer token. When set, every incoming HTTP request must include `Authorization: Bearer <token>`.
  * `MCP_ALLOWED_HOSTS` : Comma-separated list of trusted Host headers. Refuses wildcard `*` to prevent DNS rebinding attacks.

Starting the socket server inside an already-running FreeCAD instance via Python console:
```python
import os
import FreeCAD

if not FreeCAD.ActiveDocument:
    FreeCAD.newDocument("Unnamed")

from freecad_ai.mcp.gui_server import get_server_controller
controller = get_server_controller()
url = controller.start(host="127.0.0.1", port=3000)
print(f"FreeCAD AI Socket running at: {url}")
```

### Paradigm B: Headless CLI Mode (STDIO JSON-RPC 2.0)
For continuous integration, Docker containers, or background automation without a display server, FreeCAD executes in console mode via `FreeCADCmd` or `FreeCAD -c`.

* **File Descriptor 3 (FD3) Banner Workaround:** FreeCAD's C++ core prints an unconfigurable startup banner to standard output (`fd 1`) before Python initializes. This banner corrupts standard JSON-RPC streams. The headless bridge wraps execution by saving pristine stdout on file descriptor 3 and redirecting file descriptor 1 to standard error:
  ```bash
  exec 3>&1 1>&2 && FreeCAD -c /path/to/mcp_server_entry.py
  ```
  The Python entry point detects `fd 3` via `os.fstat(3)` and restores stdout:
  ```python
  import os, sys
  if _have_saved_fd:
      os.dup2(3, 1)
      os.close(3)
      sys.stdout = os.fdopen(1, "w")
  ```
* **AppImage Environment Cleanup:** When running inside FreeCAD AppImages, the runtime prepends bundled binary paths and sets `PYTHONHOME`. Subprocesses invoked by the agent must scrub `PYTHONHOME` and `PYTHONPATH` from their environment to prevent `ModuleNotFoundError: No module named 'encodings'` crashes.

### Paradigm C: Desktop AI Host Bridge (ChatGPT / Claude / Cursor via `uvx`)
For developers utilizing desktop AI environments (ChatGPT Desktop, Claude Desktop, Cursor, or Devin) on Windows, macOS, or Linux, the connection operates through an on-demand runner:

1. **Install Tool Runner (`uvx`):**
   Install the zero-dependency Python runner via PowerShell as administrator:
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```
   Restart your terminal after installation to refresh the system PATH.
2. **Install FreeCAD Addon:**
   Copy the `FreeCADMCP` addon folder into FreeCAD's user Mod directory while FreeCAD is fully closed:
   * FreeCAD 1.1+: `%APPDATA%\FreeCAD\v1-1\Mod\FreeCADMCP`
   * FreeCAD 1.0 (legacy): `%APPDATA%\FreeCAD\Mod\FreeCADMCP`
3. **Activate RPC Server in FreeCAD:**
   Launch FreeCAD, select the MCP Addon workbench from the workbench dropdown, and click **Start RPC Server**. Check the **Auto Start Server** option so FreeCAD automatically initializes the bridge on every future boot.
4. **Register Custom MCP in Desktop AI:**
   Add a custom MCP server within your desktop client configuration:
   * **Name:** `freecad`
   * **Type:** `STDIO`
   * **Command to launch:** `uvx`
   * **Arguments:** `freecad-mcp`
   * **Token Optimization (Optional):** To eliminate image token overhead during long text sessions, add `--only-text-feedback` as a second argument.
5. **The Active Agentic Feedback Loop:**
   * `execute_code` : The model sends parametric Python commands across the bridge to build or adjust geometry.
   * `get_view` : The bridge captures an offscreen or viewport snapshot and returns it to the model, closing the visual loop for immediate multimodal validation.

### Transactional Safety and Error Rollback
Every atomic operation executed through the connector is encapsulated within a transactional boundary:
```python
doc = App.ActiveDocument
doc.openTransaction("CreateFeature")
try:
    doc.recompute()
    doc.commitTransaction()
except Exception as err:
    doc.abortTransaction()
    raise RuntimeError(f"CAD Operation failed, rolled back cleanly: {err}")
```
If an operation fails, the transaction is immediately aborted, restoring the CAD tree to its previous valid state. The failure traceback is returned to the agent, triggering an automated self-correction loop (up to 3 retries) with adjusted parameters.

---

## Section 4: Structured PartDesign Modeling Toolkit

The connector exposes over 50 structured operations. Agents should invoke these operations directly for deterministic geometry synthesis.

### 1. `create_body`
Creates a `PartDesign::Body` container. All PartDesign features (sketches, pads, pockets, fillets) must live inside a body.
```json
{
  "label": "ChassisBody"
}
```

### 2. `create_sketch`
Creates a 2D constrained profile. Supports attachment to standard planes (`XY`, `XZ`, `YZ`), offset datum planes, or existing planar solid faces.
* **Parameters:** `plane`, `body_name`, `offset`, `support`, `face`, `geometries`, `constraints`.
* **Geometries:** `line`, `rectangle`, `circle`, `arc`.
* **Constraints:** `Coincident`, `Horizontal`, `Vertical`, `Parallel`, `Perpendicular`, `Tangent`, `Distance`, `DistanceX`, `DistanceY`, `Radius`, `Angle`.

### 3. `edit_sketch`
Modifies an existing sketch. When resizing or repositioning profiles, ALWAYS pass `clear_all: true` with the complete set of new geometries in `add_geometries` to avoid over-constraint solver conflicts.

### 4. `pad_sketch` & `pocket_sketch`
* `pad_sketch` : Extrudes a sketch profile along its normal into a solid feature.
* `pocket_sketch` : Cuts material out of a solid using a sketch profile with auto-directional depth analysis.

### 5. `revolve_sketch`, `loft_sketches`, and `sweep_sketch`
* `revolve_sketch` : Revolves a sketch profile around an axis (additive Revolution or subtractive Groove).
* `loft_sketches` : Transitions smoothly across 2 or more cross-sectional sketches placed on offset planes.
* `sweep_sketch` : Sweeps a cross-section profile sketch along a 3D trajectory spine sketch.

### 6. `boolean_operation`
Executes parametric `PartDesign::Boolean` operations between bodies, preserving internal feature tree history.

---

## Section 5: Interactive Cognitive Modeling Workflows

* **Workflow 1: Measure and Propose (Approval First):** Opening a reference model (e.g. PCB/microcontroller), extracting dimensional constraints, presenting an annotated concept render for human approval, and modeling a matching enclosure.
* **Workflow 2: Industrial Styling & Concept Refinement:** Adding chunky corner chamfers, wall stiffening ribs, and ventilation slot/grille patterns over heat sources.
* **Workflow 3: Multi-Part Assemblies & Mechanical Clearances:** Enforcing sliding tolerances (0.3mm - 0.5mm) and snap-fit lip clearances (0.2mm for friction fit, 1.0mm for snap tabs).
* **Workflow 4: Targeted Face & Sub-Element Edits:** Querying `Gui.Selection.getSelectionEx()` to apply knurling, holes, or fillets directly to user-selected faces in the 3D viewport.
* **Workflow 5: Drawing and Image-to-CAD:** Step-by-step feature synthesis from dimensioned engineering drawings or reference photos.

---

## Section 6: Prompt Library & Troubleshooting Matrix

### Verification Prompt Library
* **Generative Topo Cantilever:**
  `"Run Q4 SIMP topology optimization on the cantilever_tip load case at 45% volume fraction in AlSi10Mg under 1800 N. Target factor of safety 1.5."`
* **Auto-Solve Structural Bracket:**
  `"Auto-solve an L-bracket in PETG (40% infill, Z upright) for 450 N with target FS >= 1.5 and emit the Structural Verification Report."`
* **Connection Baseline:**
  `"Create a new document in FreeCAD called 'Test Part'. Add a box 50 mm long, 30 mm wide and 20 mm high. Fit the view so I can see it."`
* **Bolt Flange with PCD Holes:**
  `"Design a flange in FreeCAD with a base diameter of 100mm, thickness 10mm, and a center hole of 20mm diameter, with 4 bolt holes of 8mm diameter equally spaced at 70mm PCD."`
* **Additive Export:**
  `"Export the part as a 3mf file."`

### Troubleshooting Matrix
| Problem | Root Cause | Solution |
| :--- | :--- | :--- |
| `uvx` returns command not found | Terminal session not restarted after installation | Reopen PowerShell as administrator to refresh PATH |
| Addon missing from FreeCAD workbench dropdown | Files copied while FreeCAD was running or placed in incorrect directory | Fully close FreeCAD, verify folder sits at `%APPDATA%\FreeCAD\v1-1\Mod\FreeCADMCP`, and reopen |
| Cannot connect to FreeCAD socket | RPC server is not active in running FreeCAD instance | Switch to MCP Addon workbench, click **Start RPC Server**, and enable **Auto Start Server** |
| Windows Security Firewall prompt | Inbound socket connection blocked by Windows Defender | Navigate to Windows Security -> Firewall -> Allow an app -> check FreeCAD |
| High LLM token consumption | Large image blocks returned on every viewport turn | Add `--only-text-feedback` argument to `uvx freecad-mcp` launch command |
| Topo mesh non-manifold error | Isosurface threshold too low, creating zero-thickness facets | Increase minimum filter radius ($r_{min} \ge 1.5\text{mm}$) and verify watertightness via trimesh |

---

## Section 7: Code-as-CAD with build123d and OpenCASCADE

For pure Python script-driven modeling without FreeCAD dependencies, `build123d` provides deterministic B-Rep solid generation:

### Canonical Model Scaffold (`cad/models/<model_name>.py`)
```python
"""
Model: Chassis Bracket
Engineer: AI Agent (CAD Tools Skill)
Version: 1.0
Parameters in millimeters.
"""

from build123d import *

# ── Parameters ────────────────────────────────────────────────────────────────
WIDTH    = 60.0
DEPTH    = 40.0
HEIGHT   = 25.0
THICK    = 4.0
HOLE_DIA = 5.2  # M5 clearance

# ── Geometry ──────────────────────────────────────────────────────────────────
with BuildPart() as part:
    # L-bracket base extrusion
    with BuildSketch(Plane.XY):
        Rectangle(WIDTH, DEPTH)
    extrude(amount=THICK)

    # Upright flange
    with BuildSketch(Plane.XZ.offset(DEPTH / 2)):
        Rectangle(WIDTH, HEIGHT)
    extrude(amount=-THICK)

    # Fillet interior junction
    fillet(part.edges().filter_by(Axis.X), radius=3.0)

    # Mounting holes
    with Locations([(WIDTH / 4, 0, 0), (-WIDTH / 4, 0, 0)]):
        Hole(radius=HOLE_DIA / 2, depth=THICK)

# ── Export ────────────────────────────────────────────────────────────────────
part.part.export_step("cad/output/chassis_bracket.step")
part.part.export_stl("cad/output/chassis_bracket.stl")
```

---

## Section 8: Quality Assurance and Manufacturing Verification

Before delivering production files, run strict manufacturing validation:

### FDM & Additive Mesh Validation
```python
import trimesh
import numpy as np

def audit_mesh_quality(stl_path: str) -> dict:
    mesh = trimesh.load(stl_path)
    issues = []

    if not mesh.is_watertight:
        issues.append("CRITICAL: Mesh is non-manifold (not watertight)")

    if not mesh.is_winding_consistent:
        issues.append("WARNING: Inconsistent face normal winding")

    down_vector = np.array([0, 0, -1])
    angles = np.degrees(np.arccos(np.clip(mesh.face_normals @ down_vector, -1, 1)))
    steep_overhangs = np.sum(angles < 45.0)
    if steep_overhangs > 0:
        issues.append(f"INFO: {steep_overhangs} faces have overhangs > 45 degrees requiring support")

    return {
      "watertight": mesh.is_watertight,
      "volume_cm3": float(mesh.volume / 1000.0),
      "surface_area_cm2": float(mesh.area / 100.0),
      "issues": issues
    }
```

### The 4-Part Dynamic Joint Audit (Mandatory Over Nominal-Only Checks)
A boolean check showing `0.000 mm^3` collision at exact nominal position (`dx=0, dy=0, dz=0`) is insufficient: a `0.10 mm` pinched gap passes CAD checks while failing as an uninsertable interference jam on real PETG/FDM printers (wasting 18hr+ prints). Every mating joint (dovetails, mortise and tenon, sliding bars, clips, diffusers, slots) MUST pass all four automated checks on the actual exported STL/B-Rep meshes before sign-off:

* **Station-by-Station Perpendicular Clearance Profile:** Slice both mating parts at `>= 6` stations spanning the full length of the joint AND at both mid-body height and the leading bottom bevel rim. Assert true perpendicular flank clearance matches the target spec uniformly everywhere (no hidden taper mismatch or corner pinch).
  * **Recommended PETG defaults (`0.4 mm` nozzle, especially large `300 to 420 mm` beds):** `0.40 to 0.50 mm/side` perpendicular for blind/drop-in dovetails and large interlocking bars; `0.25 to 0.35 mm/side` for small precision sliding bars/clips; `0.45 to 0.65 mm` for blind socket end clearances.
* **Lateral & Longitudinal Wiggle-Envelope Test:** Translate the seated companion part by `+/- 85 to 90%` of its target clearance along both lateral and longitudinal axes and assert `0.000 mm^3` collision. This catches pinched shoulders, tilted angles, and protruding bevel artifacts immediately.
* **Full Physical Insertion-Path Sweep Test:** Sweep the mating part along its real assembly trajectory (vertical drop-in, horizontal slide-in from outside the part, tilt-in) and assert `0.000 mm^3` collision against all walls, stiffening ribs, gussets, and adjacent installed hardware.
* **Functional Retention / Pullout-Lock Bite Test:** Translate the locking part in the failure/pullout direction (e.g., `+3 to +5 mm` rearward or splay pullout) and assert positive solid mechanical interlock volume (`> threshold mm^3`) so widening tolerances never silently defeats the lock.

Run the zero-dependency verifier directly on exported STLs:
```bash
python .skills/cad-tools/scripts/joint_audit.py dynamic-audit --host host.stl --companion comp.stl --clearance 0.40 --insert-axis +z --pullout-axis +y --stations 6
```

### Retrofit Safety Protocol for Already-Printed Parts (SHA-256 Immutability Guard)
When fixing fit issues on companion parts after main bodies have already been printed:
* **Freeze Shared Socket Parameters:** NEVER alter shared socket/pocket parameters (`dovetail_mouth`, `dovetail_floor`, `dovetail_depth`, `lip_rear_gap`, etc.) that modify the main bodies. Apply all clearance offsets exclusively inside the companion part builder.
* **Enforce a SHA-256 Hash Guard:** Lock hashes of already-printed STLs before regenerating and verify byte-for-byte identity afterward:
  ```bash
  python .skills/cad-tools/scripts/joint_audit.py hash-lock cad/output/main_left.stl cad/output/main_right.stl --manifest cad/printed_locks.sha256.json
  python .skills/cad-tools/scripts/joint_audit.py hash-verify --manifest cad/printed_locks.sha256.json
  ```
* **Audit & Inspect Before Batching:** For multi-variant or long prints, build and forensically verify one baseline variant (or fit test coupon) before batch-generating all variants, and give an honest evidence-backed confidence check based on measured STL clearances rather than nominal parameters.

---

## Section 9: Project Structure Convention & Workflows

All CAD work must adhere to this standardized project layout:

```
cad/
├── models/              # Parametric Python scripts (FreeCAD / build123d)
│   ├── enclosure.py
│   └── bracket.py
├── output/              # Compiled build artifacts (gitignored)
│   ├── *.step           # Primary B-Rep engineering solids
│   ├── *.stl            # Meshes for 3D printing
│   ├── *.dxf            # 2D drawings for laser / CNC
│   ├── *.fcstd          # Native FreeCAD document packages
│   └── renders/         # Multi-angle PNG inspection snapshots
├── bom/                 # Bill of Materials & Cut Sheet manifests
│   ├── bom.csv          # Quantities, materials, costs, supplier SKUs
│   ├── cut_sheet.csv    # Canonical deduplicated cut/print sheet (Qty to Make)
│   └── cut_sheet.md     # Human-readable cut sheet with positions and handedness
└── docs/                # Engineering specifications
    └── manufacturing_notes.md
```

### Declarative Execution Workflow
To orchestrate end-to-end modeling headlessly, execute the declarative pipeline defined in `workflows/parametric_pipeline.yaml`.

---

## Section 10: Real-Time Interactive Workbench Architecture & Evolution Roadmap

To transform the 3D visual sandbox (`sandbox/index.html`) from a standalone procedural simulation into an integrated, live CAD companion application, the skill establishes an active closed-loop architecture connecting the user, the AI agent, and the 3D viewport.

### Implementation Status and Phasing
* **Phase 1: Live Artifact Synchronization & Mesh Importer (Active):**
  * The sandbox features a native drag-and-drop listener and file importer supporting `.STL` (binary and ASCII) and `.OBJ` models directly on the 3D canvas.
  * Companion script `scripts/freecad_bridge.py sync` stages geometry into `.cad_runtime/current_part.stl` and `.cad_runtime/current_part.json` for live workbench reflection.
* **Phase 2: In-Page Conversational AI Co-Pilot Chat Drawer (Active):**
  * Integrates an expandable dark-slate glass chat drawer directly on the left flank of the 3D canvas, styled with Code Scaffold cyan and emerald status indicators.
  * Real-Time Intent Parser: Automatically detects instructions for SIMP volume fraction, service load, target FS, alloy/FDM switching, exploded views, section planes, build bed display, and render modes (FEA Stress, DfAM, X-Ray, Wireframe, Blueprint, Solid), mutating the 3D stage and telemetry dynamically.
  * Context Ribbon: Outgoing messages automatically package active 3D metadata (current model, computed Factor of Safety, verdict) into the conversation state.
* **Phase 3: Bidirectional WebSocket & IPC Daemon (Active Foundation):**
  * Local socket daemon (`scripts/freecad_bridge.py daemon --port 8765`) runs headlessly on `127.0.0.1`, serving runtime assets and providing WebSocket endpoints for external agent processes.
* **Phase 4: Real-Time FEA Stream & Multi-Agent Co-Design:**
  * Dynamic voxel stress field streaming and multi-persona engineering collaboration (Structural, Thermal, and Slicing agents).

For the exhaustive protocol schemas, event specifications, and socket lifecycles, refer to `references/WORKBENCH_ROADMAP.md`.

---

## Section 11: Production DfAM and DFM Manufacturing Auditing

Before committing or releasing mechanical solids, execute automated manufacturing feasibility validation across additive (DfAM), subtractive CNC, sheet metal, and injection molding constraints.

### Zero-Dependency Production Auditor (`scripts/manufacturing_auditor.py`)
Audit mesh models (.stl, .obj) and parametric envelopes headlessly:

```bash
# Run comprehensive DfAM and DFM audit against 45-degree build limit
python scripts/manufacturing_auditor.py cad/output/part.stl --angle-limit 45

# Output machine-readable JSON for automated CI/CD pipeline gating
python scripts/manufacturing_auditor.py cad/output/part.stl --json
```

* **Overhang Extraction:** Evaluates downward facet normals ($N_z < 0$) against gravity vectors, binning geometry into self-supporting (>45 deg), supported (25 deg to 45 deg), and critical (<25 deg) zones.
* **Process Feasibility Checks:**
  * *DMLS / Metal PBF:* Checks thermal anchor requirements and depowdering escape ports (minimum 4mm).
  * *SLS Nylon:* Verifies self-supporting powder-bed volume and wall limits (0.8mm nominal).
  * *FDM / FFF:* Asserts minimum wall thickness (1.2mm) and unsupported bridge spans (<= 10mm).
  * *CNC Milling:* Flags tool length-to-diameter aspect ratios ($L/D > 4:1$) and inaccessible corner radii.
  * *Sheet Metal:* Validates minimum hole-to-edge distance ($2 \times T$) and bend relief notches.

For detailed threshold tables and process limits, refer to `references/MANUFACTURING_LIMITS.md`.

---

## Section 12: Automated Orthographic Engineering Blueprints

To generate production-ready 2D shop drawings directly from parametric solids without external drafting software:

### Vector Blueprint Generator (`scripts/drawing_generator.py`)
```bash
python scripts/drawing_generator.py --name "CHASSIS_BRACKET" --material "Ti-6Al-4V Titanium" --length 140 --width 80 --height 60 --hole 14 --output "cad/output/drawing.svg"
```

* **ISO Sheet Layout:** Generates ISO A4/A3 standard engineering sheets complete with grid zones (A-D, 1-4), outer border margins, and compliant title blocks.
* **Third-Angle Projection:** Renders Front Elevation (View A), Plan Top (View B), Right Elevation (View C), and an Isometric perspective (View D).
* **Automated Dimensioning & Annotation:** Draws witness lines, arrowheads, metric dimension callouts, circular centerlines, and hidden detail dashed lines.
* **Interactive Blueprint Mode in Workbench:** Select the **Blueprint** button in `sandbox/index.html` to inspect the 3D model styled in architectural blueprint CAD aesthetics.

---

## Section 13: Standard Component and Fastener Vault

When integrating commercial off-the-shelf (COTS) hardware, agents must use standardized clearance and fit dimensions rather than estimating:

* **Metric Screw Clearances (M2 to M10):** Apply standard Close, Normal, or Loose fit hole diameters and counterbore clearances defined in `references/FASTENER_VAULT.md`.
* **Heat-Set Brass Inserts (Additive Parts):** Follow tapered insert boss dimensions (e.g. M3 insert: 4.4mm top hole diameter, 8 degree draft angle, minimum 1.6mm wall thickness around boss).
* **Rotary Ball Bearings:** Implement standard press-fit (interference) and slip-fit bore tolerances for standard miniature bearings (608 skate, 688 slim, 625, 624).

---

## Section 14: Parametric Scripting with OpenSCAD

For algorithmic Constructive Solid Geometry (CSG), rapid 3D printing slicing, and customizer-driven designs, OpenSCAD provides a declarative syntax compiling directly to polygon meshes.

### 14.1 OpenSCAD Automation Bridge (`scripts/openscad_bridge.py`)
The skill bundles a zero-dependency CLI bridge for inspecting, templating, and compiling OpenSCAD scripts headlessly:

```bash
# Check host OpenSCAD installation and binary version
python scripts/openscad_bridge.py status

# Inspect configurable parameters and Customizer boundaries from a .scad file
python scripts/openscad_bridge.py inspect cad/models/bracket.scad

# Compile .scad to STL with dynamic parameter overrides (-D)
python scripts/openscad_bridge.py render cad/models/bracket.scad -o cad/output/bracket.stl -D bracket_width=75 -D wall_thickness=5.0

# Render high-resolution offscreen PNG inspection snapshot
python scripts/openscad_bridge.py render cad/models/enclosure.scad -o cad/output/enclosure.png --imgsize 1920,1080 --camera 0,0,0,60,0,45,250

# Generate standard parametric templates (chassis_bracket or electronics_enclosure)
python scripts/openscad_bridge.py template electronics_enclosure -o cad/models/enclosure.scad
```

### 14.2 Canonical Parametric OpenSCAD Model Pattern
```openscad
// Parametric Enclosure Base
// Parameters in millimeters

// [Dimensions]
box_length    = 90.0;  // [30:250] Outer box length
box_width     = 60.0;  // [20:180] Outer box width
box_height    = 30.0;  // [10:100] Outer box height
wall_thick    = 2.4;   // [1.2:5.0] Nominal wall thickness
corner_radius = 4.0;   // [0:10] Corner rounding

// [Fasteners]
boss_diameter = 6.0;   // [4.0:10.0] Internal screw boss
boss_hole_d   = 2.8;   // [1.5:4.5] M3 heat-set insert hole

$fn = 64;

module rounded_box(l, w, h, r) {
    hull() {
        translate([r, r, 0]) cylinder(h = h, r = r);
        translate([l - r, r, 0]) cylinder(h = h, r = r);
        translate([r, w - r, 0]) cylinder(h = h, r = r);
        translate([l - r, w - r, 0]) cylinder(h = h, r = r);
    }
}

module enclosure() {
    difference() {
        rounded_box(box_length, box_width, box_height, corner_radius);
        translate([wall_thick, wall_thick, wall_thick])
            rounded_box(box_length - 2*wall_thick, box_width - 2*wall_thick, box_height, max(0.1, corner_radius - wall_thick));
    }
}

enclosure();
```

---

## Section 15: CadQuery Scripting & Translation Matrix

CadQuery provides a fluid, procedural Python API for generating boundary representation (B-Rep) solid geometry using the OpenCASCADE kernel.

### 15.1 CadQuery Automation Bridge (`scripts/cadquery_bridge.py`)
The skill provides a dedicated execution and conversion runner:

```bash
# Inspect parameters defined in a CadQuery script
python scripts/cadquery_bridge.py inspect cad/models/flange.py

# Execute CadQuery script headlessly and export solid STEP geometry
python scripts/cadquery_bridge.py run cad/models/flange.py -o cad/output/flange.step -D FLANGE_DIA=120.0

# Transpile legacy CadQuery scripts to modern build123d architecture
python scripts/cadquery_bridge.py convert cad/models/flange.py -o cad/models/flange_build123d.py

# Generate standard CadQuery parametric templates (chassis_bracket or flange_coupling)
python scripts/cadquery_bridge.py template flange_coupling -o cad/models/flange.py
```

### 15.2 CadQuery to build123d Translation Matrix
Because `build123d` is the modern next-generation successor to CadQuery created by the CadQuery core authors, both tools run on the same OpenCASCADE topological foundation. Agents can map concepts between both APIs:

| Operation | CadQuery (Workplane Chain) | build123d (Context Manager) |
| :--- | :--- | :--- |
| Initialization | `cq.Workplane("XY")` | `with BuildPart() as p: with BuildSketch(Plane.XY):` |
| Prismatic Solid | `.box(L, W, H)` | `Box(L, W, H)` or `Rectangle(L, W)` then `extrude(amount=H)` |
| Circular Face | `.circle(R).extrude(H)` | `Circle(radius=R)` then `extrude(amount=H)` |
| Hole Feature | `.faces(">Z").workplane().hole(D)` | `with Locations([(x, y, z)]): Hole(radius=D/2)` |
| Edge Fillet | `.edges("|Z").fillet(R)` | `fillet(p.edges().filter_by(Axis.Z), radius=R)` |
| Polar Pattern | `.polarArray(R, 0, 360, N).hole(D)` | `with PolarLocations(radius=R, count=N): Hole(radius=D/2)` |
| Boolean Cut | `part_a.cut(part_b)` | `part_a - part_b` |
| Boolean Union | `part_a.union(part_b)` | `part_a + part_b` |

---

## Section 16: Precision 2D Drafting Engine (cadcraft Headless CLI)

For 2D drafting, DXF interchange, and sheet plotting, the skill drives cadcraft headlessly through `cadcraft-cli`. It reads, converts and exports drawings, runs scripts and commands, prints the command catalog, and serves MCP.

### 16.1 Subcommand Map
* `info FILE` : Drawing summary as JSON (counts, extents, layers, styles, blocks, layouts).
* `convert IN OUT` : Format conversion across DXF, DWG (via DXF bridge), PDF, SVG, PNG.
* `run FILE… --cmd 'id {json}' --save OUT --export OUT.png` : Batch jobs. Repeat `--cmd` in order; a parameter value of exactly `{last}` chains the previous handle (e.g. `viewport.set {"handle":"{last}","scale":1}` after `mview`).
* `commands [FILTER]` : The full command catalog with ids and parameter docs.
* `sample` : Built-in sample drawings for smoke tests.
* `mcp` : MCP server over stdio (see Section 17).

### 16.2 CLI Contract (Agent Rules)
* **Exit codes**: 0 success, 1 command failed, 2 usage error (unknown flag, malformed value, conflicting flags). Usage errors stop before any work.
* **Streams**: Results on stdout (`run` prints one JSON line per `--cmd`; null results print nothing). Errors, warnings, and `wrote …` lines go to stderr. `mcp` speaks pure MCP on stdout.
* **Overwrite guard**: `convert` and `--save`/`--export` refuse an output identical to an input (any spelling); pass `--in-place` to allow it.
* **Font fallbacks**: `CADCRAFT_FONTALT` / `CADCRAFT_FONTFALLBACK` (or `--fontalt` / `--fontfallback`) when drawings reference missing typefaces.
* Point the bridge at any install with `--engine-path`; the skill never assumes a fixed install location.

### 16.3 Drafting Bridge (`scripts/drafting_bridge.py`)
```bash
# Check host engine installation and version
python scripts/drafting_bridge.py status

# Summarize a drawing as JSON (counts, extents, layers, blocks)
python scripts/drafting_bridge.py info cad/models/plate.dxf

# Run a JSON command file headlessly and save
python scripts/drafting_bridge.py run cad/models/plate.dxf --commands cad/models/annotate.json -o cad/output/plate_rev2.dxf

# Convert across interchange formats
python scripts/drafting_bridge.py convert cad/output/plate_rev2.dxf -o cad/output/plate_rev2.pdf

# Render a viewport PNG inspection snapshot
python scripts/drafting_bridge.py render cad/models/plate.dxf -o cad/output/plate.png --window=-10,-10,210,150

# Audit a drawing (layers, skipped records, purge preview)
python scripts/drafting_bridge.py audit cad/models/plate.dxf --json
```

---

## Section 17: Agent Control Channel & MCP Server

### 17.1 Desktop Control Channel (`--control PORT`)
Start the desktop app with `--control PORT` (or `CADCRAFT_CONTROL_PORT=PORT`). It listens on `127.0.0.1:PORT` for JSON lines: one request per line, one reply per line.
* **Token auth**: Every request carries the per-session token from `cadcraft-control-<port>.token` in the user runtime dir (`$XDG_RUNTIME_DIR` else `~/.cache`; `%LOCALAPPDATA%` on Windows). Missing token means `unauthorized`.
* **Methods**: `cmdline.input {text}` (type exactly like a user; spaces act as Enter outside text prompts), `cmdline.script {text}` (multi-line `.scr` style), `cmdline.key` (enter/escape), `cmdline.state` (prompt, keywords, history tail), `engine.execute {command, params}` (any command as JSON, never a dialog), `engine.commands` (catalog), `drawing.inspect {entities?, limit?}` (summary plus honest `skipped`/`readNotes` loss reporting), `ui.inspect` (view, cursor, snap, save prompts).
* **Timeout states**: `not-run` is safe to resend; `may-have-run` means inspect the drawing (`drawing.inspect`) before resending.
* **Limits**: 16 connections, 256 MiB per line, 64 queued requests, 60 s app answer window.

### 17.2 MCP Server Registration
```bash
# Headless in-process drawing session (no window)
cadcraft-cli mcp

# Bridged to the running app (watch the agent draw)
cadcraft --control 7979 &
cadcraft-cli mcp --connect 127.0.0.1:7979
```
* Client config: `{ "mcpServers": { "cadcraft": { "command": "cadcraft-cli", "args": ["mcp"] } } }`.
* `--lazy` starts the bridge before the app opens (calls fail with open instructions until then); `--launch` opens the app on demand (macOS).
* `--connect` without a reachable app fails closed instead of silently editing a separate headless drawing.

### 17.3 MCP Tool Table
* `command_line {text}` : Type at the command line (`line 0,0 @10,0 @0,5 c`, `circle 5,2 1`, `zoom e`). Returns prompt, keywords, output.
* `script {text}` : Multi-line script execution.
* `execute {command, params}` : JSON commands, never dialogs. `list_commands` shows ids and docs.
* `inspect_drawing {entities?, limit?}` : Counts, extents, layers, styles, blocks, layouts, selection, undo history, entities.
* `query_entities {type?, layer?, window?, crossing?, limit?, offset?}` : Filtered entities with handles and geometry; paged (`count` vs `returned`, default 500).
* `shapes` (via `execute`): Closed shape facts (perimeter, area, centroid, winding, first self-intersection, coincident vertices), exact with arcs and bulges; non conforming matches counted under `skipped` with reasons.
* `usage` (via `execute`): Cross-reference of layers, blocks, text styles, linetypes with what PURGE would offer (`unused` list). One scan caps at 5,000,000 objects (`incomplete: true` past the cap).

---

## Section 18: Precision Drafting Protocol & Parametric 2D

* **Snap discipline**: Enable running object snaps plus polar/ortho for all agent-driven geometry; verify with `ui.inspect` before precision edits. Extension/parallel snaps and tracking are maturing; confirm behavior on the installed version before relying on them.
* **State before typing**: Call `cmdline.state` before `cmdline.input` sequences so answers match the live prompt and keyword set; send Escape on unexpected states and re-plan instead of guessing.
* **Prefer JSON execution**: Use `engine.execute` / MCP `execute` for deterministic edits; reserve typed `cmdline.input` for exploratory or prompt-driven flows.
* **Parametric constraints**: Apply the built-in solver (12 geometric plus dimensional constraints, expressions and parameters, AutoConstrain inference) for dimension-driven 2D profiles, cross-linked with FreeCAD Sketcher practice in Section 4.
* **Units and variables**: Set drawing units and precision up front; record system variable deviations in `cad/docs/` alongside the sheet.

---

## Section 19: Drawing Audit, Sheet Production & Scripting

### 19.1 Audit Checklist (per drawing, before release)
1. Run `drawing.inspect` / bridge `audit`: record counts, extents, layers, blocks, layouts.
2. Triage `skipped` records and `readNotes`: every dropped entity class gets a disposition (acceptable loss, re-author, or block release).
3. Run `usage`: purge `unused` layers/blocks/styles/linetypes; confirm no empty-but-referenced definitions ship.
4. Verify units, text/dimension style coverage, and viewport scales against the sheet spec.
5. Save at the target interchange version; keep versioned copies (`plate_revN.dxf`) since there is no autosave.

### 19.2 Sheet Pipeline (Layouts to Plotted PDF)
* Author model geometry in model space; compose sheets in paper-space layouts with scaled viewports.
* Apply page setups plus CTB/STB plot styles; plot to PDF into `cad/output/` with the drawing name and revision.
* Store plotter configurations in the settings folder `plotters` directory so batch jobs reproduce identical sheets.
* Pair every plotted sheet with the Section 12 blueprint discipline: title block, revision, scale bar, projection notes.

### 19.3 Batch Scripting (.scr, LISP, Aliases)
```bash
cadcraft-cli run drawing.dxf --script-file setup.scr --save out.dxf
```
* `.scr` files are literal command-line transcripts, one line per prompt answer; run headless via `run --script-file`, in-app via SCRIPT, or over MCP/control as script text.
* AutoLISP (`.lsp`) via APPLOAD or `(load "name")`: core language, `command`, entity lists, selection sets, `get…` input, and `c:` commands work; Visual LISP ActiveX (`vlax-*`, `vla-*`), DCL dialogs, and reactors do not (rewrite those parts with `command` calls and prompts). Startup files `acad.lsp` / `acaddoc.lsp` load from the support folder.
* `.pgp` aliases via ALIASEDIT (survive restarts in desktop apps; per-run only in headless CLI). Alias lines that shell out are skipped.
* Compiled C++/​.NET plug-ins are not supported; external drivers use the CLI, MCP, or control channel from any language.

---

## Section 20: Maturity Guardrails & Interop Rules

cadcraft is pre-alpha and improving fast. Agents obey these honesty rules until the engine proves otherwise:
* **DXF first**: Use DXF as the interchange format. DWG passes through a DXF bridge that can drop custom-class entities and foreign data, and round-trips are not yet verified inside AutoCAD.
* **Explicit saves**: No autosave or recovery exists yet. Save deliberately after every mutation batch and keep `*_revN` copies; confirm `ui.inspect` shows no pending save prompt at session end.
* **Verify in the target app**: Open business critical sheets in AutoCAD, ZWCAD, or the receiving tool before release; attach the verification note to the deliverable.
* **Mind the stubs**: Block in-place editing (REFEDIT), XCLIP, some prompt options, and advanced precision input are partial or missing. Check `engine.commands` docs and fail loudly with a workaround instead of silently degrading output.
* **Report data loss**: Any `skipped`/`readNotes` item on files the skill did not author is surfaced to the user, never swallowed.

---

## Section 21: Pali Ijo Headless BREP Kernel

Pali Ijo is the MIT licensed Dart BREP kernel behind PaliCAD. Agents drive it headlessly through the `pali_ijo` CLI: JSON documents between steps, millimetre units, degrees on the CLI. Build once with the Dart SDK (`dart pub get`, `mkdir build`, then `dart compile exe bin/pali_ijo.dart -o build/pali_ijo`), then model from any language over pipes. Verified against Dart 3.13.7 with a natively compiled engine.

### 21.1 Command Map
* **Create** (`box`, `cylinder`, `sphere`, `cone`, `torus`, `prism`, `pyramid`, `pipe`, `loft`): new BREP bodies from flags, no `--in`.
* **Edit** (`boolean --with --op`, `fillet`, `chamfer`, `hollow`, `extrude`, `threads`, `scale`, `mirror`, `translate`, `slice`, `heal`): read JSON from `--in` or stdin, write JSON to `--out` or stdout.
* **Query** (`measure`, `select`, `info`): human text or `--json` reports; redirect stdout for report files.
* **Export** (`export --in --out`): extension selects JSON, STEP, 3MF, OBJ, STL, ASCII STL. Any supported file reads straight into any editing command, there is no separate import step.
* **Contract**: exit 0 success, 64 usage, 65 malformed data, 66 file access, 70 geometry failure. Diagnostics on stderr, `-v` for operation logs.

### 21.2 JSON Pipeline Discipline
Keep the JSON document between modeling steps to retain BREP; export mesh only at the end. Chain commands with pipes or temp files; selectors (`top`, `convex`, `planar`, `of-face:top`) address faces and edges, quote compound expressions.

### 21.3 Pali Bridge (`scripts/pali_bridge.py`)
```bash
# Check host engine installation
python scripts/pali_bridge.py status --engine-path ./build/pali_ijo

# Measure a model as JSON (volume, area, centroid, bounds)
python scripts/pali_bridge.py measure cad/models/part.json --json

# Export across interchange formats
python scripts/pali_bridge.py export cad/models/part.json cad/output/part.step

# Run a JSON op chain headlessly (box then hollow then export)
python scripts/pali_bridge.py run --ops cad/models/tray_ops.json -o cad/output/tray.json
```

### 21.4 Limits and Pins
Pin the Dart SDK (3.9.2 or later in Dart 3) and the kernel commit. Freeform blends, closed lofts, and general multi-surface corners can raise unsupported errors; `lathe`, `revolve`, `sweep`, `minkowski`, and `offset` return meshes in the CLI; STEP carries single bodies, assembly graphs are unsupported. Fail loudly with the engine stderr instead of shipping approximated geometry silently.

---

## Section 22: PhysCAD MCP Driven CAD/CAM

PhysCAD is a commercial one time purchase CAD/CAM app (Windows, macOS, Linux, researched at v0.9.6) with a built-in MCP server, so agents drive modeling, drawings, and toolpaths directly. Support assumes a user owned licensed install; the skill never provisions licenses.

### 22.1 MCP Control Plane
Register the PhysCAD MCP server in the desktop AI host over loopback, mirroring the Section 3 and 17 patterns: localhost only, token when offered, no remote exposure. Model parametrically, pull one click drawings, and build CAM setups through agent tools; screenshot verification closes the loop where the server exposes views.

### 22.2 Agentic Workflows
* **Model**: timeline features plus direct push-pull edits from parameters; McMaster-Carr hardware drops into assemblies.
* **Draw**: one click ANSI/ISO sheets with views, hole callouts, and title block to PDF booklet or SVG, then into the Section 19 sheet flow.
* **Machine**: auto stock plus vise setup, toolpaths within machine profiles, full simulation (gouge, rapid, flute length, collision), cycle time check, then post per Section 22.3. Air cut all first articles.

### 22.3 Post Advisor (`scripts/physcad_posts.py`)
```bash
# List every supported machine family and post
python scripts/physcad_posts.py list

# Recommend the post for a machine
python scripts/physcad_posts.py recommend --machine tormach

# Show the open and export format matrix
python scripts/physcad_posts.py formats
```

### 22.4 Interchange and Maturity Notes
PhysCAD opens STEP, IGES, STL, OBJ, 3MF, glTF, Blender files, and native; it exports STEP, STL, 3MF, OBJ, DXF faces and flat patterns, SVG, PDF, and posted G-code. Route STEP through the export pipeline and DXF faces through sheet production. Version drift rule: confirm MCP tool names against the in-app guide before scripting a new release, and never post for an unlisted machine without explicit owner approval.

---

## Section 23: Part Ownership & Non-Overlapping Spatial Boundaries

Every board, leg, rail, slat, and sheet good owns a dedicated volume. No two parts share space; mating faces meet exactly and stop.

### 23.1 The Ownership Rule
* **One part, one volume**: model each part as a closed solid whose boundary never crosses another part's boundary. Coincident faces (touching exactly) are joints; crossing faces are defects.
* **Voids belong to their host**: a mortise, dado, rabbet, or bore is empty space bounded by the receiving part. The tenon, shelf, or dowel that fills it is a separate solid whose faces coincide with the void walls plus an explicit fit allowance.
* **Fit allowances are named numbers**: glue gaps, slip fits, and press fits appear as named constants (per the Deterministic Parameter Naming directive), never as eyeballed nudges. Solid wood gets cross grain expansion gaps; sheet goods get actual thickness dimensions, never nominal.
* **Fasteners are parts too**: screws, dowels, biscuits, and dominoes each own their pilot bore or slot volume; the bore belongs to the host part, the fastener to itself.

### 23.2 Joinery Patterns
* **Carcass**: butt joints meet face to face; dadoes and rabbets cut full depth housings with matching tenon shoulders; confirm shelves cannot rack past their housings.
* **Face frames**: stiles run full height and own their length; rails fit between stiles, never through them; pocket holes angle within the rail without breaking faces.
* **Tables**: legs own floor to apron top; aprons meet legs in mortise and tenon or dowel joints with shoulders seated; tabletops float on buttons or figure eight fasteners with cross grain travel modeled.
* **Slatted work**: each slat owns its slot with even reveal gaps as named constants; slats never touch each other or the frame sides.
* **Sheet goods**: carcass panels butt or dado with edge banding modeled as separate thin solids; confirm backs and bottoms sit in their grooves without bottoming out.

### 23.3 Verification Protocol
* **Union volume check**: the boolean union of all parts must equal the sum of individual part volumes within tolerance. Any shortfall is overlap; find and fix it before release.
* **Interference sweep**: run pairwise interference detection and disposition every hit as joint (coincident, allowed) or defect (crossing, forbidden).
* **Travel check**: drawers, doors, lids, and leaves get open and closed positions verified against neighbors plus finger clearance.
* **Cut list reconciliation**: every part in the model appears in the cut sheet with identical parts consolidated into ONE canonical entry carrying `Qty to Make` and explicit placement roles (never duplicated per position), final dimensions including allowances, grain direction for solid wood, and edge banding notes for sheet goods.

### 23.4 Joint Retention, Fastening & Adhesion Protocol
Geometric contact alone NEVER secures manufactured parts. Faces meeting at `0.0 mm` or sliding into bare loose slots will rattle, creep, or fall apart after printing. Every multi-part assembly must enforce positive retention using `references/JOINT_RETENTION.md`:
* **Mandatory Agent Decision Gate**: Before generating final CAD geometry or exporting print files for ANY multi-part model, inspect each mating interface (pull-apart axis, shear load, vibration, material, print orientation, serviceability), present 3 to 5 viable retention options (`heat_set_inserts`, `captive_nut_bolts`, `self_tapping_plastic`, `snap_fit_cantilever`, `dovetail_taper_lock`, `bayonet_twist_lock`, `friction_press_fit` with crush ribs, `adhesive_registered` with alignment keys and glue gap channels), clearly mark **one Best Recommendation** with reasoning, state **all caveats and failure modes** (Z-layer snap risk, polymer creep, glue incompatibility, boss splitting, hardware needs), and wait for the user's choice before finalizing retention geometry.
* **No Bare Friction Cylinders or Blind Gravity Rests**: For press fits, use 3 to 4 crush ribs instead of smooth interference walls. For adhesive joints, always include mechanical alignment keys plus a `0.10 to 0.20 mm` glue channel and verify adhesive compatibility for the chosen polymer (e.g., never rely on bare CA for PETG or PA12 Nylon).
* **Fit Test Coupon Before Multi-Hour Prints**: Whenever a design relies on snap fits, crush-rib press fits, dovetails, bayonets, or heat-set bores, offer a fast 12-minute Fit Test Coupon (available directly in Station `04 Assembly & BOM` as binary `.STL`) so fitment is proven before committing spool and hours of print time.
* **Zero "Mystery Friction" Multi-Part Splits**: Any split assembly with slip-fit alignment clearance (`>= 0.25 mm` radial) MUST explicitly design and document its retention mechanism from Day 0: either a positive mechanical lock (bolts plus captive nuts/inserts, cross-key/pin, bayonet lock) OR an explicitly specified gap-filling adhesive (e.g., 2-part epoxy for PETG with wire-bore masking instructions). Never rely on vague "dry press fit" on loose slip-fit tolerances.
* **Prefer Positive Mechanical Captive Locks Over Squeezed Friction Clips**: For panels or racks that can flex or take bumps, use rigid captive cross-bars (hard stop head plus split-tip detent barb plus `< 1.5%` low-strain integrated leaf-spring pads) or drop-in J-hooks/fasteners rather than squeezed spring clips that creep or pop out under PETG relaxation.
* **Continuous Stiffening Load Paths Across Cable Cutouts**: Whenever cable slots or windows interrupt a plate edge, bridge behind the slot with a continuous structural beam (using `45 deg` self-supporting ramps and chamfered arch transitions) so thin faces cannot hinge across the middle.

### 23.5 Banned Geometry Anti-Patterns for Dovetails & Lead-In Bevels
* **NEVER use `Manifold.hull()` (convex hull) on concave profiles:** Calling convex `hull()` on flared dovetail tongues, hourglass tie bars, T-slots, or notched bars to build bottom elephant-foot or lead-in bevels bridges straight across concave necks and creates a protruding bottom fin on the leading edge that pinches entry clearance.
  * **Required Pattern:** Build smooth `45 deg` bottom lead-in bevels (`0.60 to 0.80 mm x 45 deg`) using an exact inward 2D vertex-miter offset (`pts_in` at `Z = 0` -> `pts` at `Z = ef` -> `pts` at `Z = h`, triangulated cleanly via `manifold3d.triangulate` or exact B-Rep chamfer/loft). Always assert `bottom_bevel_clearance >= mid_body_clearance` at every station AND `ov_gt50_cm2 == 0.00`.
* **NEVER evaluate chamfer shoulder width at full tip depth on tapered dovetails:** When adding a corner relief chamfer (`cham`) to a dovetail tip, compute the shoulder half-width strictly at `tenon_depth - cham`, NOT at `tenon_depth`. Placing full-depth width at `tenon_depth - cham` makes the tenon flank steeper than the socket and pinches clearance at the back of the pocket.
* **NEVER use stair-stepped Z layers for `> 0.40 mm` chamfers:** Flat micro-steps register as horizontal `90 deg` undersides in overhang checks (`ov > 50 deg`). Always generate true `45 deg` sloped faces.

### 23.6 Canonical Part Deduplication, Multi-Quantity Fabrication & Cut Sheets
Never waste tokens, modeling compute, or shop-floor clarity duplicating identical geometry under positional names like `upper_left.stl`, `upper_right.stl`, `lower_left.stl`, and `lower_right.stl`. Follow **Model Once, Fabricate `Qty: N`** on every multi-part deliverable:

* **Model Once, Export Once, Print/Cut `Qty: N`:** Define one canonical builder function and export **one canonical fabrication file** (`.stl`, `.step`, `.dxf`) for every set of rigidly congruent parts (identical up to 3D translation and rotation in `SO(3)`). Use role-neutral canonical filenames (e.g., `corner_bracket.stl`, `lid_slat.stl`, `standoff.stl`) and state `Qty to Make: N` inside the Cut Sheet.
* **Rigid Congruence vs. Handed (Chiral) Mirror Pairs:** Reflection (`mirror()`) is **not** a rigid rotation. If a part is asymmetric/handed so no 3D rotation maps Left onto Right (for example, an offset cable slot or one-sided tab), keep distinct `*_lh` and `*_rh` canonical files (`Qty: 1` each) and document *why* they are handed in the Cut Sheet. Whenever practical, proactively ask the user whether making the feature symmetric/reversible (e.g., centered pocket or dual-sided bores) eliminates the handed pair.
* **Assembly Instancing vs. Fabrication Exports:** In assembly previews, interference checks, and renders, instance the single canonical solid `N` times using rigid transforms:
  * `build123d` / CadQuery: build one `part`, place with `Locations(...)` / `Location(...)`.
  * OpenSCAD: define one `module corner_bracket()`, place with `translate(...) rotate(...)`.
  * FreeCAD: create one source `PartDesign::Body`, instantiate with `App::Link`.
  * `.3MF`: store one `<object id="1">` mesh and reference it via multiple `<item objectid="1" transform="..."/>` entries.
  * `cad/output/`: emit **1 file per unique canonical part** (plus the full assembled preview only when requested).
* **Mandatory Cut Sheet / Print Manifest (`cad/bom/cut_sheet.csv` & `cad/bom/cut_sheet.md`):** Every multi-part deliverable MUST include a deduplicated Cut Sheet with `Qty to Make`:

  | Part ID | Canonical Part | File | Qty to Make | Dims (mm) | Material / Process | Symmetry / Handedness | Assembly Positions / Roles | Orientation / Notes |
  | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
  | P01 | Corner Bracket | `corner_bracket.stl` | **4** | 40 x 40 x 12 | PETG (FDM) | Identical x4 | Upper Left, Upper Right, Lower Left, Lower Right | Print flat on back face |
  | P02 | Side Rail LH | `side_rail_lh.stl` | **1** | 210 x 24 x 12 | PETG (FDM) | Handed Mirror Pair | Left Side | Mirror of P03 (offset cable channel) |
  | P03 | Side Rail RH | `side_rail_rh.stl` | **1** | 210 x 24 x 12 | PETG (FDM) | Handed Mirror Pair | Right Side | Mirror of P02 (offset cable channel) |

* **Automated Deduplication & STL Duplicate Audit (`scripts/cut_sheet.py`):**
  ```bash
  # Generate canonical Cut Sheet from JSON assembly (md, csv, or json)
  python .skills/cad-tools/scripts/cut_sheet.py from-json cad/models/enclosure.json --format md --out cad/bom/cut_sheet.md

  # Audit an output directory of STLs for redundant duplicate files vs. handed mirror pairs
  python .skills/cad-tools/scripts/cut_sheet.py audit-stl cad/output/ --format md

  # Run offline self-tests
  python .skills/cad-tools/scripts/cut_sheet.py --self-test
  ```

---

## Section 24: Real-Time Watchers & Live Reload

Nothing in this skill regenerates silently. Every engine either pushes change events or gets watched by `scripts/file_watcher.py`, so agent edits recompile, rerender, or reaudit within seconds.

### 24.1 Platform Matrix
| Engine | Watcher surface | How the agent uses it |
| :--- | :--- | :--- |
| FreeCAD | `App.addDocumentObserver` slots (created and deleted objects, property changes, recomputes) in GUI or headless sessions | Register an observer that logs changes and triggers audit plus export on recompute |
| OpenSCAD | Design menu, Automatic Reload and Preview | Enable it, edit `.scad` externally, the viewport recompiles on save |
| CQ-editor (CadQuery, build123d) | Autoreload checkbox plus delay (QFileSystemWatcher) | Enable autoreload, raise the delay if saves race the render |
| AutoCAD (full, Windows) | Database, object, editor, and document reactors (ObjectARX, .NET, AutoLISP `vlr-*`) | Attach reactors that log add, modify, erase, and save events to the audit trail |
| cadcraft | No confirmed push events; CLI plus control channel | Poll with `file_watcher.py` around `info` and `run` batches |
| Pali Ijo, PhysCAD, Zoo | No confirmed native watcher | Poll files with `file_watcher.py`; poll sessions over MCP where offered |

ZWCAD and GstarCAD reactor compatibility is unverified: probe one `vlr-acdb-reactor` callback before depending on it.

### 24.2 Generic File Watcher (`scripts/file_watcher.py`)
```bash
# Rebuild a Pali Ijo part whenever its ops file changes
python scripts/file_watcher.py watch cad/models/tray_ops.json -- python scripts/pali_bridge.py run --ops cad/models/tray_ops.json -o cad/output/tray.json

# One-shot audit the moment a drawing lands
python scripts/file_watcher.py watch cad/output/plate.dxf --once -- python scripts/drafting_bridge.py audit cad/output/plate.dxf --json
```
Polling with mtime plus size fingerprints, debounce coalescing, and per-event JSON log lines. Prefer native watchers where they exist; the generic watcher is the fallback, not the default.

### 24.3 Agent Patterns
* **Edit loop**: watch source, rebuild, render a snapshot, audit, report; stop the watcher when the task ends, never leave orphans.
* **Debounce writes**: editors save in bursts; the default 0.5 s coalescing window absorbs them into one rebuild.
* **Log everything**: each rebuild records trigger file, command, exit code, and duration for the audit trail.
* **Headless parity**: the same watch command runs in CI with `--once` plus a timeout instead of blocking forever.

---

## Section 25: Demo Model Gallery & Parametric Assemblies

The skill ships six parametric demo assemblies that prove the full pipeline: named dimensions in, Section 23 verified parts out, rendered live in the sandbox model bar with parts plus cut lists.

### 25.1 The Six Demos
| Slug | Assembly | Parts | Domain |
| :--- | :--- | :--- | :--- |
| `garage_storage` | Storage wall: twin wardrobes, open bay, bridge cabinet | 39 | Casework |
| `l_desk` | Corner desk: pedestal, tray, riser, divided hutch | 27 | Furniture |
| `fpv_freestyle` | 5 inch true X: profiled plates, 6mm arms, 3-blade props | 58 | RC aircraft |
| `fpv_racer` | 3 inch pod racer: profiled plates, canopy, 3-blade props | 44 | RC aircraft |
| `cnc_gantry` | Benchtop mill: rails, beam, Z head, steppers | 27 | Machine tools |
| `enclosure` | Vented box: slatted lid, ports, fan grille, PCB | 26 | Electronics |

### 25.2 Generator Workflow (`scripts/demo_models.py`)
```bash
# Emit models/*.json plus the sandbox viewer bundle
python scripts/demo_models.py build

# Verify counts, materials, exact non-overlap, and gravity support
python scripts/demo_models.py --self-test
```
Regeneration rule: edit the generator, rebuild, never hand-edit `models/` or `sandbox/demo_models.js`. Every build rechecks exact part counts, zero interpenetration, and per part support before writing. The generator supports boxes, Y and Z cylinders, and profiled `plate` parts (outline plus holes from `scripts/outlines.json`, traced from published open frame CAD).

### 25.3 Gallery Usage
Open the sandbox, pick a model in the unified model bar, and orbit the auto-framed assembly. Demos swap the inspector to assembly info plus a grouped cut list; render modes, export, and co-pilot shortcuts (`garage`, `desk`, `freestyle`, `racer`, `gantry`, `enclosure`) all work on demos. The wishbone hero model is one click away with full state restore.

---

## Directives

* **Architectural Compliance**: When synthesizing or scaffolding project code, align generated components with Code Scaffold architectural specification standards.
* **Precision Drafting Backend**: Route headless 2D drafting, DXF interchange, drawing audit, and sheet plotting through cadcraft (CLI, MCP, or control channel) per Sections 16 to 20; verify business critical sheets in AutoCAD or ZWCAD before release.
* **Deterministic Parameter Naming**: All physical dimensions must be named constants defined at the head of the model file : magic numbers are strictly forbidden.
* **Topology Optimization Governance**: When topology optimization is requested, run `scripts/topo_engine.py` (never heuristic guesses) and emit the Structural Verification Report. Explicitly warn the user if computed Factor of Safety falls below target FS or `1.5`, and note FDM anisotropy/infill assumptions and single-part 2D plane-stress caveats.
* **Transactional Hygiene**: In FreeCAD scripts, always wrap feature generation in `openTransaction` and `commitTransaction`, with explicit `abortTransaction` calls in exception blocks.
* **Format Decision Protocol**:
  * Use **STEP** for mechanical engineering exchange and CNC machining.
  * Use **STL / 3MF** for additive manufacturing and mesh slicing.
  * Use **DXF** for laser cutting, waterjet profiling, and 2D drafting; DXF is the required interchange format for cadcraft round-trips until DWG is verified lossless.
  * Use **glTF/GLB** for Three.js web embedding and AR visualization.
* **4-Part Dynamic Joint Audit & Concave Bevel Ban**: Never sign off multi-part joints on nominal `0.000 mm^3` collision checks alone. Run `scripts/joint_audit.py dynamic-audit` (station profile, `+/- 85 to 90%` wiggle envelope, insertion sweep, pullout bite, and `ov_gt50_cm2 == 0.00`), obey the Section 23.5 bans (`hull()` on concave profiles, wrong dovetail tip chamfer width, stair-stepped `> 0.40 mm` chamfers), and enforce `joint_audit.py hash-lock` / `hash-verify` whenever retrofitting already-printed parts.
* **Joint Retention & Positive Securing Gate**: Never deliver multi-part assemblies that merely touch or slide together without engineered retention. Before modeling final connection features, follow Section 23.4 and `references/JOINT_RETENTION.md`: present tailored securing options with ONE Best Recommendation, explicit caveats/failure modes, material-matched adhesive compatibility, hardware BOM items, and offer a 12-minute Fit Test Coupon before multi-hour prints.
* **Canonical Part Reuse & Cut Sheet Multiplicity**: Follow Section 23.6 on every multi-part design. NEVER generate duplicate geometry code or duplicate `.stl`/`.step`/`.dxf` files for rigidly identical parts (`upper_left`, `upper_right`, etc.). Model once, instance `N` times for assembly visualization, export **one canonical file per unique shape**, keep asymmetric chiral `LH/RH` mirror pairs separate only when reflection is not a rigid rotation, and always ship a deduplicated Cut Sheet (`cad/bom/cut_sheet.md` / `.csv`) listing exact `Qty to Make` and assembly positions. Run `scripts/cut_sheet.py audit-stl` to confirm zero redundant duplicate STL exports before release.
* **Part Ownership**: Every board, leg, rail, slat, and sheet good holds a dedicated, non-overlapping spatial boundary per Section 23; mating faces coincide exactly, voids belong to their host part, and the union-volume check passes before release.
* **Live Reload Discipline**: Prefer native watcher surfaces per Section 24 (FreeCAD observers, OpenSCAD auto reload, CQ-editor autoreload, AutoCAD reactors); use `scripts/file_watcher.py` everywhere else, and never leave a watcher running past its task.
