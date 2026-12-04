# Aquila Orni-2 — System Architecture & Self-Contained Layout

---

## 1. Self-Contained Directory Tree

Everything installed, built, cached, or generated resides **strictly** inside `aquila_sim_v2/`:

```text
c:\Users\moham\Downloads\eagle\
├── .agents/rules/project_rules.md     # Workspace agent rules
├── AGENTS.md                          # Master operating manual & piece-by-piece rules
├── GEMINI.md                          # Concise directive index
├── MEMORY.md                          # Living progress, audited issues & handover log
├── docs/                              # Architecture, specs, 3D blueprint, dev guide, dossier
├── Eagle_Ornithopter_Week1/           # READ-ONLY research & audited baseline
│
└── aquila_sim_v2/                     # 100% SELF-CONTAINED SIMULATOR SANDBOX
    ├── cleanup_aquila_sim.ps1         # 1-command complete clean removal
    ├── launch_step01_motor.ps1        # Step 1 live motor bench launcher
    ├── launch_stage4_cliff_flight.ps1 # Stage 4 live MuJoCo OpenGL cliff flight viewer
    ├── .cache/                        # Local pip & Warp CUDA caches
    ├── .venv_gpu/                     # Single isolated Python 3.13.14 env (mujoco, warp, pytest)
    ├── assembly/                      # Clean piece-by-piece build + native MuJoCo viewers
    │   ├── specs.yaml                 # Single verified baseline spec
    │   ├── cad/                       # Blender 5.2 per-part mesh generators
    │   ├── meshes/                    # Exported rigid-body .obj part meshes
    │   ├── physics/                   # Stage 1–4 rigid-body + unsteady aero MuJoCo wrappers
    │   └── viewers/                   # Native MuJoCo OpenGL viewers + live vector/wake overlay
    ├── brain/                         # GPU Vortex Wake (Warp) & RL flight controller modules
    ├── core/                          # Unsteady aerodynamics & ISA/Dryden/thermal atmosphere
    ├── scripts/                       # Spec checks & headless telemetry/plot/render exporter
    ├── renders/                       # MuJoCo OpenGL PNGs, CSV logs & SVG/HTML plot reports
    ├── tests/                         # Automated pytest gates per step
    └── logs/                          # Flight test telemetry logs
```

---

## 2. 1:1 Physics-to-Visual Data Flow (Native MuJoCo OpenGL)

```text
[Step-by-Step Build & Verification in MuJoCo 4.0.1]
   Each mechanical piece (motor rotor, 60T/10T layshaft, 48T crank, 65mm con-rod,
   sliding LiPo, inner/outer wing, femur/tarsus/foot, tail) is a real MuJoCo rigid body.
   |
   |-- Live Native Simulation: `mujoco.viewer` (GLFW/OpenGL) at 500 Hz aero / 2000 Hz solver
   |     - Live [V] 3D strip lift/thrust/gravity/tail force vectors & wingtip wake capsules
   |     - Live [G] Dryden gusts, [T] Ridge wind, [8/9] Climb/Swoop, [F] Flare airbrake
   |
   |-- Quantitative Engineering Export (`scripts/export_simulation_plots.py`)
         - Headless `mujoco.Renderer` force-vector snapshots in `renders/stage4/`
         - Telemetry CSVs, vector SVG plots, and `simulation_report.html` in `renders/plots/`
```
