# Eagle-Inspired Robotic Ornithopter
## Step-by-Step Construction & Build Sequence
### Chronological Manufacturing Roadmap, Phase Milestones & Quality Gates for Student Teams

---

### Table of Contents
1. [Project Build Roadmap & Timeline Overview](#1-project-build-roadmap--timeline-overview)
2. [Phase 0: Raw Stock Preparation, Cutting & Component Fabrication](#2-phase-0-raw-stock-preparation-cutting--component-fabrication)
3. [Phase 1: Fuselage Backbone & Primary Gearbox Installation](#3-phase-1-fuselage-backbone--primary-gearbox-installation)
4. [Phase 2: Flapping Wing Skeleton & Hinge Integration](#4-phase-2-flapping-wing-skeleton--hinge-integration)
5. [Phase 3: Wing Aeroelastic Membrane Skinning & Batten Assembly](#5-phase-3-wing-aeroelastic-membrane-skinning--batten-assembly)
6. [Phase 4: Empennage Assembly & Tail Linkages](#6-phase-4-empennage-assembly--tail-linkages)
7. [Phase 5: Avionics Integration, Wiring & Radio Calibration](#7-phase-5-avionics-integration-wiring--radio-calibration)
8. [Phase 6: Static Mass & Center of Mass (CoM) Verification](#8-phase-6-static-mass--center-of-mass-com-verification)
9. [Phase 7: Bench Testing, Mechanical Break-in & Pre-Flight QA](#9-phase-7-bench-testing-mechanical-break-in--pre-flight-qa)
10. [Maker Troubleshooting & Diagnostic Matrix](#10-maker-troubleshooting--diagnostic-matrix)

---

### 1. Project Build Roadmap & Timeline Overview

The construction of the Eagle-Inspired Robotic Ornithopter is structured across 8 discrete phases spanning an estimated **36 workshop hours**. Each phase concludes with a mandatory **Quality Gate** that must be formally passed before advancing.

```
Manufacturing Workflow & Quality Gate Progression:

 [PHASE 0: Stock Prep] =====> [GATE 0: Dimensional QA]
            |
            v
 [PHASE 1: Fuselage & Drive] => [GATE 1: Gear Mesh & Backlash Check]
            |
            v
 [PHASE 2: Wing Skeleton] ===> [GATE 2: Hinge Alignment & Stroke Check]
            |
            v
 [PHASE 3: Membrane Skin] ===> [GATE 3: Aeroelastic Twist & Camber Check]
            |
            v
 [PHASE 4: Empennage Tail] ==> [GATE 4: Gimbal Travel & Centering Check]
            |
            v
 [PHASE 5: Avionics & Loom] => [GATE 5: Electrical & Pneumatic Isolation]
            |
            v
 [PHASE 6: Weight & CoM] ====> [GATE 6: AUW = 950g ± 10g, X_CoM = 87mm]
            |
            v
 [PHASE 7: Bench Break-In] ==> [GATE 7: 3.2 Hz Thermal & Strobe Validation]
            |
            v
     READY FOR WEEK 2 DYNAMIC FLIGHT TESTING & SIMULATION
```

---

### 2. Phase 0: Raw Stock Preparation, Cutting & Component Fabrication
**Estimated Duration:** 6.0 Hours | **Quality Gate:** Raw Stock Inspection

#### Step 0.1: Carbon Fiber Spar and Spine Cutting
*   **0.1.1:** Mark the $15 \times 15\times 1.0\text{ mm}$ square carbon tube to $620.0\text{ mm}$ length. Wrap painter's tape around the cut zone.
*   **0.1.2:** Using a Dremel with a diamond cutoff wheel under water mist lubrication, cut the spine tube square. Face the cut ends against 320-grit wet sandpaper on a flat granite block.
*   **0.1.3:** Cut two $\varnothing 8.0 \times 6.0\text{ mm}$ roll-wrapped carbon tubes to $450.0\text{ mm}$ (Root Spars WNG-01).
*   **0.1.4:** Cut two $\varnothing 6.0 \times 4.4\text{ mm}$ roll-wrapped carbon tubes to $260.0\text{ mm}$ (Tip Spars WNG-02).
*   **0.1.5:** Turn two $40.0\text{ mm}$ lengths of 6061-T6 aluminum tube to outer diameter $5.95\text{ mm} \pm 0.02\text{ mm}$ (Step Ferrules WNG-03).

#### Step 0.2: CNC Routing & 3D Printing Production Schedule
*   **0.2.1:** CNC waterjet or 2D mill the carbon bulkheads (FUS-02, FUS-03, FUS-04) and gearbox frame plates (DRV-06) from $2.0\text{ mm}$ 3K matte carbon plate. Ream all bearing bores with an H7 hand reamer.
*   **0.2.2:** Queue 3D printing jobs:
    *   Job A: Main Nacelle Lower Shell (FUS-06) in Black PETG ($240^\circ\text{C}$ nozzle, $75^\circ\text{C}$ bed, 3 perimeters, $15\%$ gyroid infill).
    *   Job B: Canopy Access Hatch (FUS-07) in Natural LW-PLA ($230^\circ\text{C}$ nozzle, $55^\circ\text{C}$ bed, $50\%$ flow rate for active foaming, mass $\le 13.0\text{ g}$).
    *   Job C: Batten root anchoring ferrules (MEM-10, 12 pieces) in PETG.

#### Step 0.3: Empennage Core Preparation
*   **0.3.1:** Hot-wire cut the raptor tail fan core from $5.0\text{ mm}$ thick $30\text{ g/L}$ EPP foam sheet using a rigid plywood template (Span $380\text{ mm}$, Root Chord $190\text{ mm}$).
*   **0.3.2:** Laser-cut six radial stiffener ribs from $1.5 \times 6.0\text{ mm}$ contest-grade balsa wood.

> [!IMPORTANT]
> **GATE 0 CRITERIA:** All cut carbon tubes must match length tolerances ($\pm 0.5\text{ mm}$). Bearing bores must measure $9.00^{+0.015}_{-0.000}\text{ mm}$. Printed nacelle shell mass must not exceed $44.0\text{ g}$.

---

### 3. Phase 1: Fuselage Backbone & Primary Gearbox Installation
**Estimated Duration:** 5.5 Hours | **Quality Gate:** Transmission Free-Wheeling & Backlash Check

#### Step 1.1: Bulkhead Installation onto Spine
*   **1.1.1:** Clean the spine bonding zones with 99% isopropyl alcohol (IPA).
*   **1.1.2:** Mix 3M DP420 epoxy. Apply a thin film to the contact shoulders of forward bulkhead FUS-02 ($X = -35.0\text{ mm}$) and primary hinge bulkhead FUS-03 ($X = 0.0\text{ mm}$).
*   **1.1.3:** Slide bulkheads onto the spine. Square them across all three axes using a machinist's 90° square. Clamp lightly for 4 hours.
*   **1.1.4:** Drill cross-pin holes ($\varnothing 2.50\text{ mm}$) through the mounting tabs and carbon boom. Install M2.5x8mm Grade 12.9 socket head cap screws with nyloc nuts torqued to $0.45\text{ N}\cdot\text{m}$.

#### Step 1.2: Dual Gearbox Assembly & Bearing Press-Fit
*   **1.2.1:** Apply a micro-drop of Loctite 680 to the bearing bores of carbon gearbox plates DRV-06. Press the MR684ZZ and MR693ZZ ball bearings into their seats using an arbor press. Wipe away all excess adhesive.
*   **1.2.2:** Degrease motor shafts. Apply Loctite 680 and press the Mod 0.5 12T brass pinions (DRV-02) onto the Sunnysky 2830 motor shafts, leaving $1.0\text{ mm}$ axial clearance from the front bearing cap.
*   **1.2.3:** Assemble intermediate compound gear DRV-03 (Delrin 48T / Brass 12T) on the $3.0\text{ mm}$ axle with $0.10\text{ mm}$ PTFE shims.
*   **1.2.4:** Assemble output crank gear DRV-04 (7075-T6 72T) with hardened steel crank pin DRV-05 pressed at $R = 16.00\text{ mm}$.
*   **1.2.5:** Fasten gearbox sandwich plates with M2.5 aluminum hex standoffs.
*   **1.2.6:** Bolt Sunnysky motors to the forward bulkhead using four M3x6mm cap screws with Loctite 243 threadlocker.
*   **1.2.7:** Verify gear backlash using the printer paper test ($0.05 - 0.08\text{ mm}$ backlash). Both gear trains must spin freely by hand without binding.

> [!IMPORTANT]
> **GATE 1 CRITERIA:** Combined idle current draw of both gearboxes at $11.1\text{ V}$ must measure $< 1.10\text{ A}$. Axial gear end-play must remain within $0.05 - 0.10\text{ mm}$.

---

### 4. Phase 2: Flapping Wing Skeleton & Hinge Integration
**Estimated Duration:** 4.5 Hours | **Quality Gate:** Hinge Alignment & Stroke Symmetry

#### Step 2.1: Stepped Spar Joinery
*   **2.1.1:** Abrade the outer surface of the 6061-T6 aluminum step ferrules (WNG-03) with 120-grit emery paper. Clean with acetone.
*   **2.1.2:** Coat the inside of the 8mm root spar and 6mm tip spar with 3M DP420 epoxy. Insert the ferrule $20\text{ mm}$ into each tube until flush.
*   **2.1.3:** Clamp the assembled spars horizontally in a straight V-channel alignment jig. Allow 24 hours to cure. Verify total length equals $700.0\text{ mm} \pm 0.5\text{ mm}$ with $< 0.5\text{ mm}$ spanwise runout.

#### Step 2.2: Cleat Bonding and Pivot Assembly
*   **2.2.1:** Degrease the internal sockets of the CNC 7075-T6 aluminum hinge cleats (WNG-04). Apply 3M DP420 epoxy and seat the 8mm carbon spar $32.0\text{ mm}$ into the cleat socket. Rotate 90° during insertion.
*   **2.2.2:** Press two MR684ZZ ball bearings into the pivot sockets of each cleat.
*   **2.2.3:** Mount the cleats onto the primary fuselage bulkhead (FUS-03) using Titanium Grade 5 M3 shoulder pins (WNG-05). Torque M3 retaining nuts to $0.60\text{ N}\cdot\text{m}$.
*   **2.2.4:** Connect the 7075-T6 aluminum connecting rods (WNG-07, C-C $48.0\text{ mm}$) between the crank pins and cleat drive ball joints. Secure with M2 E-clips.
*   **2.2.5:** Rotate the gearboxes manually through 360°. Verify full flapping stroke:
    *   Semi-amplitude: $\Phi_0 = \pm 27.5^\circ$
    *   Total peak-to-peak stroke: $\Phi = 55.0^\circ$
    *   Confirm connecting rod clears gearbox plates by at least $2.5\text{ mm}$ at bottom dead center (BDC).

> [!IMPORTANT]
> **GATE 2 CRITERIA:** Zero mechanical bind or kinematic singularity at Top Dead Center (TDC) or Bottom Dead Center (BDC). Left and right stroke angles must be symmetric to within $\pm 0.5^\circ$.

---

### 5. Phase 3: Wing Aeroelastic Membrane Skinning & Batten Assembly
**Estimated Duration:** 6.0 Hours | **Quality Gate:** Aeroelastic Camber & Twist Washout Verification

#### Step 3.1: Membrane Cutting and Dacron Sleeve Assembly
*   **3.1.1:** Pin Icarex 31 ripstop polyester fabric flat over the full-scale planform template (Root Chord $300\text{ mm}$, Tip Chord $160\text{ mm}$, Span $700\text{ mm}$). Align fabric warp grain parallel to the 38° diagonal batten angle.
*   **3.1.2:** Cut the outline using a 25W temperature-controlled hot knife with a fine needle tip to seal the cut edge.
*   **3.1.3:** Apply 3M 467MP adhesive transfer tape to a $45.0 \times 705.0\text{ mm}$ Dacron reinforcement strip. Fold over the leading edge of the Icarex membrane to create the spar sleeve pocket.

#### Step 3.2: Diagonal Batten Installation
*   **3.2.1:** Cut 12 pieces of $\varnothing 1.5\text{ mm}$ solid pultruded carbon rod to itemized lengths ($285, 260, 235, 210, 185, 155\text{ mm}$). Round all rod tips with 400-grit sandpaper.
*   **3.2.2:** Bond Dacron batten pocket strips along the underside of the Icarex membrane oriented at $38.0^\circ$ sweep relative to the leading edge.
*   **3.2.3:** Slide the 6 battens into their membrane pockets.
*   **3.2.4:** Slide the membrane Dacron sleeve over the stepped carbon spar. Insert the forward root of each batten into the 3D-printed PETG ferrules (MEM-10) bonded along the carbon spar.
*   **3.2.5:** Secure the inboard and outboard sleeve ends with wrap-around Velcro anchor collars.
*   **3.2.6:** Verify trailing edge scallops ($12\text{ mm}$ concave radius between battens).

> [!IMPORTANT]
> **GATE 3 CRITERIA:** Under a $2.0\text{ N}$ distributed vertical air pressure load, the membrane must camber smoothly to $3\% - 5\%$ chord height without sharp creases or batten pocket detachment.

---

### 6. Phase 4: Empennage Assembly & Tail Linkages
**Estimated Duration:** 4.0 Hours | **Quality Gate:** 2-DOF Gimbal Travel & Servo Centering

#### Step 4.1: Raptor Fan Tail Construction
*   **4.1.1:** Bend the $\varnothing 2.0\text{ mm}$ pultruded carbon rod (EMP-01, length $820\text{ mm}$) around a contour jig to form the outer perimeter hoop.
*   **4.1.2:** Bond the bent carbon hoop around the profiled $5\text{ mm}$ EPP foam fan core using 3M DP420 epoxy.
*   **4.1.3:** Bond the six tapered balsa radial stiffener ribs onto the top surface of the EPP core radiating from the root block to the outer hoop.

#### Step 4.2: Gimbal and Linkage Installation
*   **4.2.1:** Bolt the 2-DOF aluminum universal joint gimbal (EMP-04) to rear bulkhead FUS-04 ($X = +445.0\text{ mm}$) using four M2x8mm cap screws.
*   **4.2.2:** Mount the two Emax ES08MDII digital servos (EMP-02) on the rear spine deck.
*   **4.2.3:** Thread M2 titanium turnbuckles into nylon ball links. Connect the servo arms to the tail gimbal control horns.
*   **4.2.4:** Power servos with a 5V tester ($1500\text{ }\mu\text{s}$ center). Adjust turnbuckle lengths until the tail rests at $0.0^\circ$ pitch and $0.0^\circ$ yaw.
*   **4.2.5:** Verify command travel: Pitch $\pm 25.0^\circ$; Yaw $\pm 20.0^\circ$. Ensure no servo binding or rod flexing occurs.

> [!IMPORTANT]
> **GATE 4 CRITERIA:** Zero deadband or mechanical slop in the tail gimbal. Full travel must be achieved with $< 0.15\text{ A}$ servo current draw.

---

### 7. Phase 5: Avionics Integration, Wiring & Radio Calibration
**Estimated Duration:** 4.5 Hours | **Quality Gate:** Electrical Isolation & Pneumatic Seal Check

#### Step 7.1: Autopilot and Pitot Installation
*   **7.1.1:** Mount the STM32H7 / Pixhawk Mini autopilot on tray FUS-05 using four silicone vibration bobbins at station $X = +75.0\text{ mm}$.
*   **7.1.2:** Install the aluminum micro Pitot tube through nose cone FUS-08. Route silicone tubing to the MS4525DO sensor board. Test for pneumatic leaks with a syringe pressure hold.
*   **7.1.3:** Mount the dual BLHeli_32 30A ESC on the lower airflow cooling deck. Solder motor phase leads and the primary XT60 battery pigtail.
*   **7.1.4:** Install the RadioMaster ELRS 2.4GHz receiver inside the top canopy. Route the dual dipole antennas externally at 90° relative orientation.

#### Step 7.2: Flight Firmware & Mixer Configuration
*   **7.2.1:** Flash the flight controller with custom ornithopter firmware (ArduPilot / PX4 flapping branch).
*   **7.2.2:** Configure mixer outputs:
    *   Channel 1: Left Flapping Motor (DShot600, bidirectional RPM enabled)
    *   Channel 2: Right Flapping Motor (DShot600, bidirectional RPM enabled)
    *   Channel 3: Tail Elevator Servo (PWM $333\text{ Hz}$, reversed as needed)
    *   Channel 4: Tail Rudder Servo (PWM $333\text{ Hz}$)
*   **7.2.3:** Calibrate 6-DOF IMU accelerometer, gyroscope, and magnetometer in the software GUI.

> [!IMPORTANT]
> **GATE 5 CRITERIA:** Zero electrical continuity between DC ground and the carbon fiber chassis ($R > 10\text{ M}\Omega$). Dynamic pressure on the Pitot tube must register accurate airspeed readings in the ground control station (GCS).

---

### 8. Phase 6: Static Mass & Center of Mass (CoM) Verification
**Estimated Duration:** 2.0 Hours | **Quality Gate:** Mass Budget & CoM Balance Sign-off

#### Step 8.1: All-Up Weight (AUW) Measurement
*   **8.1.1:** Place the completely assembled, flight-ready aircraft (including 3S 1300mAh battery and canopy hatch) on a calibrated digital scale ($0.1\text{ g}$ precision).
*   **8.1.2:** Record total mass: **Target AUW = $950.0\text{ g}$** (Acceptable range: $940.0 - 960.0\text{ g}$).

#### Step 8.2: 3D Center of Mass Balancing
*   **8.2.1:** Place the fuselage spine onto a dual knife-edge balancing stand located exactly $87.0\text{ mm}$ aft of the wing root leading edge ($X = +87.0\text{ mm}$).
*   **8.2.2:** Adjust the longitudinal position of the LiPo flight battery pack on tray FUS-05 until the spine rests perfectly level horizontally ($\pm 0.5^\circ$).
*   **8.2.3:** Suspend the aircraft by a plumb-line looped along the spine centerline to verify lateral symmetry ($Y_{CoM} = 0.0\text{ mm} \pm 1.0\text{ mm}$).
*   **8.2.4:** Confirm vertical center of mass rests below the hinge line ($Z_{CoM} = +11.5\text{ mm} \pm 1.5\text{ mm}$) to ensure pendulum roll restoring stability.

> [!IMPORTANT]
> **GATE 6 CRITERIA:** $X_{CoM}$ must be strictly locked within $[+85.0\text{ mm}, +89.0\text{ mm}]$ ($29.2\% - 30.8\%$ MAC). Total AUW must not exceed $960.0\text{ g}$.

---

### 9. Phase 7: Bench Testing, Mechanical Break-in & Pre-Flight QA
**Estimated Duration:** 3.5 Hours | **Quality Gate:** Cruise Flapping Clearance

#### Step 9.1: Progressive Bench Flapping Test
*   **9.1.1:** Clamp the fuselage securely into a padded test stand. Clear all personnel $2\text{ meters}$ away from the flapping plane.
*   **9.1.2:** Connect a regulated $11.1\text{ V}$ bench power supply.
*   **9.1.3:** Run Phase 1 ($1.0\text{ Hz}$, 3 minutes). Check connecting rod tracking and bearing retention.
*   **9.1.4:** Run Phase 2 ($2.0\text{ Hz}$, 3 minutes). Inspect gear mesh and batten pocket tension.
*   **9.1.5:** Run Phase 3 (**$3.20\text{ Hz}$ Cruise Frequency**, 2 minutes). Verify flapping frequency using an optical strobe tachometer. Measure electrical power draw (must not exceed $24\text{ W}$ / $2.2\text{ A}$ at $11.1\text{ V}$).
*   **9.1.6:** Run Phase 4 ($4.00\text{ Hz}$ Sprint, 30 seconds). Inspect spar tips for aerodynamic flutter.

#### Step 9.2: Thermal & Structural Sign-Off
*   **9.2.1:** Check component temperatures with an infrared thermometer:
    *   Motor Stator: $< 55^\circ\text{C}$
    *   Gearbox Gears: $< 45^\circ\text{C}$
    *   ESC MOSFETs: $< 50^\circ\text{C}$
*   **9.2.2:** Inspect all fasteners for loosening. Apply torque stripe paint to critical bolts.

> [!IMPORTANT]
> **GATE 7 CRITERIA:** Steady flapping at $3.2\text{ Hz}$ for 2 minutes with no mechanical binding, thermal runaway, or structural fatigue. Aircraft is certified for flight testing.

---

### 10. Maker Troubleshooting & Diagnostic Matrix

```
+------------------------------------------------------------------------------------------------------+
| SYMPTOM OBSERVED               | PROBABLE ROOT CAUSE               | REMEDIAL ACTION / FIX           |
|--------------------------------+-----------------------------------+---------------------------------|
| High idle current draw (>1.5A) | Gear mesh too tight / zero lash   | Re-shim gear axles; loosen      |
| during motor dry run           | Bearing outer race pinched        | standoffs and re-torque evenly  |
|--------------------------------+-----------------------------------+---------------------------------|
| Asymmetric wing stroke         | Connecting rod center distance    | Re-machine connecting rod to    |
| (Left/Right stroke angle diff) | mismatch between left and right   | exactly 48.00 ± 0.02 mm C-C     |
|--------------------------------+-----------------------------------+---------------------------------|
| Membrane fluttering or violent | Batten sweep angle < 35°          | Re-align battens to strict 38°; |
| snapping sound at wingtip      | Trailing edge scalloping missing  | cut 12mm concave scallops       |
|--------------------------------+-----------------------------------+---------------------------------|
| Aircraft pitches up uncontroll-| Center of Mass located too far    | Slide LiPo battery forward on   |
| ably upon launch (Pitch-up)    | aft (X_CoM > 92 mm, behind AC)    | tray until X_CoM = 87.0 mm      |
|--------------------------------+-----------------------------------+---------------------------------|
| Uncommanded roll oscillation   | Center of Mass too high (Z < 5mm) | Relocate battery to lower tray; |
| or pendulum rocking            | Asymmetric wing membrane stretch  | verify Z_CoM = +11.5 mm nadir   |
|--------------------------------+-----------------------------------+---------------------------------|
| Autopilot attitude EKF divergence| Severe high-frequency flapping  | Replace rigid standoffs with    |
| during active motor flapping   | vibration reaching IMU chip       | 30A silicone vibration bobbins  |
|--------------------------------+-----------------------------------+---------------------------------|
| Airspeed reading zero or noisy | Pitot tubing swapped or kinked    | Ensure Tip tube -> Port P1;     |
| in Ground Control Station      | Pressure transducer address fault | check I2C pullup resistors      |
+------------------------------------------------------------------------------------------------------+
```

---
*End of Construction Sequence Guide — Deliverable for Week 1 Complete.*
