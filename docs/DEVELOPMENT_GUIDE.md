# Aquila Orni-2 — Isolated Development, Testing & Removal Guide

All tools and dependencies stay **100% inside `c:\Users\moham\Downloads\eagle\aquila_sim_v2\`**.

---

## 1. Environment Setup (Single Python `.venv_gpu`, Zero Global Installs)

```powershell
# Python 3.13.14 virtualenv with mujoco 4.0.1, numpy, scipy, pyyaml, warp, pytest:
$PyGpu = "c:\Users\moham\Downloads\eagle\aquila_sim_v2\.venv_gpu\Scripts\python.exe"
$env:PIP_CACHE_DIR = "c:\Users\moham\Downloads\eagle\aquila_sim_v2\.cache\pip"
```

---

## 2. Piece-by-Piece Build & Verification Commands

### Step 1 — Single Motor (`Sunnysky X2830-1000KV`)
```powershell
# 1. Generate motor CAD meshes (.obj) & studio verification PNG in Blender 5.2 LTS
blender --background --python "c:\Users\moham\Downloads\eagle\aquila_sim_v2\assembly\cad\build_step01_motor_cad.py"

# 2. Run Step 1 automated motor physics & CAD tests
& "c:\Users\moham\Downloads\eagle\aquila_sim_v2\.venv_gpu\Scripts\python.exe" -m pytest "c:\Users\moham\Downloads\eagle\aquila_sim_v2\tests\test_step01_motor.py" -v

# 3. Launch live 3D interactive Motor Test Bench
powershell -ExecutionPolicy Bypass -File "c:\Users\moham\Downloads\eagle\aquila_sim_v2\launch_step01_motor.ps1"
```

### Stage 4 — MuJoCo Alpine Cliff Flight (`1.0x` Split-Screen + 6-Chart Interactive Scope + Plot Exporter `01-06`)
```powershell
# Launch Stage 4 MuJoCo OpenGL Cliff Flight Viewer + Auto-Docked 6-Chart Interactive Scope (Left 55% / Right 45%):
# Controls: [M] Ground WALK<->WING FLAP | [Up/Dn] Persistent Thrust Ramp/Walk | [Enter] Leap or Flap/Soar
#           [8/9] or [Numpad 8/9] Climb / Steep Nose Dive | [D] M-Swoop | [F] Flare | [Space] Pause | [R] Reset
powershell -ExecutionPolicy Bypass -File "c:\Users\moham\Downloads\eagle\aquila_sim_v2\launch_stage4_cliff_flight.ps1"

# Launch MuJoCo 3D window alone without auto-opening the browser scope:
powershell -ExecutionPolicy Bypass -File "c:\Users\moham\Downloads\eagle\aquila_sim_v2\launch_stage4_cliff_flight.ps1" -NoPlots

# Export telemetry CSVs (01-06), vector SVG engineering charts (01-06), HTML report & 4 OpenGL force-vector/touchdown renders:
$env:PYTHONPATH = "c:\Users\moham\Downloads\eagle"
& "c:\Users\moham\Downloads\eagle\aquila_sim_v2\.venv_gpu\Scripts\python.exe" -m aquila_sim_v2.scripts.export_simulation_plots

# Run full automated pytest verification suite (49 tests):
& "c:\Users\moham\Downloads\eagle\aquila_sim_v2\.venv_gpu\Scripts\python.exe" -m pytest "c:\Users\moham\Downloads\eagle\aquila_sim_v2\tests" -v
```

---

## 3. Clean One-Command Removal (Leaves Zero Remnants)

To remove the entire simulator, `.venv_gpu`, caches, CAD assets, renders, and logs cleanly without touching `Eagle_Ornithopter_Week1/`:
```powershell
powershell -ExecutionPolicy Bypass -File "c:\Users\moham\Downloads\eagle\aquila_sim_v2\cleanup_aquila_sim.ps1"
```
(Or simply delete `c:\Users\moham\Downloads\eagle\aquila_sim_v2\`.)
