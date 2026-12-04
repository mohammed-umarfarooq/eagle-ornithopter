# Eagle-Inspired Robotic Ornithopter
## Physical Model Construction & Assembly Guide
### Comprehensive Workshop Manual for Student Model-Makers and Academic Laboratories

---

### Table of Contents
1. [Workshop Safety, Chemical Handling & PPE](#1-workshop-safety-chemical-handling--ppe)
2. [Required Tools, Jigs & Equipment](#2-required-tools-jigs--equipment)
3. [Aircraft Architecture & Subsystem Overview](#3-aircraft-architecture--subsystem-overview)
4. [Subsystem 1: Central Fuselage Chassis & Structural Backbone](#4-subsystem-1-central-fuselage-chassis--structural-backbone)
5. [Subsystem 2: Dual Independent Gearbox & Crank Transmission](#5-subsystem-2-dual-independent-gearbox--crank-transmission)
6. [Subsystem 3: Flapping Wing Skeletal Structure & Joinery](#6-subsystem-3-flapping-wing-skeletal-structure--joinery)
7. [Subsystem 4: Aeroelastic Wing Membrane Skinning & Batten Integration](#7-subsystem-4-aeroelastic-wing-membrane-skinning--batten-integration)
8. [Subsystem 5: Articulated 2-DOF Raptor Fan Tail](#8-subsystem-5-articulated-2-dof-raptor-fan-tail)
9. [Subsystem 6: Avionics, Electrical Harness & Pneumatic Plumbing](#9-subsystem-6-avionics-electrical-harness--pneumatic-plumbing)
10. [Pre-Flight Balancing, Center of Gravity & Range Verification](#10-pre-flight-balancing-center-of-gravity--range-verification)
11. [Bench Testing & Initial Flapping Break-In Protocol](#11-bench-testing--initial-flapping-break-in-protocol)

---

### 1. Workshop Safety, Chemical Handling & PPE

Fabricating a high-performance bio-inspired robotic aircraft involves composite machining, high-strength chemical bonding, precision mechanical assemblies, and high-discharge energy storage. Adhere strictly to the safety standards below.

#### 1.1 Carbon Fiber Machining Safety
*   **Respiratory Hazard:** Cutting, sanding, or dremeling carbon fiber generates micro-particulate respirable composite dust. These fibers can cause chronic pulmonary irritation. **Always wear a fitted N95 or P100 particulate respirator mask.**
*   **Wet Sanding Protocol:** Never dry-sand carbon composite tubes or sheets. Use water with a drop of liquid dish soap as a cutting lubricant to capture airborne dust.
*   **Eye & Skin Protection:** Carbon splinters are brittle, conduct electricity, and easily penetrate the epidermis. Wear nitrile gloves and ANSI Z87.1 approved safety goggles whenever cutting or handling raw carbon edges.
*   **Cutting Tools:** Cut carbon tubing exclusively with a fine-grit diamond cutoff wheel mounted on a rotary tool (Dremel) running at medium RPM (10,000–12,000 RPM) or a 32-TPI high-speed steel jeweler's saw. Never use toothed wood blades, which shred composite fibers.

#### 1.2 Adhesives and Chemical Retaining Compounds
*   **3M Scotch-Weld DP420 Epoxy:** Two-part structural epoxy utilized for primary spar-to-cleat bonding. Work in a well-ventilated fume booth. Fully cures in 24 hours at 23°C (or 2 hours at 65°C post-cure).
*   **Loctite 680 Cylindrical Retaining Compound:** Anaerobic adhesive utilized for locking pinion gears, crank pins, and ball bearing outer races into aluminum and carbon housings. Shear strength exceeds 27 MPa. Clean all metal mating surfaces with 99% isopropyl alcohol (IPA) or acetone prior to application.
*   **Cyanoacrylate (CA) & Activator:** Use medium-viscosity ethyl CA for tack-gluing balsa and alignment tabs. The exothermic reaction when using aerosol spray accelerator can melt thin polymers and cause skin burns. Maintain adequate eye clearance.

#### 1.3 Lithium-Polymer (LiPo) Battery Handling
*   **Energy Density Hazard:** The specified 3S 11.1V 1300mAh 75C LiPo battery delivers continuous current exceeding 95 Amps and short-circuit bursts >150A.
*   **Charging Discipline:** Always charge inside a certified fireproof LiPo charging bag on a non-flammable surface (concrete or ceramic tile). Never charge unattended. Charge at maximum 1C rate (1.30 A).
*   **Low Voltage Cutoff:** Never discharge cells below 3.30V under load (10.0V pack voltage). Set telemetry alarms on the transmitter for 3.60V/cell (10.8V total).

---

### 2. Required Tools, Jigs & Equipment

Before commencing physical assembly, ensure the following workshop equipment is available and calibrated:

```
+---------------------------------------------------------------------------------------+
|                                RECOMMENDED TOOL SUITE                                 |
+---------------------------------------------------------------------------------------+
|  PRECISION MEASUREMENT           |  FABRICATION & MACHINING    |  ELECTRICAL & BENCH  |
|----------------------------------+-----------------------------+----------------------|
|  * 150mm Digital Calipers (0.01) |  * Dremel Rotary Tool       |  * Soldering Iron    |
|  * 0.1g Precision Balance Scale  |  * Diamond Cut-Off Wheels   |  * 60/40 Rosin Core  |
|  * Metric Dial Test Indicator    |  * Carbide Micro Drill Bits |  * Heat Shrink Gun   |
|  * Steel Machinists Square 100mm |  * Miniature Hand Reamers   |  * Digital Multimeter|
|  * Digital Inclinometer / Gauge  |  * Metric Hex Driver Set    |  * Optical Strobe    |
|  * 1000mm Steel Straightedge     |  * Needle-Nose Pliers       |  * Regulated PSU     |
+---------------------------------------------------------------------------------------+
```

---

### 3. Aircraft Architecture & Subsystem Overview

The eagle-inspired ornithopter is engineered around a modular, vibration-damped 6-subsystem architecture:

```
                                  +=============================+
                                  |    CENTRAL FUSELAGE SPINE   |
                                  |   15x15mm 3K Carbon Boom    |
                                  +==============+==============+
                                                 |
         +---------------------------------------+---------------------------------------+
         |                                       |                                       |
         v                                       v                                       v
+=================+                     +=================+                     +=================+
|  PROPULSION &   |                     |  AEROELASTIC    |                     |  ARTICULATED    |
|  TRANSMISSION   |                     |  FLAPPING WINGS |                     |  2-DOF TAIL     |
| Dual 2830 1000KV|                     | Stepped 8mm/6mm |                     | EPP / Balsa Fan |
| 24:1 Gearboxes  |                     | Icarex 31g Skin |                     | Dual ES08MDII   |
+=================+                     +=================+                     +=================+
         |                                       |                                       |
         +---------------------------------------+---------------------------------------+
                                                 |
                                  +==============v==============+
                                  |    AVIONICS & POWER SUITE   |
                                  | STM32H7 Autopilot + MS4525DO|
                                  | 3S 1300mAh LiPo (AUW: 950g) |
                                  +=============================+
```

---

### 4. Subsystem 1: Central Fuselage Chassis & Structural Backbone

#### 4.1 Carbon Spine Preparation
1.  **Cut the Spine Boom:** Measure exactly $620.0\text{ mm}$ on the $15.0 \times 15.0 \times 1.0\text{ mm}$ roll-wrapped square 3K carbon tube. Wrap masking tape around the cut line to prevent outer ply delamination.
2.  **Cut and Face:** Cut using a diamond cutoff wheel. Face both square ends using 320-grit wet sandpaper on a flat granite reference block until perpendicular to within $\pm 0.1^\circ$.
3.  **Coordinate Reference Datum Marking:** Using a silver metallic marker and a machinist's square, scribe the longitudinal datum ($X = 0.0\text{ mm}$) at the exact center of the wing root leading edge hinge axis ($75.0\text{ mm}$ aft of the physical front of the carbon boom). Scribe the bulkhead mounting stations:
    *   $X = -35.0\text{ mm}$: Forward Motor Mount Bulkhead (FUS-02)
    *   $X = 0.0\text{ mm}$: Primary Flapping Hinge Bulkhead (FUS-03)
    *   $X = +445.0\text{ mm}$: Aft Empennage Mount Bulkhead (FUS-04)

```
Fuselage Spine Boom Layout (Top View):
       X = -75 mm (Nose Boom End)
       |        X = -35 mm (Motor Bulkhead FUS-02)
       |        |        X = 0 mm (Flapping Hinge Datum / FUS-03)
       |        |        |                                          X = +445 mm (Tail Mount FUS-04)
       |        |        |                                          |           X = +545 mm (Aft End)
       v        v        v                                          v           v
       +--------+--------+------------------------------------------+-----------+
       | [NOSE] | [MTR]  | [HINGE BULKHEAD]                         | [TAIL]    |
       +--------+--------+------------------------------------------+-----------+
```

#### 4.2 Bulkhead Bonding and Fastening
1.  **De-glaze Bonding Footprints:** Lightly abrade the bonding contact regions on the carbon tube with 240-grit wet sandpaper to remove the glossy release resin. Wipe clean with 99% IPA.
2.  **Epoxy Application:** Mix 3M DP420 epoxy thoroughly (1:1 mix ratio). Apply a thin, uniform $0.15\text{ mm}$ film to the contact shoulders of the CNC carbon bulkheads.
3.  **Squaring and Clamping:** Slide bulkheads FUS-02 and FUS-03 onto their scribed stations. Verify right-angle squareness across all three axes using a machinist's 90° square. Clamp lightly with miniature parallel bar clamps.
4.  **Mechanical Pinning:** Drill cross-pin holes ($\varnothing 2.50\text{ mm}$) through the mounting tabs and carbon boom. Install Grade 12.9 M2.5 socket head cap screws with nyloc nuts torqued to $0.45\text{ N}\cdot\text{m}$.

#### 4.3 3D Printed Nacelle Installation
1.  **Print Settings:** Print the main nacelle shell (FUS-06) in black PETG using $0.20\text{ mm}$ layer height, 3 perimeter walls, and $15\%$ gyroid infill. Print the canopy access hatch (FUS-07) in active-foaming LW-PLA at 230°C to achieve a density of $0.55\text{ g/cm}^3$.
2.  **Nacelle Fitment:** Slide the nacelle over the forward spine. Ensure the side cutouts provide at least $4.0\text{ mm}$ radial clearance around the moving flapping crank arms.
3.  **Fastening:** Secure the lower nacelle shell to the bottom carbon bulkheads using four M2x6mm countersunk screws into brass heat-set inserts melted into the 3D printed lugs.

---

### 5. Subsystem 2: Dual Independent Gearbox & Crank Transmission

The ornithopter utilizes two mechanically independent 24:1 dual-stage gearboxes. Each gearbox is driven by a Sunnysky 2830 1000KV brushless motor to permit differential flapping speed control for roll and yaw maneuvering.

```
Gearbox Kinematic Schematic (24:1 Overall Reduction):
                                                  
 [Sunnysky 2830 Motor] 
      Shaft: 3.175mm 
           |
           v
 [Pinion 12T (Brass)] 
      Mod 0.5, PCD 6.0mm
           |
           +------------------+ (4:1 Reduction, Stage 1)
                              v
                   [Compound Gear 48T (Delrin POM)] 
                        PCD 24.0mm
                              |
                   [Integral Pinion 12T (Brass)]
                        PCD 6.0mm
                              |
                              +---------------+ (6:1 Reduction, Stage 2)
                                              v
                                  [Output Crank Gear 72T (7075 Al)]
                                       PCD 36.0mm
                                              |
                                     [Hardened Steel Pin]
                                       Offset R = 16.0mm
                                              |
                                  [Connecting Rod C-C 48mm] ===> [Wing Cleat 55° Flap]
```

#### 5.1 Ball Bearing Installation
1.  **Inspect Bores:** Clean the $\varnothing 9.0\text{ mm}$ and $\varnothing 8.0\text{ mm}$ bearing pockets in the carbon gearbox frame plates (DRV-06). Ensure bores are free of burrs.
2.  **Bearing Press-Fit:** Using a bench arbor press or parallel-jaw vise with nylon soft-jaws, press the MR684ZZ ($4 \times 9 \times 4\text{ mm}$) and MR693ZZ ($3 \times 8 \times 4\text{ mm}$) bearings into their seats. Apply pressure strictly to the bearing **outer race**. Never apply force to the inner ring or dust shields.
3.  **Retaining Film:** Apply a micro-drop of Loctite 680 around the bearing outer diameter immediately prior to press-fit. Wipe away excess adhesive with an IPA-soaked lint-free swab.

#### 5.2 Gear Train Mesh and Backlash Tuning
1.  **Pinion Installation:** Degrease the motor shaft ($\varnothing 3.175\text{ mm}$). Apply Loctite 680 to the shaft tip. Press the Mod 0.5 12-tooth brass pinion (DRV-02) onto the shaft, leaving a $1.0\text{ mm}$ axial clearance between the pinion back and the motor front bearing cap. Allow 4 hours for full anaerobic cure.
2.  **Intermediate Compound Gear:** Assemble the Delrin 48T / Brass 12T compound gear (DRV-03) on the ground $\varnothing 3.00\text{ mm}$ stainless steel axle. Insert $0.10\text{ mm}$ PTFE shim washers on either side to control axial end-play to within $0.05 - 0.10\text{ mm}$.
3.  **Output Crank Gear:** Assemble the Mod 0.5 72-tooth 7075-T6 aluminum gear (DRV-04) onto the main flapping axle ($\varnothing 4.00\text{ mm}$). Verify that the eccentric steel crank pin (DRV-05) is pressed firmly at a radius of $R = 16.00\text{ mm} \pm 0.02\text{ mm}$ from the axle center.
4.  **Gear Backlash Calibration:** With both carbon side plates clamped by M2.5 standoffs, check gear backlash between each meshing pair:
    *   Target Stage 1 backlash: $0.04 - 0.06\text{ mm}$
    *   Target Stage 2 backlash: $0.05 - 0.08\text{ mm}$
    *   *Verification Test:* Feed a single strip of $80\text{ g/m}^2$ standard printer paper ($0.09\text{ mm}$ thick) through the gear mesh. The gears should crimp the paper into accordion pleats without tearing the paper or binding the rotation.
5.  **Connecting Rod Assembly:** Press two MR52ZZ miniature bearings into the eyelets of the CNC 7075-T6 aluminum connecting rod (WNG-07, center-to-center distance $48.0\text{ mm}$). Install one end onto the crank pin and secure with an M2 stainless E-clip.

---

### 6. Subsystem 3: Flapping Wing Skeletal Structure & Joinery

The structural wing skeleton must withstand peak dynamic vertical bending loads ($F_{lift, max} \approx 25\text{ N}$) and reciprocating inertial forces ($8.15\text{ N}$) at $3.2\text{ Hz}$ while remaining exceptionally lightweight ($75.0\text{ g}$ per complete wing).

```
Flapping Wing Spar Assembly & Step Joinery:
 
  X_root = 0 mm                                      X_step = 450 mm                        X_tip = 700 mm
    +=======================================================+======================================>
    |  ROOT SPAR: 8mm OD x 6mm ID Roll-Wrapped Carbon Tube  | TIP SPAR: 6mm OD x 4.4mm ID CFRP     |
    +=======================================================+======================================>
    |                                                       |                                      |
 [7075-T6 Cleat]                                  [6061-T6 Ferrule]                            [Carbon Tip]
   Dual MR684ZZ                                   OD 5.95 x ID 4.5 x 40mm
```

#### 6.1 Stepped Spar Construction
1.  **Root Spar Cutting:** Cut two $450.0\text{ mm}$ lengths of $\varnothing 8.0\text{ mm OD} \times 6.0\text{ mm ID}$ high-modulus roll-wrapped carbon tubing (WNG-01). Wet-sand both ends square.
2.  **Tip Spar Cutting:** Cut two $260.0\text{ mm}$ lengths of $\varnothing 6.0\text{ mm OD} \times 4.4\text{ mm ID}$ roll-wrapped carbon tubing (WNG-02).
3.  **Internal Step Ferrule Preparation:** Turn two $40.0\text{ mm}$ lengths of 6061-T6 aluminum tube (WNG-03) on a lathe to an outer diameter of $5.95\text{ mm} \pm 0.02\text{ mm}$. Knurl or lightly score the outer surface with 120-grit emery cloth to maximize epoxy mechanical interlock.
4.  **Adhesive Joinery:** 
    *   Clean inside bores of both spars with acetone.
    *   Apply 3M DP420 epoxy inside the distal end of the 8mm root spar and over the first $20.0\text{ mm}$ of the aluminum ferrule. Insert the ferrule until halfway seated ($20\text{ mm}$ engagement).
    *   Apply DP420 to the remaining $20.0\text{ mm}$ of the ferrule and slide the 6mm tip spar over it until flush against the 8mm spar shoulder.
    *   Wipe away extruded epoxy fillet. Clamp horizontally in a V-channel alignment jig for 24 hours to ensure zero spanwise runout or angular deviation. Total assembled spar length must measure exactly $700.0\text{ mm} \pm 0.5\text{ mm}$.

#### 6.2 7075-T6 Wing Root Hinge Cleat Bonding
1.  **Cleat Preparation:** Inspect the CNC milled 7075-T6 aluminum hinge cleats (WNG-04). Degrease the internal $\varnothing 8.00\text{ mm}$ socket with acetone.
2.  **Surface Treatment:** Apply a thin film of Loctite 770 primer to the aluminum socket, followed by 3M DP420 structural epoxy.
3.  **Spar Insertion:** Insert the inboard end of the 8mm carbon spar $32.0\text{ mm}$ into the cleat socket. Rotate 90° during insertion to eliminate air pockets and guarantee 100% adhesive coverage.
4.  **Hinge Alignment Verification:** Place the left and right spar assemblies on the fuselage alignment jig. Insert the Titanium M3 shoulder pivot pins (WNG-05) through the cleat bearings into the central bulkhead (FUS-03). Verify that both spars sweep horizontally perpendicular to the spine boom ($90.0^\circ \pm 0.2^\circ$) and have zero dihedral bias at neutral stroke.

---

### 7. Subsystem 4: Aeroelastic Wing Membrane Skinning & Batten Integration

The lifting membrane uses high-tenacity Icarex 31 ripstop polyester ($31\text{ g/m}^2$) supported by 6 diagonal carbon battens ($\varnothing 1.5\text{ mm}$) per wing. The membrane billows passively during flapping, creating an effective camber of $3\% - 5\%$ on the downstroke and washing out twist toward the tip.

```
Wing Planform, Batten Angles and Membrane Pattern:

 Leading Edge Spar (OD 8mm -> 6mm, Length 700mm)
 =========================================================================\
 ||  \ 38°      \ 38°      \ 38°      \ 38°      \ 38°      \ 38°          \
 ||   \ B1       \ B2       \ B3       \ B4       \ B5       \ B6           \
 ||    \ 285mm    \ 260mm    \ 235mm    \ 210mm    \ 185mm    \ 155mm        \
 ||     \          \          \          \          \          \            |
 ||      \          \          \          \          \          \           | Tip Chord
 ||       \          \          \          \          \          \          | 160 mm
 ||        \          \          \          \          \          \         /
 ||         \          \          \          \          \          \       /
 ||Root      \          \          \          \          \          \     /
 ||Chord      \          \          \          \          \          \   /
 ||300mm       \          \          \          \          \          \ /
 +--------------+----------+----------+----------+----------+----------+ Trailing Edge
 Y=0 (Root)                                                            Y=700mm (Tip)
```

#### 7.1 Membrane Pattern Cutting
1.  **Prepare Work Surface:** Tape a flat sheet of heavy kraft paper to a smooth workbench. Lay out the full-scale cutting template: Root Chord $c_{root} = 300\text{ mm}$, Tip Chord $c_{tip} = 160\text{ mm}$, Span $R = 700\text{ mm}$.
2.  **Fabric Grain Orientation:** Lay the Icarex 31 fabric completely flat. Align the primary warp thread grain **parallel to the 38° diagonal battens**. This orientation provides structural stiffness along the batten lines while permitting compliance along the trailing edge.
3.  **Cutting:** Using a glass cutting mat and a sharp rotary fabric cutter (or a temperature-controlled 25W hot knife with a fine tip), cut the membrane along the pattern line. The hot knife seals the polyester edge fibers, permanently preventing fraying.

#### 7.2 Leading-Edge Dacron Sleeve Fabrication
1.  **Dacron Reinforcement:** Cut a $45.0 \times 705.0\text{ mm}$ strip of $150\text{ g/m}^2$ woven Dacron tape (MEM-03).
2.  **Sleeve Folding:** Fold the Dacron tape lengthwise over the leading edge of the Icarex membrane with a $15.0\text{ mm}$ overlap. 
3.  **Bonding:** Apply 3M 467MP high-performance transfer adhesive tape along the overlap seam. Burnish down with a hard silicone seam roller. For ultimate fatigue resilience, stitch the seam using heavy polyester thread with a triple-step zig-zag stitch at $3.0\text{ mm}$ pitch.

#### 7.3 Diagonal Batten Fabrication & Insertion
1.  **Batten Rod Cutting:** Cut 12 lengths of solid pultruded $\varnothing 1.5\text{ mm}$ carbon fiber rod (MEM-04 to MEM-09) to their itemized lengths:
    *   Batten 1: $285.0\text{ mm}$ ($y = 80\text{ mm}$)
    *   Batten 2: $260.0\text{ mm}$ ($y = 190\text{ mm}$)
    *   Batten 3: $235.0\text{ mm}$ ($y = 300\text{ mm}$)
    *   Batten 4: $210.0\text{ mm}$ ($y = 410\text{ mm}$)
    *   Batten 5: $185.0\text{ mm}$ ($y = 520\text{ mm}$)
    *   Batten 6: $155.0\text{ mm}$ ($y = 630\text{ mm}$)
2.  **Batten Tip Rounding:** Round both tips of each carbon rod using 400-grit wet sandpaper to prevent puncture through the membrane fabric pockets.
3.  **Pocket Assembly:** Bond batten pocket strips ($10.0\text{ mm}$ wide Dacron tape) along the underside of the Icarex membrane oriented at $38.0^\circ \pm 0.5^\circ$ sweep relative to the leading edge.
4.  **Spar Anchoring:** Slide the leading edge of each batten into a 3D-printed PETG ferrule (MEM-10) bonded to the main carbon spar with Loctite 480 flexible CA.
5.  **Trailing Edge Scalloping:** Cut smooth $12\text{ mm}$ concave scallops along the trailing edge between adjacent batten stations. These scallops reduce fluttering drag and allow each batten segment to twist independently during the upstroke.

---

### 8. Subsystem 5: Articulated 2-DOF Raptor Fan Tail

The raptor tail emulates the fanned retrices of an eagle, delivering powerful pitch trim, elevator control, and yaw damping.

```
Raptor Tail Structure and Gimbal Kinematics:
 
                  +-----------------------------------+
                  |   2-DOF Universal Joint Gimbal    |
                  |     Pitch: ±25°  |  Yaw: ±20°     |
                  +-----------------+-----------------+
                                    |
          +-------------------------+-------------------------+
          |                         |                         |
          v                         v                         v
   [M2 Titanium Pushrod]     [CFRP Perimeter]          [M2 Titanium Pushrod]
   From Pitch Servo          Hoop Frame OD 2.0mm       From Yaw Servo
          |                         |                         |
          +-------------------------+-------------------------+
                                    |
                  +=================v=================+
                  |  EPP Foam Aerodynamic Core (5mm)  |
                  |  6x Tapered Balsa Radial Ribs     |
                  |  Span 380mm x Root Chord 190mm    |
                  +===================================+
```

#### 8.1 Tail Core and Perimeter Frame Fabrication
1.  **EPP Core Profiling:** Cut the tail fan core from $5.0\text{ mm}$ thick $30\text{ g/L}$ EPP foam sheet using a CNC hot-wire foam cutter or a fresh #11 scalpel. Planform: Span $b_t = 380.0\text{ mm}$, Root Chord $c_{t,root} = 190.0\text{ mm}$. Taper the foam thickness symmetrically from $5.0\text{ mm}$ at the root to $1.5\text{ mm}$ along the trailing edge.
2.  **Perimeter Frame Bending:** Form the outer perimeter hoop from a single $820.0\text{ mm}$ length of $\varnothing 2.0\text{ mm}$ solid pultruded carbon rod (EMP-01). Clamp the rod into a wooden contour jig and apply heat ($130^\circ\text{C}$ heat gun) to relieve internal bending stress.
3.  **Balsa Radial Rib Reinforcement:** Laser-cut six radial ribs from $1.5 \times 6.0\text{ mm}$ contest-grade quarter-sawn balsa wood (EMP-03). Bond the ribs radiating from the tail root forward attachment block out to the perimeter carbon hoop using UHU Por contact adhesive.
4.  **Perimeter Assembly:** Bond the bent carbon perimeter frame around the outer edge of the EPP foam core using 3M DP420 epoxy.

#### 8.2 2-DOF Gimbal Mechanism Installation
1.  **Universal Joint Fitment:** Inspect the 2-DOF aluminum gimbal mechanism (EMP-04). Verify that both orthogonal pivot axes rotate smoothly with zero measurable end-play ($< 0.02\text{ mm}$).
2.  **Spine Mounting:** Bolt the forward gimbal bracket to the rear bulkhead (FUS-04) using four M2x8mm Grade 12.9 alloy cap screws with Loctite 243 medium threadlocker.
3.  **Servo and Pushrod Installation:** 
    *   Mount the two Emax ES08MDII digital servos (EMP-06) symmetrically on the rear fuselage tray.
    *   Thread the M2 titanium pushrods (EMP-05) into nylon ball links. Connect the servo output arms to the tail gimbal control horns.
    *   Center both servos with a servo tester ($1500\text{ }\mu\text{s}$ neutral). Adjust turnbuckle lengths until the raptor tail rests perfectly horizontal ($\theta_{pitch} = 0.0^\circ$) and aligned with the spine ($\psi_{yaw} = 0.0^\circ$).
    *   Verify travel limits: Pitch authority $\pm 25.0^\circ$; Yaw authority $\pm 20.0^\circ$. Ensure no mechanical binding at full combined stick deflection.

---

### 9. Subsystem 6: Avionics, Electrical Harness & Pneumatic Plumbing

```
Electrical and Avionics Interconnection Architecture:
 
  +---------------------------------------------------------------+
  |            3S 11.1V 1300mAh 75C LiPo Battery Pack             |
  +-------------------------------+-------------------------------+
                                  | Main Power (XT60, 14 AWG)
                                  v
  +-------------------------------+-------------------------------+
  |             Power Distribution & Current Shunt                |
  +---------------+-------------------------------+---------------+
                  |                               |
                  v Raw 11.1V                     v Raw 11.1V
  +---------------+---------------+   +-----------+---------------+
  | Dual BLHeli_32 30A ESC Module |   | Synchronous 5V/3A BEC Reg |
  +-------+---------------+-------+   +-----------+---------------+
          |               |                       | Clean 5.2V DC
          v DShot600      v DShot600              v
     [Left Motor]   [Right Motor]     +-----------+---------------+
     Sunnysky 2830  Sunnysky 2830     | STM32H7 Autopilot Flight  |
                                      | Controller (Pixhawk Mini) |
                                      +---+-----------+-------+---+
                                          |           |       |
                 +------------------------+           |       +-------------------+
                 v I2C Bus                            v PWM                       v UART
  +--------------+--------------+             +-------+-------+           +-------+-------+
  | MS4525DO Digital Airspeed   |             | 2x Tail Servos|           | ELRS 2.4GHz   |
  | Sensor & Nose Pitot Tube    |             | Emax ES08MDII |           | Diversity Rx  |
  +-----------------------------+             +---------------+           +---------------+
```

#### 9.1 Autopilot and Vibration Isolation
1.  **Vibration Damping Mount:** Mount the STM32H7 / Pixhawk Mini flight controller (ELC-01) on the central avionics deck (FUS-05) at station $X = 75.0\text{ mm}, Y = 0.0\text{ mm}, Z = +15.0\text{ mm}$.
2.  **Silicone Dampers:** Use four M2 silicone vibration damping bobbins (durometer 30A) between the carbon tray and the autopilot PCB. Reciprocating flapping induces high-frequency frame accelerations ($\approx 8\text{ g}$ peak at $3.2\text{ Hz}$ harmonics); soft silicone isolation prevents IMU accelerometer saturation.
3.  **Orientation:** Orient the board arrow pointing directly forward along the $+X_{fuselage}$ direction.

#### 9.2 Pitot-Static Probe and Pneumatic Plumbing
1.  **Nose Installation:** Insert the aluminum micro Pitot-static tube (ELC-03) through the nose cone fairing (FUS-08) so that the probe extends $45.0\text{ mm}$ ahead of the fuselage nose into clean, undisturbed freestream airflow.
2.  **Tubing Routing:** Connect medical-grade silicone tubing ($\varnothing 2.0\text{ mm ID}$) from the total pressure (dynamic) and static ports of the probe to the MS4525DO differential pressure transducer:
    *   **Dynamic Port (Tip):** Connect to transducer port $P_1$.
    *   **Static Port (Side holes):** Connect to transducer port $P_2$.
3.  **Pneumatic Leak Check:** Slide a clean 5mL syringe onto each tube end. Depress syringe plunger slightly; verify that digital differential pressure registers immediately on telemetry without decaying over a 30-second hold.

#### 9.3 Wiring Harness and RF Hygiene
1.  **Motor Wiring:** Solder 18 AWG flexible silicone wire directly between the dual BLHeli_32 ESC outputs and the motor phase terminals. Keep phase wire runs identical in length ($< 60\text{ mm}$) to minimize inductive voltage spikes.
2.  **RF Separation:** Mount the ExpressLRS 2.4GHz receiver (ELC-04) inside the upper nacelle canopy, at least $80\text{ mm}$ away from the brushless motors and ESC switching circuitry. Route the dual dipole antennas orthogonally (one vertical, one horizontal) on the outside of the fiberglass/plastic canopy, away from carbon spars.

---

### 10. Pre-Flight Balancing, Center of Gravity & Range Verification

```
Longitudinal Center of Gravity Balancing Setup:
 
                 X = 0 mm (Root Leading Edge)
                 |
                 |      X_CoM = 87.0 mm (Target Balance Point)
                 |      |
                 v      v
    +============+======*======================================+ (Aircraft Spine)
    | [NOSE]     |      |                                      | [TAIL]
    +============+======|======================================+
                        |
                        ^
                 [ Knife-Edge Support ]
                 (Balance Stand at 87.0 mm)
```

#### 10.1 Center of Gravity (CoG) Balancing Procedure
1.  **Fully Equip Aircraft:** Install all flight hardware, including the 3S 1300mAh LiPo battery, canopy hatch, and all fasteners. AUW must be verified on a calibrated scale to equal $950.0\text{ g} \pm 10.0\text{ g}$.
2.  **Knife-Edge Fixture:** Set up a dual knife-edge balancing stand spaced $80\text{ mm}$ apart. Position the knife edges exactly $87.0\text{ mm}$ aft of the wing root leading edge ($X = 0.0\text{ mm}$).
3.  **Longitudinal Trim ($X_{CoM}$):**
    *   Place the ornithopter spine onto the knife edges.
    *   If the tail drops ($X_{CoM} > 87.0\text{ mm}$), loosen the battery Velcro strap and slide the 3S LiPo battery pack forward on tray FUS-05.
    *   If the nose drops ($X_{CoM} < 87.0\text{ mm}$), slide the battery aft.
    *   *Specification Limit:* $X_{CoM}$ must reside within $[+85.0\text{ mm}, +89.0\text{ mm}]$ ($29.2\% - 30.8\%$ MAC).
4.  **Lateral Symmetry Trim ($Y_{CoM}$):**
    *   Suspend the aircraft by a plumb-line looped under the front and rear spine centerline.
    *   Verify that both wingtips rest at identical horizontal waterlines. If a lateral tilt $> 0.5^\circ$ is observed, adjust internal wiring harness position until $Y_{CoM} = 0.0\text{ mm} \pm 1.0\text{ mm}$.
5.  **Vertical CoM Check ($Z_{CoM}$):**
    *   Verify that the battery pack is secured in the lower battery bay ($Z = +35.0\text{ mm}$). This lower placement ensures $Z_{CoM} = +11.5\text{ mm}$ below the wing hinge axis, providing passive roll righting stability.

---

### 11. Bench Testing & Initial Flapping Break-In Protocol

Never conduct initial motor runs with wings attached without tethering the aircraft in a test stand.

#### 11.1 Mechanical Dry Run (No Wings, Gearboxes Only)
1.  Connect the aircraft to a current-limited bench power supply set to $11.1\text{ V}$, current limit $5.0\text{ A}$.
2.  Command $10\%$ throttle via the flight controller. Motors should rotate smoothly at low RPM.
3.  Verify that both gearboxes spin freely without audible clicking, tooth catching, or excessive vibration. Total idle current draw for both gearboxes must measure $< 1.10\text{ A}$ at $11.1\text{ V}$.

#### 11.2 Progressive Flapping Break-In (Wings Installed)
Secure the fuselage spine rigidly into a bench-mounted test clamp. Clear all personnel $2\text{ meters}$ away from the flapping plane.

| Stage | Duration | Target Flapping Frequency ($f$) | Throttle % | Inspection & Success Criteria |
|---|:---:|:---:|:---:|---|
| **Phase 1** | $3.0\text{ min}$ | $1.0\text{ Hz}$ ($60\text{ RPM}$) | $\sim 20\%$ | Check connecting rod tracking; verify bearing retention clips remain seated. |
| **Phase 2** | $3.0\text{ min}$ | $2.0\text{ Hz}$ ($120\text{ RPM}$) | $\sim 40\%$ | Inspect gear tooth mesh for even grease distribution; check batten pocket tension. |
| **Phase 3** | $2.0\text{ min}$ | **$3.20\text{ Hz}$ (Cruise)** | $\sim 65\%$ | Measure flapping frequency via optical strobe. Verify current draw $\le 2.2\text{ A}$ ($24\text{ W}$). |
| **Phase 4** | $30\text{ sec}$ | **$4.00\text{ Hz}$ (Sprint)** | $\sim 85\%$ | Inspect spar tips for flutter; verify tail gimbal remains stable under downwash. |

#### 11.3 Post-Run Thermal Inspection
Immediately following the Phase 3 cruise test, inspect component temperatures using a non-contact infrared thermometer:
*   Motor Can Stator: $< 55^\circ\text{C}$ (Shutdown if $> 75^\circ\text{C}$)
*   Gearbox POM/Aluminum Teeth: $< 45^\circ\text{C}$
*   BLHeli_32 ESC MOSFETs: $< 50^\circ\text{C}$
*   LiPo Battery Cells: $< 38^\circ\text{C}$

If any component exceeds these thermal limits, inspect gear train backlash, clean away debris, apply DuPont Krytox synthetic grease to gear teeth, and re-verify free-wheeling resistance.

---
*End of Model Assembly Guide — Reference [CONSTRUCTION_SEQUENCE.md](CONSTRUCTION_SEQUENCE.md) for Step-by-Step Chronology.*
