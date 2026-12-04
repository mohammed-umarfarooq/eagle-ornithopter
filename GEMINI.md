# Project Aquila Orni-2 — Gemini / Antigravity Workspace Rules

> Refer to [`AGENTS.md`](file:///c:/Users/moham/Downloads/eagle/AGENTS.md) for the complete canonical specification, architecture, tooling paths, and stage checklists, and [`MEMORY.md`](file:///c:/Users/moham/Downloads/eagle/MEMORY.md) for live progress and handover state.

### Summary of Non-Negotiable Directives
1. **100% Self-Contained in `aquila_sim_v2/`**: All new code, `.venv`, pip/npm caches, `node_modules`, Blender scripts, `.glb` assets, renders, and tests MUST reside strictly inside `c:\Users\moham\Downloads\eagle\aquila_sim_v2\`. Zero global installs, zero files in AppData/Temp/Desktop.
2. **Easy One-Step Removal**: Deleting `aquila_sim_v2\` must cleanly remove the entire simulator and all dependencies without touching `Eagle_Ornithopter_Week1/`.
3. **Update `MEMORY.md` & `docs/` Synchronously**: Record every completed milestone, verified number, file path, and open issue immediately so any subsequent agent can continue seamlessly.
4. **No Legacy Trash & No AI-Art Drift**: Never reuse `aquila_flight_sim.html`, `Eagle_Ornithopter_3D_Reference.blend`, `collision/*.stl`, or `Main_3D_Concept.png`.
5. **Research-Anchored Engineering**: Every mass, CoM coordinate, airfoil table, linkage dimension, and motor constant comes strictly from `Eagle_Ornithopter_Week1/` (audited in `INDEPENDENT_CALCULATION_AUDIT_REPORT.md` & `generate_all_spreadsheets.py`).
6. **Hardware-Aware High-Craft Stack**: Python 3.14 + MuJoCo + SciPy + FastAPI (`500 Hz`) → Binary WebSocket (`60 Hz`) → Blender 5.2 LTS rigged `.glb` → Vite + TypeScript + Three.js WebGPU/WebGL2 (`60 FPS` on RTX 4050 6 GB).
7. **Hard Stage Gates**: Do not advance stages without passing automated physics tests (Stage 1), visually inspecting Blender close-up + X-Ray renders (Stage 2), and verifying live end-to-end 60 FPS flight + controls (Stage 3).
