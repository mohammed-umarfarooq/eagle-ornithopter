# Project Aquila Orni-2 — Bio-Inspired Eagle Ornithopter Simulator

A physics-authentic **0.95 kg, 1.50 m wingspan** eagle ornithopter digital twin built on **MuJoCo 4.0.1** (`2000 Hz` rigid-body & BLDC powertrain physics + `500 Hz` unsteady aerodynamics) paired with a zero-dependency **8-card interactive Live Telemetry Scope** (`http://127.0.0.1:8765`, auto-docked split-screen).

| Sculpted Eagle Cover (`[X]`) | X-Ray Cutaway & Mechanics | CFD Wind Streamlines (`[W]`/`[V]`) |
| :---: | :---: | :---: |
| ![Eagle Cover](aquila_sim_v2/renders/eagle_cover_three_quarter.png) | ![X-Ray Cutaway](aquila_sim_v2/renders/eagle_xray_closeup_side.png) | ![Wind Streamlines](aquila_sim_v2/renders/eagle_wind_streamlines.png) |

---

## Key Features

- **Real Electromechanical Drivetrain (`24:1` Dual X2830-1000KV + Grashof 4-Bar):**
  - Dual `Sunnysky X2830-1000KV` BLDC solver (`Kv = 1000`, `Rm = 0.085 Ω`, `I0 = 0.60 A`, 3S 1300 mAh LiPo voltage sag, real mechanical power & freewheel coast).
  - Involute compound spur gears (`12T→60T` & `10T→48T`) driving closed-loop Grashof 4-bar linkages (`20.779 mm` cranks, `65 mm` con-rods, `45 mm` shoulder horns) and a sliding `145 g` `3S` LiPo battery (`±14 mm` CG trim rail).
- **3-Segment Z-Fold Feathered Wings & Unsteady Aerodynamics:**
  - `Humerus (195 mm) + Forearm (180 mm) + Hand (115 mm)` Z-fold (`1.491 m` open → `1.181 m` M-swoop → `0.369 m` compact fold).
  - 30 individually pivoted, Z-staggered shingle-overlapped feathers (`T1–T4`, `S1–S5`, `P5–P10`) with slotted wingtip primaries, active alula, and `UnsteadyOrnithopterAero` (`mj_applyFT` body wrenches + leading-edge suction + active `flap_ddot`).
- ***RAVEN*-Inspired Articulated Bipedal Legs:**
  - True foot-ground contact locomotion (zero fake body thrusters): hip abduction, hip pitch, pelvis-mounted knee actuators + pushrods, ankle servos + elastic catapult springs, compliant subtalar feet, and 4-toe claws.
  - Supports **Walking/Steering**, **Catapult Jump Takeoff (`[Enter]`)**, **Wing-Thrust Takeoff (`[U]`)**, **Stationary Flap (`[K]`)**, and **Flare-to-Stand Braking Landing / Auto-Land (`[L]`)**.
- **Onboard Physical Sensor Suite (`84` MuJoCo Sensors):**
  - `7×5` head ToF depth grid (`20 Hz` 3D LiDAR point cloud), `7×` chin/keel LiDAR rangefinders (`100 Hz` AGL), Pitot & Optical Flow velocimeters, IMU gyro/accel with SO(3) attitude filter, magnetometer, GNSS, barometer, `28` joint encoders, `6` actuator load cells, and `6` foot/toe touch sensors.
- **Live Split-Screen 8-Card Telemetry Scope:**
  - Real-time `<canvas>` charts for Forces, Altitude, Speeds, Attitude, Wingbeat/Power, GRF/Pin Error, 3D Perspective LiDAR Point Cloud, and 2D Click-to-Land Map, plus live CSV export and flight-deck controls.

![Live Telemetry Scope](aquila_sim_v2/renders/scope_cards78_verify.png)

---

## Repository Structure

