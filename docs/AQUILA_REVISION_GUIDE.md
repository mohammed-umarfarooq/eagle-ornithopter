# Project Aquila Orni-2 — Step-by-Step Revision & Learning Guide

> **Format:** Built one verified piece at a time during live project revision.

---

## 1. Simulation Stack & Architecture

### Item 1.1: Isolated Python Environment (`aquila_sim_v2\.venv_gpu`)
- **What is used:**
  - **Python `3.13.14`** inside a single, self-contained virtual environment at `aquila_sim_v2\.venv_gpu\`.
  - **Core packages:** `mujoco 4.0.1` (rigid-body physics + OpenGL 3D viewer), `numpy` / `scipy` (math & kinematics), `pyyaml` (reading `specs.yaml`), and `pytest` (automated verification).
  - **Zero external web frameworks:** The browser dashboards (`live_scope.py` and `run_parts_inspector.py`) use Python's built-in `http.server` + plain HTML/Canvas/JS, so no Node.js or external web servers are required.
- **How it is built & used:**
  - Every `.ps1` and `.bat` launcher invokes `aquila_sim_v2\.venv_gpu\Scripts\python.exe` with `PYTHONPATH` set to `c:\Users\moham\Downloads\eagle`.
  - **Why:** Nothing is installed into global Windows Python or `%APPDATA%`. Deleting `aquila_sim_v2\` removes 100% of the simulator cleanly.

---

### Item 1.2: What Runs the Physics & 3D World (MuJoCo)
- **What it is:**
  - **MuJoCo** is the physics simulator — a virtual physics lab that knows gravity, weight, friction, collisions, hinges, and springs.
  - Instead of an animation where things just look like they move, MuJoCo actually **calculates real physical motion** 2,000 times every second. If a wing pushes down on air, or a foot pushes on the ground, or a battery slides forward, the whole bird reacts naturally.
- **How we give the eagle to MuJoCo:**
  - We describe the eagle in a single blueprint file (an `.xml` file) that tells MuJoCo every part's shape, weight, balance point, how parts are connected (spinning motors, hinged knees/wings, sliding battery rail), and where sensors sit.
- **How it works while running:**
  - MuJoCo separates the **blueprint** (fixed sizes and weights) from the **live state** (where every part is right now, how fast it is moving, and what forces push on it), updating 2,000 times per second and drawing the 3D view at 60 frames per second.

---

### Item 1.3: How the 3D Parts & Shapes Are Made
- **What we did:**
  - Every physical part on the eagle — gear teeth, motors, crank arms, carbon wing spars, 30 individual feathers, leg bones, claws, skull, beak, and outer plumage cover — is a real **3D mesh file** (`.obj` files inside `aquila_sim_v2/assembly/meshes/`).
- **How we made them:**
  - Instead of sculpting shapes by eye in an art program, our Python scripts **mathematically generate every 3D part from exact engineering measurements** (millimeter lengths, gear tooth counts, airfoil curves, and pin holes) so gears and linkages line up accurately.
- **How they are used in the simulation:**
  - The MuJoCo blueprint attaches **each moving 3D part to its own real joint**, so when a gear spins or a feather fans out in physics, you see the exact CAD part move 1-to-1.

---

### Item 1.4: How the Flight Brain, Sensors & Browser Window Connect Together
- **The live loop (every fraction of a second):**
  1. **Pilot input:** You press a key in the 3D window or click a button in the browser panel.
  2. **Onboard sensing:** The eagle's 84 sensors (gyro, accelerometer, Pitot airspeed, GNSS, LiDAR, foot touch pads, joint encoders) measure what the eagle is experiencing.
  3. **Flight brain:** Using those sensor readings and your command, the controller decides motor power, wing fold, battery slide, tail angle, and leg posture.
  4. **Aerodynamics & physics:** 500 times per second, the aerodynamics solver computes lift, drag, and thrust on the wings, tail, and body; 2,000 times per second, MuJoCo updates all joints, gears, and ground contacts.
  5. **Display:** The 3D window renders the eagle at 60 FPS on the left while a local web server streams live graphs, LiDAR point clouds, or the Parts Inspector to the browser on the right.

---

### Item 1.5: Automated Verification (`pytest`) — How We Prove Everything Works
- **What it is:**
  - Every part of the eagle has automated test scenarios (`aquila_sim_v2/tests/`) that run the real physics simulator and check exact measurements.
- **What it checks:**
  - **Exact mass & fit:** Confirms the full eagle weighs `0.950 kg` with zero internal part overlaps.
  - **Mechanical accuracy:** Checks the `24:1` gear ratio, `55°` wing stroke, and tight 4-bar linkage pins (`< 0.3 mm` error).
  - **Real behavior:** Verifies bipedal walking, catapult jumping, wing-thrust takeoff, cliff flight, steep nose-dives with pull-up, Auto-Land, X-Ray/cover toggles, the gimbal stand, and the Parts Inspector.
- **Why:** Re-running tests after any edit immediately catches regressions.

---

## 2. What Is Simulated & Engineering Rules

### Item 2.1: The Aquila Orni-2 Robotic Eagle
- **What is simulated:**
  - A full-scale, biomimetic robotic Golden Eagle (**Aquila Orni-2**) built to walk, jump-launch, flap, soar in thermals, swoop-dive, and land on its own claws.
- **Key physical specs (from the Week 1 engineering audit):**
  - **Total weight:** `0.950 kg` (950 grams) across torso, motors, gears, battery, wings, feathers, legs, tail, and head.
  - **Wingspan:** `1.49–1.50 m` fully open, `~1.18 m` in M-swoop, and `~0.37 m` folded for walking.
  - **Power source:** `145 g` `3S 1300 mAh` LiPo battery (`~12.2 V`) on a sliding CG rail.
  - **Propulsion:** Dual `Sunnysky X2830-1000KV` brushless motors driving `24:1` gearboxes and Grashof 4-bar linkages (no propellers).

---

### Item 2.2: The Engineering Rules (No Magic, Real Mechanics & Research Anchoring)
- **Rule 1 — No Fake Forces:** Never pushed by invisible body thrusters or magic stabilization torques. Every motion comes from real motor torque, real aerodynamics, real battery CG shift, or real foot-ground contact. Crashes cut motors and stay fallen until reset.
- **Rule 2 — Piece-by-Piece Verification:** Built and tested one subsystem at a time (Motor → `24:1` Gears → 4-Bar Linkage → Sliding Battery → Folding Wings → *RAVEN* Legs → Integrated Bird → Worlds & Demos).
- **Rule 3 — Research-Anchored Specs:** All masses, dimensions, motor constants, airfoils, and *RAVEN* leg geometry come from `Eagle_Ornithopter_Week1/` (kept read-only) and published literature (`DeLaurier 1993`, `Fan & Mulleners 2024`, `Shin et al. 2024 RAVEN`).
- **Rule 4 — Self-Contained Sandbox:** Everything lives inside `aquila_sim_v2/` for clean maintenance and one-step removal.

---

## 3. How the Physics Works

### Item 3.1: Joints, Closed-Loop Linkages, Cables & Ground Contact
- **Three joint types:**
  - **Free joint (6 DOF):** Allows the torso to move freely in 3D under gravity and air forces *(or pinned in X/Y/Z on the Center Gimbal stand with pitch/roll/yaw free)*.
  - **Hinges:** Used for motors, gears, wing flapping, wing Z-folding, feathers, tail, head, and legs.
  - **Slide joint:** Used for the `145 g` battery pack sliding `±14 mm` forward/aft along its rail.
- **Closed-loop pins:** A 4-bar linkage forms a closed loop (crank → con-rod → shoulder rocker → torso). MuJoCo enforces physical pin constraints that keep the con-rod locked onto the shoulder rocker (`< 0.3 mm` error) while transmitting real force.
- **Tendons (cables & springs):** XT60 battery wires, feather-fanning Dyneema cords, and *RAVEN* leg catapult springs act as real physical tendons that flex and pull as parts move.
- **Ground contact & friction:** Claw pads, belly, head, and wingtips have real collision shapes. Ground reaction forces and friction let the eagle push off to walk, steer, jump, and brake on landing.

---

### Item 3.2: How the Brushless Motor & Battery Physics Work
- **Electrical-to-mechanical motor model:** Each `Sunnysky X2830-1000KV` motor simulates real voltage, current, winding resistance (`0.085 Ω`), no-load current (`0.60 A`), and back-EMF. When wings hit heavy air on a downstroke, the motor naturally loads down and draws more current.
- **3S LiPo voltage sag:** High current draw causes realistic battery voltage sag (`~12.2 V` nominal), naturally limiting peak burst power.
- **Speed governor & coasting:** An ESC-style governor holds your requested wingbeat frequency (`0.8..5.5 Hz`). Cutting throttle lets the wings coast smoothly to a stop instead of freezing.

---

### Item 3.3: How the Wing & Tail Aerodynamics Work
- **Strip theory (`500 Hz`):** Each wing is sliced into spanwise strips from shoulder to tip. The solver checks the exact local airflow on each strip (forward speed + wind/thermals + local flapping velocity) and applies real 3D Lift, Thrust, and Drag onto the wings, tail, and fuselage.
- **How flapping creates forward thrust:** On the **downstroke**, wings spread wide and twist slightly nose-down to pull forward while lifting; on the **upstroke**, wings **Z-fold** inward to avoid pushing backward or downward.
- **Unsteady & biological effects:** Includes leading-edge suction/wake effects (`DeLaurier` / `Fan & Mulleners`), the stall-preventing **alula** slot at high angles of attack, and true **zero-thrust soaring** (`0.0000 N` thrust when flapping stops).

---

## 4. Subsystems One by One

### Item 4.1: Dual `X2830-1000KV` Motors & `24:1` Compound Spur Gears
- **What is built:** Two independent drivetrains (left & right) on open CNC motor firewalls inside the front torso.
- **How `24:1` reduction works:** Brushless motors spin fast with low torque; wings need slow, high-torque strokes (`0.8..5.5 Hz`). Stage 1 (`12T → 60T`, `5:1`) and Stage 2 (`10T → 48T`, `4.8:1`) combine for `24:1` (24 motor turns per 1 wingbeat).
- **How it is used:** Equal L/R speeds give symmetric flapping; slight L/R speed difference assists roll/banking. Inspectable standalone via `launch_step01_motor.bat` and `launch_m1_drivetrain.bat`.

---

### Item 4.2: The Grashof 4-Bar Linkage (`20.78 mm` Crank + `65 mm` Con-Rod)
- **What it is:** The 4-piece mechanism between the `48T` gear and wing shoulder: fixed torso frame, `20.78 mm` spinning crank, `65 mm` connecting rod, and `45 mm` shoulder rocker.
- **How it works:** As a **Grashof crank-rocker**, the crank spins `360°` continuously without jamming while the shoulder rocker oscillates smoothly through an exact **`55°` stroke (`±27.5°`)** with `< 0.2 mm` pin error.
- **Why:** Motors never have to reverse direction, producing smooth, efficient wingbeats.

---

### Item 4.3: The Sliding `3S 1300 mAh` LiPo Battery & Flexing XT60 Wires
- **What it is:** The `145 g` `3S` LiPo battery pack on a `±14 mm` linear rail in the aft belly bay (with zero gear/con-rod overlap), wired with two flexing XT60 cable tendons.
- **How it works:** Sliding the `145 g` pack (`~15%` of total mass) forward shifts CG forward for nose-down cruise/swoop; sliding it aft shifts CG back for climbs, slow flight, landing flare, and ground balance.

---

### Item 4.4: Z-Folding Feathered Wings, Alula & Slotted Primaries
- **What is built:** 3-segment carbon wing spars (Humerus `195 mm`, Forearm `180 mm`, Hand `115 mm`) driven by shoulder fold servos, brass horns, and titanium pushrods; **30 Z-staggered shingled feathers** (`T1–T4`, `S1–S5`, `P5–P10`) with Dyneema fan tendons and slotted `P6–P10` wingtip fingers; plus a leading-edge **Alula** slot.
- **How it is used:** `1.49 m` open flight → `1.18 m` M-swoop dive (`[D]`) & upstroke/turn tuck → `0.37 m` compact ground fold for walking. Alula prevents tip stall at low speed. Standalone test: `launch_stage1_wing_bench.bat`.

---

### Item 4.5: The *RAVEN* Bipedal Walking, Jumping & Claw Legs
- **What is built:** Two motorized legs with Hip Abduction/Pitch servos, pelvis-mounted Knee actuators + brass horns + thigh pushrods, Ankle servos + golden elastic catapult springs, compliant foot levelers, and splayed 4-toe eagle claws with Dyneema grip tendons.
- **How it is used:** Walks & steers purely off foot-ground contact with capture-point stumble recovery; preloads ankle springs for `[Enter]` catapult jump takeoff; crouch-brakes fast landings to `STAND`; tucks legs in flight to cut drag. Standalone test: `launch_stage2_leg_bench.bat`.

---

### Item 4.6: 4-DOF Active Tail, 2-DOF Head Gimbal & Outer Plumage (`[X]` / `[Y]`)
- **4-DOF Active Tail (`0.22 m` fanned rectrices):** Twin servos + pushrods drive Pitch, Roll, Yaw, and Fan Spread (furls narrow in `[D]` swoop; spreads wide for lift and `[F]` flare braking).
- **2-DOF Head Gimbal:** Pan/tilt neck servos stabilize the eyes, FPV camera, and forward LiDAR to the horizon during banks and dives.
- **Outer Plumage & X-Ray:** Non-colliding sculpted cover preserves `0.950 kg` mass. `[X]` cycles `COVERED → XRAY (22%) → SKELETON (0%)`; `[Y]` toggles `GOLDEN ↔ BALD` livery.

---

### Item 4.7: The 84 Onboard Sensors & Why Each One Is Needed
- **Top-spine Flight Stack (6 channels — Gyro, Accel, Mag, GNSS, Baro):**
  - *What it does:* Estimates 3D roll/pitch/heading, altitude, and GPS position/velocity with a wingbeat filter.
  - *Why others can't replace it:* GNSS only updates at `10 Hz` and cannot measure body tilt; only the fast Gyro + Accel (`500 Hz`) catches sudden rolls or wingbeat vibration.
- **Nose Pitot Airspeed Probe (1 channel):**
  - *What it does:* Measures true **airspeed** hitting the nose.
  - *Why others can't replace it:* GNSS only measures ground speed. In a headwind or tailwind, wings only care about airspeed — GNSS alone cannot tell if the wing is about to stall.
- **Belly AGL LiDAR + Optical Flow (2 channels):**
  - *What it does:* Measures exact height above ground (`AGL`) and ground-skimming speed.
  - *Why others can't replace it:* Barometer and GNSS only know height above sea level (`ASL`), not whether you are `0.3 m` above a `36 m` cliff or `0.3 m` above the valley floor. Only the downward LiDAR times the landing flare and detects cliff drops.
- **Chin `7×5` ToF Depth-Grid LiDAR + FPV Cam (35 channels):**
  - *What it does:* Scans 35 depth points ahead (`20 Hz`) to build a 3D terrain point cloud.
  - *Why others can't replace it:* The single belly LiDAR only sees one dot straight down; it cannot see slopes or obstacles *ahead* before Auto-Land (`[L]`) picks a flat spot.
- **Joint Encoders (28 ch) + Servo Load Cells (6 ch) + Foot Touch Pads (6 ch):**
  - *What they do:* Track crank phase & joint angles (encoders), servo torque/overload (load cells), and heel/front-toe/rear-claw contact (touch pads).
  - *Why others can't replace them:* Encoders know joint angle and load cells know torque, but only the 6 foot touch pads directly confirm ground contact for walking gait, stumble catch, and touchdown braking.
- **Why these exact sensor types were chosen over alternatives (for a `0.950 kg` flapping eagle):**
  - **Chin `7×5` Solid-State ToF LiDAR vs. Spinning 360° LiDAR or Stereo Camera:** Spinning LiDARs weigh `150–300 g`, add huge drag, and vibrate during `5 Hz` flapping; stereo cameras need heavy compute and struggle on plain grass. A solid-state ToF chip (`VL53L5CX`-class) weighs `< 2 g`, has zero moving parts, fits in the chin, and gives 35 depth points directly.
  - **Belly Laser ToF LiDAR vs. Ultrasonic Sonar:** Ultrasonic sonar has a wide messy cone, slow updates, and gets disrupted by wingbeat noise and wind; a laser ToF beam gives a clean `100 Hz` height reading unaffected by sound.
  - **Nose Pitot Tube vs. Mechanical Wind Vane:** A `2–3 mm` Pitot tube weighs `< 3 g`, adds almost zero drag, and won't snap on landing.
  - **Optical Flow vs. GPS-only near ground:** GPS has `±1–2 m` drift; Optical Flow tracks ground motion cleanly in the final meters before touchdown.
  - **Magnetic Joint Encoders + Foot Touch Pads:** Tiny internal encoders (`< 1 g`) fit inside the servos/gears, and simple claw-sole pads detect touchdown without heavy force-torque ankles.

---

### Item 4.8: Worlds, Live Scope, Center-Gimbal Demo & Parts Inspector
- **Two Flight Worlds:**
  - **Alpine Cliff (`launch_stage4_cliff_flight.bat`):** `36 m` cliff overlooking a `450 m` flat plain with thermals for cliff launches, soaring, `[D]` swoop dives, and `[L]` Auto-Land.
  - **Flat Land (`launch_stage4_flat_flight.bat`):** Infinite flat ground for walking, `[K]` stationary flapping, `[Enter]` catapult jump, and `[U]` natural wing-thrust takeoff.
- **8-Card Split-Screen Live Scope (`[B]`):** Real-time telemetry charts (Forces, Altitude, Speeds, Attitude, Wingbeat/Power, GRF/Pin Error), live **3D LiDAR Point Cloud**, and interactive **Click-to-Land Map**.
- **Center-Gimbal Demo (`launch_gimbal_demo.bat`):** Exposed-skeleton eagle mounted on a center ball-joint stand (`Z = 0.85 m`) in `5.5 m/s` lab wind — position locked, **Pitch/Roll/Yaw free** to inspect every mechanism up close.
- **Interactive Parts Inspector (`launch_parts_inspector.bat`):** Separate browser list of every mechanism and all 7 sensor groups (84 channels); clicking any item highlights it in gold, draws a floating 3D label, auto-zooms the camera, and explains its spec, role in the eagle, and controls.
