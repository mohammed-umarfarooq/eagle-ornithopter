# Eagle-Inspired Robotic Ornithopter
## Component Identification & Technical Materials Catalog
### Visual Guide, Material Specifications & Receiving Inspection for Student Builders

---

### Table of Contents
1. [Overview of Aircraft Morphology & Functional Mapping](#1-overview-of-aircraft-morphology--functional-mapping)
2. [Structural Materials Guide & Mechanical Properties](#2-structural-materials-guide--mechanical-properties)
3. [Component Identification Catalog (All 18 Primary Items)](#3-component-identification-catalog-all-18-primary-items)
4. [Mechanical Fasteners, Hardware & Bearings Catalog](#4-mechanical-fasteners-hardware--bearings-catalog)
5. [Propulsion & Mechatronics Component Profiles](#5-propulsion--mechatronics-component-profiles)
6. [Avionics, Sensors & Electrical Profiles](#6-avionics-sensors--electrical-profiles)
7. [Quality Assurance (QA) & Receiving Inspection Checklist](#7-quality-assurance-qa--receiving-inspection-checklist)

---

### 1. Overview of Aircraft Morphology & Functional Mapping

The Eagle-Inspired Robotic Ornithopter translates the complex skeletal, muscular, and feather systems of the Golden Eagle (*Aquila chrysaetos*) into an elegant, buildable 6-subsystem mechatronic system.

```
Biological Avian Anatomy vs. Robotic Component Mapping:

  +-------------------------------+-----------------------------------+-------------------------------+
  | BIOLOGICAL EAGLE ANATOMY      | ROBOTIC ORNITHOPTER COMPONENT     | PRIMARY FUNCTIONAL EQUIVALENT |
  +-------------------------------+-----------------------------------+-------------------------------+
  | Pectoralis & Supracoracoideus | Sunnysky 2830 Motors + 24:1 Gears | Reciprocating Flapping Power  |
  | Humerus / Shoulder Joint      | 7075-T6 Cleats & MR684ZZ Bearings | 1-DOF Flapping Hinge Axis     |
  | Radius & Ulna (Forearm)       | 8.0mm OD Roll-Wrapped CFRP Spar   | High-Bending Root Skeleton    |
  | Carpometacarpus (Wrist)       | 6.0mm OD Stepped Tip CFRP Spar    | Spanwise Flexibility Gradient |
  | Digit Phalanges (Fingers)     | 1.5mm Solid CFRP Diagonal Battens | Aeroelastic Camber Guide      |
  | Primary Flight Feathers       | Icarex 31g/m² Ripstop Membrane    | Airfoil Lift & Thrust Billow  |
  | Pygostyle & Retrices (Tail)   | 2-DOF Articulated Raptor Fan Tail | Pitch Trim & Yaw Stabilization|
  | Nervous System & Semicircular | STM32H7 Flight Controller + IMU   | Real-Time Autonomous Flight   |
  +-------------------------------+-----------------------------------+-------------------------------+
```

---

### 2. Structural Materials Guide & Mechanical Properties

To ensure structural durability while achieving the strict $950.0\text{ g}$ All-Up Weight (AUW) ceiling, model-makers must utilize appropriate materials matched to local stress regimes.

```
+------------------------------------------------------------------------------------------------------+
|                                   STRUCTURAL MATERIALS SELECTION MATRIX                              |
+------------------------------------------------------------------------------------------------------+
| MATERIAL NAME          | DENSITY       | TENSILE MODULUS | YIELD STRENGTH | APPLICATION ZONE         |
|------------------------+---------------+-----------------+----------------+--------------------------|
| Roll-Wrapped 3K CFRP   | 1.55 g/cm³    | 135 GPa         | 1500 MPa       | Wing Leading Edge Spars  |
| Pultruded Solid CFRP   | 1.58 g/cm³    | 120 GPa         | 1300 MPa       | Chord Battens & Tail Hoop|
| 7075-T6 Aluminum       | 2.81 g/cm³    | 71.7 GPa        | 503 MPa        | Root Cleats & Cranks     |
| 6061-T6 Aluminum       | 2.70 g/cm³    | 68.9 GPa        | 276 MPa        | Ferrule Joiners & Gimbal |
| Icarex 31 Ripstop Poly | 31.0 g/m²     | High Tenacity   | Tear-stop grid | Aeroelastic Wing Skin    |
| EPP Foam (30 g/L)      | 0.030 g/cm³   | Compliant       | Elastic Bounce | Tail Core & Nose Bumper  |
| PETG Thermoplastic     | 1.27 g/cm³    | 2.1 GPa         | 50 MPa         | Nacelle Body Shell       |
| LW-PLA (Active Foaming)| 0.55 g/cm³    | 1.2 GPa         | 25 MPa         | Lightweight Canopy Hatch |
| Quarter-Sawn Balsa     | 0.12 g/cm³    | 4.5 GPa         | 20 MPa         | Tail Radial Stiffeners   |
+------------------------------------------------------------------------------------------------------+
```

#### 2.1 Composite Selection Rules
*   **Roll-Wrapped vs. Pultruded Tubes:** 
    *   *Roll-Wrapped Tubing:* Manufactured by wrapping pre-impregnated carbon plies around a mandrel with alternating fiber angles ($\pm 45^\circ, 0^\circ$). Used for the **leading edge spars** because it resists torsional twist and hoop burst under flapping bending moments.
    *   *Pultruded Rods/Tubes:* Fibers run strictly unidirectional ($0^\circ$). Highly resistant to pure bending along the axis, but easily splits longitudinally if drilled or crushed. Used for **diagonal battens** and **tail perimeter hoops**. Never drill cross-holes in pultruded rod.
*   **Aluminum Alloys:**
    *   *7075-T6 Aerospace Aluminum:* Zinc-alloyed, ultra-high-strength aluminum ($503\text{ MPa}$ yield). Machined for the **flapping root cleats** and **cranks**, where bearing press-fit loads and cyclic flapping fatigue dominate.
    *   *6061-T6 Structural Aluminum:* Silicon/magnesium-alloyed aluminum. Highly machinable, ductile, and corrosion-resistant. Used for **internal spar ferrules** and **tail gimbal brackets**.
*   **3D Printing Polymers:**
    *   *PETG (Polyethylene Terephthalate Glycol):* Ductile, absorbs cyclic impact vibration, resists moisture and UV. Used for the **fuselage nacelle lower shell** and internal brackets.
    *   *LW-PLA (Active Foaming Lightweight PLA):* Contains a chemical foaming agent that expands at temperatures above 215°C. At 230°C–235°C with a $50\%$ flow multiplier, print density drops from $1.24\text{ g/cm}^3$ to $0.55\text{ g/cm}^3$, saving over $40\text{ g}$ on fairings and hatches.
*   **Membrane Fabrics:**
    *   *Icarex 31 (Ripstop Polyester):* Made from high-tenacity polyester fibers woven with an airtight polyurethane finish. Unlike nylon (which stretches when exposed to humidity and absorbs up to $8\%$ water weight), Icarex has zero moisture uptake, preserving aerodynamic tension in all atmospheric conditions.

---

### 3. Component Identification Catalog (All 18 Primary Items)

The 18 primary components comprising the aircraft's All-Up Weight ($950.0\text{ g}$) are cataloged below with visual identifiers, dimensions, and datum positions.

```
+======================================================================================================+
| 01. FUSELAGE CENTRAL 3K CARBON SPINE & BULKHEAD SYSTEM                                               |
+======================================================================================================+
| Visual Identifier: Square 15x15mm hollow black weave carbon boom with three bonded CNC plates.       |
| Material: 3K roll-wrapped carbon square tube + 2.0mm carbon sheet bulkheads                          |
| Dimensions: 15.0 x 15.0 x 1.0 x 620.0 mm (Spine); Bulkheads: 85x60mm (Fwd), 95x68mm (Mid)          |
| Mass: 105.0 g (11.05% AUW) | Coordinates: X = +70.0 mm, Y = 0.0 mm, Z = +12.0 mm                    |
| Function: Primary structural backbone; carries gearboxes, wing root hinges, battery and tail.        |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 02. FUSELAGE AERODYNAMIC NACELLE SHELL & NOSE BUMPER                                                 |
+======================================================================================================+
| Visual Identifier: Contoured raptor body shell (black PETG lower nacelle, white LW-PLA top canopy).  |
| Material: 3D printed PETG (shell, t=1.2mm) + LW-PLA (hatch) + molded EPP foam bumper                 |
| Dimensions: 285.0 x 95.0 x 78.0 mm (Envelope)                                                        |
| Mass: 60.0 g (6.32% AUW) | Coordinates: X = +50.0 mm, Y = 0.0 mm, Z = +8.0 mm                        |
| Function: Streamlines airflow around electronics, houses battery bay, and absorbs nose landing shock.|
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 03. LEFT BRUSHLESS OUTRUNNER FLAPPING MOTOR                                                          |
+======================================================================================================+
| Visual Identifier: Compact anodized outrunner motor with 14-pole rotor and 3-wire silicone leads.    |
| Material / Model: Sunnysky X2830-1000KV Brushless DC Motor (180W continuous)                         |
| Dimensions: Stator OD 28.0 x L 30.0 mm; Shaft OD 3.175 x L 45.0 mm                                   |
| Mass: 62.0 g (6.53% AUW) | Coordinates: X = +35.0 mm, Y = -30.0 mm, Z = +12.0 mm                    |
| Function: Drives left gearbox independently; differential RPM commands roll and yaw moments.         |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 04. RIGHT BRUSHLESS OUTRUNNER FLAPPING MOTOR                                                         |
+======================================================================================================+
| Visual Identifier: Mirror-mounted Sunnysky outrunner motor on starboard bulkhead bracket.            |
| Material / Model: Sunnysky X2830-1000KV Brushless DC Motor (180W continuous)                         |
| Dimensions: Stator OD 28.0 x L 30.0 mm; Shaft OD 3.175 x L 45.0 mm                                   |
| Mass: 62.0 g (6.53% AUW) | Coordinates: X = +35.0 mm, Y = +30.0 mm, Z = +12.0 mm                    |
| Function: Drives right gearbox independently; synchronized in-phase during steady cruise.            |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 05. LEFT MULTI-STAGE PRECISION REDUCTION GEARBOX (24:1) & CRANK                                      |
+======================================================================================================+
| Visual Identifier: Dual carbon plate sandwich gearbox containing brass, POM, and 7075 aluminum gears.|
| Stages: Stage 1 (Brass 12T -> POM 48T = 4:1); Stage 2 (Brass 12T -> Al 72T = 6:1); Total = 24:1      |
| Dimensions: Frame 65.0 x 52.0 x 24.0 mm; Crank throw radius R = 16.00 mm                             |
| Mass: 48.0 g (5.05% AUW) | Coordinates: X = +45.0 mm, Y = -35.0 mm, Z = 0.0 mm                       |
| Function: Steps down motor speed from ~4600 RPM to 3.2 Hz flapping frequency; delivers 1.8 N·m torque.|
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 06. RIGHT MULTI-STAGE PRECISION REDUCTION GEARBOX (24:1) & CRANK                                     |
+======================================================================================================+
| Visual Identifier: Symmetrical starboard 24:1 gear drive with hardened steel crank pin.             |
| Stages: Identical 24:1 dual-reduction geartrain mirrored across fuselage centerline                  |
| Dimensions: Frame 65.0 x 52.0 x 24.0 mm; Crank throw radius R = 16.00 mm                             |
| Mass: 48.0 g (5.05% AUW) | Coordinates: X = +45.0 mm, Y = +35.0 mm, Z = 0.0 mm                       |
| Function: Converts rotary motor torque into reciprocating stroke motion for the starboard wing.      |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 07. LEFT WING STEPPED CARBON SPAR & 7075-T6 HINGE CLEATS                                             |
+======================================================================================================+
| Visual Identifier: 700mm carbon spar stepped from 8mm to 6mm, clamped in CNC 7075 bearing cleat.     |
| Material: 8mm/6mm roll-wrapped CFRP tube + 6061 ferrule + 7075-T6 cleat + 2x MR684ZZ bearings        |
| Dimensions: OD 8.0mm (0-450mm) stepped to OD 6.0mm (450-700mm); Cleat 42.0 x 18.0 x 8.0 mm          |
| Mass: 45.0 g (4.74% AUW) | Coordinates: X = +75.0 mm, Y = -320.0 mm, Z = 0.0 mm                      |
| Function: Primary spanwise bending spar; transfers 25 N peak aerodynamic lift to fuselage bearings.  |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 08. LEFT WING ICAREX MEMBRANE SKIN & 6x CFRP DIAGONAL BATTENS                                        |
+======================================================================================================+
| Visual Identifier: Trapezoidal translucent ripstop fabric wing skin with 6 swept black carbon rods.  |
| Material: Icarex 31g/m² ripstop polyester + Dacron sleeve + 6x 1.5mm pultruded CFRP rods (38° sweep) |
| Dimensions: Root Chord 300mm, Tip Chord 160mm, Span 700mm; Batten lengths: 285mm to 155mm           |
| Mass: 30.0 g (3.16% AUW) | Coordinates: X = +125.0 mm, Y = -380.0 mm, Z = 0.0 mm                     |
| Function: Lifting membrane; billows under pressure to generate lift and forward thrust during stroke.|
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 09. RIGHT WING STEPPED CARBON SPAR & 7075-T6 HINGE CLEATS                                            |
+======================================================================================================+
| Visual Identifier: Mirrored starboard 700mm stepped carbon spar with CNC 7075-T6 root cleat.         |
| Material: 8mm/6mm roll-wrapped CFRP tube + 6061 ferrule + 7075-T6 cleat + 2x MR684ZZ bearings        |
| Dimensions: OD 8.0mm (0-450mm) stepped to OD 6.0mm (450-700mm); Cleat 42.0 x 18.0 x 8.0 mm          |
| Mass: 45.0 g (4.74% AUW) | Coordinates: X = +75.0 mm, Y = +320.0 mm, Z = 0.0 mm                      |
| Function: Primary spanwise bending spar for starboard wing; rotates through 55° total stroke.        |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 10. RIGHT WING ICAREX MEMBRANE SKIN & 6x CFRP DIAGONAL BATTENS                                       |
+======================================================================================================+
| Visual Identifier: Mirrored starboard Icarex 31 wing membrane with 6 swept diagonal battens.         |
| Material: Icarex 31g/m² ripstop polyester + Dacron sleeve + 6x 1.5mm pultruded CFRP rods (38° sweep) |
| Dimensions: Root Chord 300mm, Tip Chord 160mm, Span 700mm; Batten lengths: 285mm to 155mm           |
| Mass: 30.0 g (3.16% AUW) | Coordinates: X = +125.0 mm, Y = +380.0 mm, Z = 0.0 mm                     |
| Function: Starboard lifting and propulsive membrane surface.                                         |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 11. RAPTOR FAN TAIL AERODYNAMIC FRAME (EPP / BALSA / MYLAR)                                          |
+======================================================================================================+
| Visual Identifier: Fanned eagle tail silhouette made of contoured white EPP foam and perimeter rod. |
| Material: 5mm EPP foam core (30g/L) + 6x balsa ribs + 2.0mm CFRP perimeter hoop frame                |
| Dimensions: Span 380.0 mm, Root Chord 190.0 mm, Core Thickness 5.0mm (tapered to 1.5mm at TE)        |
| Mass: 35.0 g (3.68% AUW) | Coordinates: X = +540.0 mm, Y = 0.0 mm, Z = -20.0 mm                      |
| Function: Generates horizontal tail volume (V_H = 0.433) for longitudinal static stability & trim.   |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 12. TAIL ARTICULATION SERVOS (2x EMAX ES08MDII DIGITAL METAL)                                        |
+======================================================================================================+
| Visual Identifier: Pair of micro black servos with brass/aluminum output gears and silicone leads.   |
| Material / Model: Emax ES08MDII Digital Metal-Gear Micro Servos (2x 12.0g)                           |
| Dimensions: 23.0 x 11.5 x 24.0 mm each                                                              |
| Mass: 24.0 g (2.53% AUW) | Coordinates: X = +480.0 mm, Y = 0.0 mm, Z = -5.0 mm                       |
| Function: Actuates pitch (±25°) and yaw (±20°) gimbal axes with 2.4 kg-cm torque and zero backlash.  |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 13. TAIL CONTROL PUSHRODS, HORNS & 2-DOF GIMBAL MOUNT                                                |
+======================================================================================================+
| Visual Identifier: Precision 2-axis aluminum universal joint and two threaded titanium pushrods.     |
| Material: 6061-T6 aluminum gimbal block + M2 titanium turnbuckles + nylon 66 ball links              |
| Dimensions: Gimbal 28.0 x 28.0 x 22.0 mm; Pushrods OD 2.0 x L 120.0 mm (M2 ends)                     |
| Mass: 8.0 g (0.84% AUW) | Coordinates: X = +502.0 mm, Y = 0.0 mm, Z = -5.0 mm                        |
| Function: Transmits servo rotation to tail fan deflection without angular slop or mechanical bind.  |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 14. DUAL BLHELI_32 30A SPEED CONTROLLERS (ESCS) MODULE                                               |
+======================================================================================================+
| Visual Identifier: Compact circuit board with dual 32-bit MCUs, MOSFET arrays and 35V capacitor.     |
| Protocol: DShot600 digital protocol with bidirectional RPM telemetry and active freewheeling         |
| Dimensions: 42.0 x 24.0 x 8.0 mm                                                                     |
| Mass: 24.0 g (2.53% AUW) | Coordinates: X = +30.0 mm, Y = 0.0 mm, Z = +24.5 mm                       |
| Function: Commutates left and right brushless motors independently from flight controller commands.  |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 15. FLIGHT CONTROLLER BOARD (STM32H7 / PIXHAWK MINI + IMU)                                           |
+======================================================================================================+
| Visual Identifier: Aluminum-shielded flight controller PCB mounted on silicone vibration bobbins.    |
| Processor & Sensors: STM32H743 MCU (480 MHz), dual ICM-42688-P 6-DOF IMUs, MS5611 barometer         |
| Dimensions: 36.0 x 36.0 x 14.0 mm (Standard 30.5x30.5mm mounting pattern)                           |
| Mass: 32.0 g (3.37% AUW) | Coordinates: X = +75.0 mm, Y = 0.0 mm, Z = +15.0 mm                       |
| Function: Runs Central Pattern Generator (CPG) flapping control and attitude estimation algorithms.  |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 16. AVIONICS SUITE (PITOT MS4525DO, ELRS RX, BEC, WIRING LOOM)                                       |
+======================================================================================================+
| Visual Identifier: Micro pressure sensor PCB, aluminum pitot tube, 2.4GHz receiver and wire bundle.  |
| Components: MS4525DO I2C transducer + RadioMaster RP3 ELRS Rx + 5V/3A BEC + 18AWG silicone harness   |
| Dimensions: Pitot Probe OD 3.0 x L 80.0 mm; Receiver 18.0 x 12.0 x 4.0 mm                            |
| Mass: 42.0 g (4.42% AUW) | Coordinates: X = +55.0 mm, Y = 0.0 mm, Z = +20.0 mm                       |
| Function: Provides calibrated airspeed telemetry, RC command link and clean 5.2V power distribution. |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 17. LITHIUM-POLYMER FLIGHT BATTERY PACK (3S 1300MAH 75C)                                             |
+======================================================================================================+
| Visual Identifier: Yellow/black shrink-wrapped 3-cell LiPo pack with heavy XT60 plug and JST-XH lead.|
| Chemistry / Rating: 3S1P Lithium-Cobalt Oxide (LiCoO2), 11.1V nominal, 1300mAh, 75C continuous      |
| Dimensions: 74.0 x 35.0 x 24.0 mm                                                                    |
| Mass: 145.0 g (15.26% AUW) | Coordinates: X = +15.0 mm, Y = 0.0 mm, Z = +35.0 mm                     |
| Function: Supplies 21W cruise electrical power for >15 minutes; forward position sets target CoM.    |
+------------------------------------------------------------------------------------------------------+
```

```
+======================================================================================================+
| 18. STRUCTURAL FASTENERS, STANDOFFS & DESIGN CONTINGENCY MARGIN                                      |
+======================================================================================================+
| Visual Identifier: Assorted black oxide Grade 12.9 socket screws, brass standoffs and trim ballast.  |
| Hardware: M2x6, M2.5x8, M3x12 screws, M2 nyloc nuts, brass spacers + lead trim ballast strip        |
| Standard: DIN 912 / ISO 4762 high-tensile hardware                                                   |
| Mass: 105.0 g (11.05% AUW) | Coordinates: X = +70.0 mm, Y = 0.0 mm, Z = +15.0 mm                     |
| Function: Assembles complete airframe structure and absorbs CAD iteration / adhesive variance.       |
+------------------------------------------------------------------------------------------------------+
```

---

### 4. Mechanical Fasteners, Hardware & Bearings Catalog

```
+------------------------------------------------------------------------------------------------------+
| HARDWARE SPECIFICATION | SIZE & STANDARD      | MATERIAL & GRADE      | CRITICAL USE APPLICATION     |
|------------------------+----------------------+-----------------------+------------------------------|
| MR684ZZ Ball Bearing   | 4x9x4 mm (Shielded)  | Chrome Steel ABEC-5   | Wing Root Cleat & Output Axle|
| MR693ZZ Ball Bearing   | 3x8x4 mm (Shielded)  | Chrome Steel ABEC-5   | Compound Gear Axle           |
| MR52ZZ Ball Bearing    | 2x5x2.5 mm (Shielded)| Chrome Steel ABEC-5   | Connecting Rod Crank Eyelets |
| Flapping Shoulder Pin  | OD 4.0 x L 28.0 mm   | Ti-6Al-4V Grade 5 Ti  | Main Wing Flapping Pivot     |
| Eccentric Crank Pin    | OD 4.0 x L 14.0 mm   | 40Cr Hardened Steel   | Flapping Crank Drive Pin     |
| Socket Cap Screws M2.5 | M2.5 x 8 mm (DIN 912)| Grade 12.9 Alloy Steel| Motor & Bulkhead Clamping    |
| Socket Cap Screws M2   | M2 x 6 mm (DIN 912)  | Grade 12.9 Alloy Steel| Gearbox Frame & Servo Mounts |
| Hex Threaded Standoffs | Hex 5.0 x M2.5 x 20mm| 6061-T6 Aluminum      | Gearbox Plate Structural Tie |
| Ball Links & Turnbuckle| M2 Threaded / 2.0mm  | Titanium & Nylon 66   | Tail Articulation Pushrods   |
+------------------------------------------------------------------------------------------------------+
```

---

### 5. Propulsion & Mechatronics Component Profiles

#### 5.1 Sunnysky X2830 1000KV Motor Technical Data
*   **Stator Diameter:** $28.0\text{ mm}$ | **Stator Thickness:** $30.0\text{ mm}$
*   **Rotor Configuration:** 12N14P (12 stator slots, 14 neodymium rotor poles)
*   **No-Load Current ($I_0$):** $0.75\text{ A}$ at $10.0\text{ V}$
*   **Internal Resistance ($R_i$):** $0.062\text{ }\Omega$
*   **Continuous Power:** $180\text{ W}$ ($300\text{ W}$ peak burst for 15s)
*   **Shaft Diameter:** $3.175\text{ mm}$ ($1/8\text{ inch}$) precision ground steel

#### 5.2 Transmission Geartrain Kinematics (24:1 Dual Stage)
*   **Module:** $0.50\text{ mm}$ metric gear tooth profile (Pressure Angle $20.0^\circ$)
*   **Stage 1 (Motor Pinion to Intermediate Spur):**
    *   Pinion: $12\text{ Teeth}$ (Brass, Pitch Circle Diameter $PCD = 6.00\text{ mm}$)
    *   Spur: $48\text{ Teeth}$ (Delrin POM, $PCD = 24.00\text{ mm}$)
    *   Reduction Ratio: $48 / 12 = 4.00 : 1$
*   **Stage 2 (Intermediate Pinion to Output Crank Gear):**
    *   Pinion: $12\text{ Teeth}$ (Brass, $PCD = 6.00\text{ mm}$)
    *   Output Gear: $72\text{ Teeth}$ (7075-T6 Hard-Anodized Aluminum, $PCD = 36.00\text{ mm}$)
    *   Reduction Ratio: $72 / 12 = 6.00 : 1$
*   **Total Drive Reduction:** $4.00 \times 6.00 = \mathbf{24.00 : 1}$
*   **Nominal Cruise Operating Speed:**
    *   Wing Flapping Frequency: $f = 3.20\text{ Hz}$ ($192\text{ cycles/min}$)
    *   Motor Shaft Speed: $192 \times 24 = \mathbf{4,608\text{ RPM}}$
    *   Duty Cycle: Well within the motor's peak efficiency plateau ($78\% - 82\%$).

---

### 6. Avionics, Sensors & Electrical Profiles

#### 6.1 STM32H7 Autopilot Pinout & Allocation
*   **Microcontroller:** STM32H743VIT6 32-bit ARM Cortex-M7 running at $480\text{ MHz}$ ($1\text{ MB RAM}, 2\text{ MB Flash}$).
*   **PWM / DShot Output Allocation:**
    *   `TIM1_CH1` (Pin PE9): Left Motor ESC (DShot600)
    *   `TIM1_CH2` (Pin PE11): Right Motor ESC (DShot600)
    *   `TIM2_CH1` (Pin PA0): Tail Pitch Servo (PWM $50 - 333\text{ Hz}$)
    *   `TIM2_CH2` (Pin PA1): Tail Yaw Servo (PWM $50 - 333\text{ Hz}$)
*   **Sensor Communication Buses:**
    *   `SPI1`: Primary InvenSense ICM-42688-P 6-DOF IMU ($8\text{ kHz}$ sample rate)
    *   `SPI4`: Secondary Bosch BMI088 low-noise IMU (backup redundant attitude channel)
    *   `I2C1`: TE MS4525DO Digital Differential Pressure Sensor (Airspeed)
    *   `USART1`: ExpressLRS 2.4GHz Telemetry & RC Link ($420,000\text{ baud}$)

---

### 7. Quality Assurance (QA) & Receiving Inspection Checklist

Before integrating parts into the airframe assembly, conduct the following incoming inspection:

```
+------------------------------------------------------------------------------------------------------+
| STEP | ITEM TO INSPECT                 | ACCEPTANCE TOLERANCE       | METHOD / TOOL UTILIZED         |
|------+---------------------------------+----------------------------+--------------------------------|
| 1    | Carbon Tubing Outer Diameter    | OD = 8.00 ± 0.05 mm        | Digital Vernier Calipers       |
| 2    | Carbon Tubing Straightness      | < 0.3 mm runout over 500mm | Surface Plate & Feeler Gauge   |
| 3    | 7075 Hinge Cleat Bearing Bores  | ID = 9.00 +0.015/-0.000 mm | Metric Pin Gauges (H7 fit)     |
| 4    | Miniature Bearing Smoothness    | Free spin; zero grit/play  | Hand spin on ground arbor      |
| 5    | Gear Tooth Backlash (Mod 0.5)   | 0.04 to 0.08 mm backlash   | Dial Indicator & Paper Gauge   |
| 6    | Motor Phase Winding Resistance  | R_phase = 0.062 ± 0.005 Ω  | 4-Wire Milliohm Meter          |
| 7    | Motor Shaft Runout              | < 0.015 mm TIR at tip      | Dial Test Indicator on V-Block |
| 8    | Icarex 31 Fabric Porosity       | Zero light pinholes        | Backlight Inspection Table     |
| 9    | 3S LiPo Internal Resistance     | IR < 4.0 mΩ per cell       | Smart LiPo Battery Analyzer    |
| 10   | Subsystem Item Mass Check       | Within ±2% of Mass Budget  | 0.1g Precision Balance Scale   |
+------------------------------------------------------------------------------------------------------+
```

---
*End of Component Identification Catalog — Reference [MODEL_ASSEMBLY_GUIDE.md](MODEL_ASSEMBLY_GUIDE.md) for Assembly Protocols.*