```text
eagle/
├── aquila_sim_v2/                  # Self-contained simulator sandbox
│   ├── assembly/
│   │   ├── cad/                    # Parametric CAD & MJCF builders (Step 1 → Stage 4)
│   │   ├── meshes/                 # Generated .obj CAD & plumage meshes
│   │   ├── mjcf/                   # Modular MuJoCo XML assemblies
│   │   ├── physics/                # Flight brain, drivetrain, Stage 1–4 physics sims
│   │   ├── step01_motor/           # Standalone X2830 motor bench
│   │   └── viewers/                # OpenGL MuJoCo viewers, aero overlay & Live Scope
│   ├── core/                       # Aerodynamics, powertrain, kinematics, sensor suite, env
│   ├── renders/                    # Verified OpenGL renders, plots, and showcase media
│   ├── reports/                    # Engineering reports
│   ├── scripts/                    # Plot/CSV/HTML exporters & showcase generators
│   ├── tests/                      # Automated pytest verification suite
│   ├── launch_stage4_cliff_flight.ps1 / .bat
│   ├── launch_stage4_flat_flight.bat
│   ├── launch_stage1_wing_bench.ps1 / .bat
│   ├── launch_stage2_leg_bench.ps1 / .bat
│   ├── launch_stage3_integrated_bench.ps1 / .bat
│   ├── cleanup_aquila_sim.ps1      # One-command clean removal of simulator artifacts
│   └── requirements.txt
├── docs/                           # Architecture, 3D blueprint, spec & revision guides
├── cad_source/                     # Reference CAD source files
├── Eagle_Ornithopter_Week1/        # Read-only engineering spreadsheets, drawings & literature
├── Aquila_Research_Physics_Presentation/
├── AGENTS.md                       # Project operating manual
├── GEMINI.md                       # Workspace rules
└── MEMORY.md                       # Living milestone & verification log
```

---

## Setup & Installation (Windows, Isolated Virtualenv)

All simulator dependencies stay **100% isolated** inside `aquila_sim_v2\.venv_gpu` (Python 3.13+ recommended, tested on Python 3.13.14 + MuJoCo 4.0.1).

```powershell
# 1. Clone the repository
git clone https://github.com/mohammed-umarfarooq/eagle-ornithopter.git
cd eagle-ornithopter

# 2. Create an isolated virtual environment inside aquila_sim_v2\
python -m venv aquila_sim_v2\.venv_gpu

# 3. Install dependencies
.\aquila_sim_v2\.venv_gpu\Scripts\python.exe -m pip install --upgrade pip
.\aquila_sim_v2\.venv_gpu\Scripts\python.exe -m pip install -r aquila_sim_v2\requirements.txt
```

---

## How to Run

### 1. Stage 4 — Full Flight Simulator + Split-Screen Live Scope (Recommended)

**Alpine Cliff-to-Valley World (Default, `Z = 36.0 m` cliff):**
```powershell
powershell -ExecutionPolicy Bypass -File .\aquila_sim_v2\launch_stage4_cliff_flight.ps1
```
*(Or double-click `aquila_sim_v2\launch_stage4_cliff_flight.bat`.)*

**Pure Flat Land World (`Z = 0.0 m`):**
```powershell
powershell -ExecutionPolicy Bypass -File .\aquila_sim_v2\launch_stage4_cliff_flight.ps1 -Flat
```
*(Or double-click `aquila_sim_v2\launch_stage4_flat_flight.bat`.)*

**Optional flags:**
- `-NoPlots`: Launch only the MuJoCo 3D window without auto-opening the browser telemetry scope.
- `-Gimbal`: Launch in wind-tunnel gimbal mode.

### 2. Modular Verification Benches (Steps 1–3)

