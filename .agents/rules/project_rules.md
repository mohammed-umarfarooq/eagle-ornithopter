# Project Aquila Orni-2 — Workspace Agent Rules

This ruleset applies to all agents, subagents, and chat sessions operating in `c:\Users\moham\Downloads\eagle`.

## 1. Self-Contained Isolation & Easy Removal (Mandatory)
- **ALL new simulator code, Python virtualenvs, pip caches, npm caches, `node_modules`, Blender scripts, `.glb` assets, renders, logs, and tests MUST live strictly inside `c:\Users\moham\Downloads\eagle\aquila_sim_v2\`**.
- **NEVER run global `pip install` or global `npm install -g`**. Always install into `aquila_sim_v2\.venv\` with `PIP_CACHE_DIR=c:\Users\moham\Downloads\eagle\aquila_sim_v2\.cache\pip` and into `aquila_sim_v2\web_sim\node_modules\` with `npm_config_cache=c:\Users\moham\Downloads\eagle\aquila_sim_v2\.cache\npm`.
- **NEVER modify or overwrite `Eagle_Ornithopter_Week1/`** — treat it as a read-only engineering source of truth.
- Deleting `aquila_sim_v2\` (or running `aquila_sim_v2\cleanup_aquila_sim.ps1`) MUST remove 100% of the simulator and its installed packages with zero remnants elsewhere on the machine.

## 2. Continuity & Documentation Synchronization
- Read [`AGENTS.md`](file:///c:/Users/moham/Downloads/eagle/AGENTS.md) and [`MEMORY.md`](file:///c:/Users/moham/Downloads/eagle/MEMORY.md) at the start of every new session before touching code.
- Immediately update [`MEMORY.md`](file:///c:/Users/moham/Downloads/eagle/MEMORY.md) and relevant files in [`docs/`](file:///c:/Users/moham/Downloads/eagle/docs/) after completing any stage, test milestone, bug fix, or spec change so another agent can resume seamlessly.

## 3. Zero Low-Effort Shortcuts & Legacy Bans
- **BANNED LEGACY ARTIFACTS:** Never reuse or copy physics or meshes from `simulation/viewers/aquila_flight_sim.html`, `Eagle_Ornithopter_Visual_Reference/Eagle_Ornithopter_3D_Reference.blend`, `Eagle_Ornithopter_Visual_Reference/01_Main_Concept/Main_3D_Concept.png` (fake AI concept art), or low-poly `meshes/collision/*.stl`.
- Build 100% from scratch using audited parameters from `Eagle_Ornithopter_Week1/`.
- Never fabricate engineering numbers, aerodynamic constants, or test results.

## 4. Real-World Robot Eagle Visual Standard
- The 3D model (`aquila_sim_v2/assets/Eagle_Aquila_Master.glb`) must look like an authentic flying robotic eagle (e.g., Clear Flight Solutions Robird, Thomas Sand Golden Eagle, E-Flap, SmartBird): sculpted composite eagle silhouette, hooked beak + pitot nares, carbon spars + battens, `Icarex 31` ripstop wings, slotted `P6–P10` primaries, 12-retrix fan tail, retractable talons, and exact working internal drivetrain (`2830` motors, `24:1` gears, `4-bar` crank-rockers, sliding `3S` LiPo, `STM32H7` FC, tail servos/pushrods) exposed via X-Ray Cutaway mode.
- Never use primitive UV-sphere heads, flat box wings, or sci-fi fantasy armor.

## 5. Mandatory Stage Quality Gates
- **Stage 1 (Physics):** 100% pass on headless MuJoCo/Python verification tests (mass/CoM parity, Grashof kinematics, motor/battery dynamics, cruise trim, glide, thermal soaring, ground contact) before Stage 2/3 integration.
- **Stage 2 (3D Model):** Render headless Blender turnaround, close-up head/wingtip/tail, wing-stroke, and X-Ray cutaway PNGs and visually inspect them via `read_file` before Stage 3.
- **Stage 3 (Web App):** Verify live 500 Hz backend → 60 Hz binary WebSocket → Three.js WebGPU/WebGL2 rendering, all 14+ controllable DOFs, all 4 view modes, and CSV telemetry export.
