# Project Aquila Orni-2 — Agent & Developer Operating Manual

> **CRITICAL DIRECTIVE**: Every AI assistant, agent, or developer working in `c:\Users\moham\Downloads\eagle` MUST read this file and [`MEMORY.md`](file:///c:/Users/moham/Downloads/eagle/MEMORY.md) first, and follow all rules below so work can be paused and resumed cleanly across sessions with zero loss of quality or stray files.

---

## 1. Self-Contained Isolation & Clean Uninstall Invariant

1. **Single Isolated Sandbox Directory (`aquila_sim_v2/`):**
   - ALL simulator code, Python virtual environment (`aquila_sim_v2\.venv_gpu`), local package caches (`aquila_sim_v2\.cache\pip`, `aquila_sim_v2\.cache\warp`), Blender generation scripts, CAD meshes (`aquila_sim_v2\assembly\meshes\`), UE5 project (`aquila_sim_v2\ue5_aquila\`), verification renders (`aquila_sim_v2\renders\`), tests (`aquila_sim_v2\tests\`), and flight logs (`aquila_sim_v2\logs\`) MUST stay inside `c:\Users\moham\Downloads\eagle\aquila_sim_v2\`.
   - **NEVER** install packages globally (`pip install` outside `aquila_sim_v2\.venv_gpu`).
   - **NEVER** write temporary caches or build artifacts to `%TEMP%`, `%APPDATA%`, `Desktop`, or system Python.
2. **Read-Only Week 1 Archive:**
   - `Eagle_Ornithopter_Week1/` contains the project's verified research library, spreadsheets, technical drawings, and audit report. **NEVER modify or delete files inside `Eagle_Ornithopter_Week1/`**.
3. **One-Action Clean Removal:**
   - Running `aquila_sim_v2\cleanup_aquila_sim.ps1` (or deleting `aquila_sim_v2/`) MUST completely remove the simulator and every dependency installed for it.

---

## 2. Mandatory Continuity & Documentation Protocol

1. **[`MEMORY.md`](file:///c:/Users/moham/Downloads/eagle/MEMORY.md) (Living Handover Log):**
   - Update immediately after finishing any step, test suite, or bug fix—with **honest** status (`DONE` / `IN_PROGRESS` / `PENDING` / `BLOCKED`), verified metrics, exact file paths, and exact run commands.
2. **Canonical Docs in `docs/`:**
   - [`docs/SIMULATOR_SPECIFICATION.md`](file:///c:/Users/moham/Downloads/eagle/docs/SIMULATOR_SPECIFICATION.md): Locked physical constants, powertrain, unsteady aerodynamics, controllable DOFs, and ground-to-flight modes.
   - [`docs/3D_MODEL_BLUEPRINT.md`](file:///c:/Users/moham/Downloads/eagle/docs/3D_MODEL_BLUEPRINT.md): Exact station geometry, real-world robot eagle aesthetic, 1:1 rigid-body part hierarchy, PBR materials, and X-Ray internals.
   - [`docs/ARCHITECTURE.md`](file:///c:/Users/moham/Downloads/eagle/docs/ARCHITECTURE.md): Folder layout, 1:1 MuJoCo->UE5 part sync, ZeroMQ schema, and UE5 pipeline.
   - [`docs/DEVELOPMENT_GUIDE.md`](file:///c:/Users/moham/Downloads/eagle/docs/DEVELOPMENT_GUIDE.md): Isolated `.venv_gpu` setup, Blender CLI commands, piece-by-piece test/viewer commands, UE5 launch, and cleanup.

---

## 3. Anti-Trash, Real-Mechanics & Piece-by-Piece Rules

1. **Banned Legacy Assets & Shortcuts:**
   - Do **NOT** reuse `simulation/viewers/aquila_flight_sim.html`, `Eagle_Ornithopter_Visual_Reference/Eagle_Ornithopter_3D_Reference.blend`, `simulation/models/orni2_description/meshes/collision/*.stl`, or `Eagle_Ornithopter_Visual_Reference/01_Main_Concept/Main_3D_Concept.png`.
   - Do **NOT** fake mechanical joints, substitute arcade formulas, or pack detached linkages into one unaligned bone rig. Every moving part in `MuJoCo` drives its corresponding 3D mesh 1:1.
2. **Authoritative Engineering Sources:**
   - **Mass, CoM, Dimensions & Parts:** [`Eagle_Ornithopter_Week1/04_Engineering_Specifications/generate_all_spreadsheets.py`](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/04_Engineering_Specifications/generate_all_spreadsheets.py) and [`Eagle_Ornithopter_Week1/07_Project_Validation/INDEPENDENT_CALCULATION_AUDIT_REPORT.md`](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/07_Project_Validation/INDEPENDENT_CALCULATION_AUDIT_REPORT.md).
   - **Mechanism & Linkages:** [`Eagle_Ornithopter_Week1/04_Engineering_Specifications/MECHANISM_ANALYSIS.md`](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/04_Engineering_Specifications/MECHANISM_ANALYSIS.md) and [`Eagle_Ornithopter_Week1/03_Model_Visuals/Mechanical_Assembly.png`](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/03_Model_Visuals/Mechanical_Assembly.png).
   - **Airfoil & Biomimicry:** [`Eagle_Ornithopter_Week1/02_Technical_Drawings/DIMENSION_SPECIFICATIONS.md`](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/02_Technical_Drawings/DIMENSION_SPECIFICATIONS.md) and [`Eagle_Ornithopter_Week1/05_Research_Library/SCIENTIFIC_LITERATURE_INVESTIGATION.md`](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/05_Research_Library/SCIENTIFIC_LITERATURE_INVESTIGATION.md) (`DeLaurier 1993`, `Tucker 1993`, `Fan & Mulleners 2024`, `Gehrke & Mulleners 2024`, `Zufferey 2022`, `Tapia 2023`, `He 2026 FlapSim`, `Shin et al. 2024 RAVEN`).
3. **Strict Piece-by-Piece Verification Protocol:**
   - Never advance to the next mechanical subsystem until the current step passes `pytest`, renders cleanly via Blender (`read_file` visual check), and is approved in live 3D simulation by the user:
     - **Step 0:** Clean baseline & docs sync.
     - **Step 1:** Single `Sunnysky X2830-1000KV` motor on bench.
     - **Step 2:** `24:1` compound spur gears (`12T→60T` & `10T→48T`).
     - **Step 3:** Grashof 4-bar linkages (`65 mm` con-rod + shoulder rocker).
     - **Step 4:** Sliding `3S 1300 mAh` LiPo battery (`±14 mm` rail) & wiring.
     - **Step 5:** Stepped carbon wings, wrist-fold, root twist, alula, `P6–P10` & unsteady aero.
     - **Step 6:** *RAVEN*-style articulated legs, walking/hopping, jump-takeoff & perching.
     - **Step 7:** 3-DOF tail, head gimbal, fixed non-black PBR eagle skin + X-Ray cutaway.
     - **Step 8:** 1:1 Unreal Engine 5.7 integration, matching landscape, Niagara wake, FPV fix, and UMG/Gamepad controls.

---

## 4. Machine Environment & Tooling Baseline

- **OS:** Windows 10/11
- **GPU:** `NVIDIA GeForce RTX 4050 Laptop GPU (6141 MiB VRAM)` — Target **MuJoCo 4.0.1 + Python** + **Unreal Engine 5.7.4**.
- **Verified Tools:** `aquila_sim_v2\.venv_gpu` (`Python 3.13.14`), `blender` (`Blender 5.2.0 LTS`), `UE 5.7.4` (`C:\Users\moham\Epic Games\UE_5.7`).