```powershell
# Step 1: Single X2830-1000KV Motor Bench
powershell -ExecutionPolicy Bypass -File .\aquila_sim_v2\launch_step01_motor.ps1

# Milestone 1: 24:1 Involute Gears + 4-Bar Linkage Bench
powershell -ExecutionPolicy Bypass -File .\aquila_sim_v2\launch_m1_drivetrain.ps1

# Milestone 2: Wind-Tunnel Wings & Unsteady Aero
powershell -ExecutionPolicy Bypass -File .\aquila_sim_v2\launch_m2_wings_aero.ps1

# Stage 1: Multi-Piece Z-Fold Feathered Wing Bench
powershell -ExecutionPolicy Bypass -File .\aquila_sim_v2\launch_stage1_wing_bench.ps1

# Stage 2: Motorized RAVEN Bipedal Walking Legs Bench
powershell -ExecutionPolicy Bypass -File .\aquila_sim_v2\launch_stage2_leg_bench.ps1

# Stage 3: Lab-Integrated Eagle (flat 50 m × 50 m arena)
powershell -ExecutionPolicy Bypass -File .\aquila_sim_v2\launch_stage3_integrated_bench.ps1
```

### 3. Run Automated Verification Tests (`pytest`)

```powershell
$env:PYTHONPATH = (Get-Location).Path
.\aquila_sim_v2\.venv_gpu\Scripts\python.exe -m pytest .\aquila_sim_v2\tests -v
```

### 4. Export Telemetry Plots, CSVs & HTML Report

```powershell
$env:PYTHONPATH = (Get-Location).Path
.\aquila_sim_v2\.venv_gpu\Scripts\python.exe -m aquila_sim_v2.scripts.export_simulation_plots
```

---

## Flight & Viewer Controls (Stage 4)

| Key | Action |
| :--- | :--- |
| **`U`** | **Wing-Thrust Takeoff** from land (flaps wings, builds thrust, lifts off & climbs) |
| **`K`** | Toggle **Flap In Place** on land (`GROUND_FLAP`) |
| **`M`** | Toggle **Run + Flap** mode (`GROUND_WING`: spread wings & sprint) |
| **`Hold ↑ / ↓`** | Ground `WALK`: walk / stop \| `GROUND_FLAP` / `GROUND_WING` / `AIR`: ramp & hold thrust `0 ↔ 100%` |
| **`Hold ← / →`** | Ground: steer Left/Right \| In Air: coordinated bank + tail turn |
| **`Enter`** | Ground: **Catapult Jump Leap** \| In Air: toggle **Flap Cruise ↔ Motor-Off Soar Glide** |
| **`Hold 8 / 9`** *(or Numpad)* | Pitch **UP Climb** / **Steep Nose Dive** (`-45°` to `-75°` + auto recovery) |
| **`D` / `F` / `L`** | Toggle **M-Swoop Dive** / Toggle **Flare** / Toggle **Auto-Land** (best safe spot) |
| **`X` / `Y`** | Cycle **Eagle Cover** (`Covered → X-Ray → Skeleton`) / Toggle **Livery** (`Golden / Bald`) |
| **`T` / `G` / `V` / `W`** | Toggle `3.5 m/s` Wind / Dryden Gusts / 3D Force Vectors & Wake / CFD Wind Streamlines |
| **`Space` / `C`** | Pause / Resume \| Cycle Camera (`CHASE / SIDE / TOP / EAGLE EYE POV`) |
| **`B` / `R` / `End`** | Open & tile **Live Telemetry Scope** \| Reset upright onto start point |

---

## Documentation

- [`docs/SIMULATOR_SPECIFICATION.md`](docs/SIMULATOR_SPECIFICATION.md) — Physical constants, powertrain, unsteady aero & flight modes
- [`docs/3D_MODEL_BLUEPRINT.md`](docs/3D_MODEL_BLUEPRINT.md) — Station geometry, rigid-body hierarchy & PBR materials
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — Folder layout & simulation architecture
- [`docs/DEVELOPMENT_GUIDE.md`](docs/DEVELOPMENT_GUIDE.md) — Development, testing & removal workflow
- [`MEMORY.md`](MEMORY.md) — Milestone progress & verified test metrics

---

## Clean Removal

To remove the isolated `.venv_gpu`, caches, and simulator files without touching `Eagle_Ornithopter_Week1/`:
```powershell
powershell -ExecutionPolicy Bypass -File .\aquila_sim_v2\cleanup_aquila_sim.ps1
```
