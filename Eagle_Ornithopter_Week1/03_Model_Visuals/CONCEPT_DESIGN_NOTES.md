# Biomimetic Industrial Design & Concept Aesthetic Specification
## Eagle-Inspired Robotic Ornithopter — Undergraduate Engineering & Model-Making Reference

**Document Identifier:** `EAGLE-ID-W01-V01`  
**Discipline:** Biomimetic Industrial Design, Avian Morphology & Mechatronic Packaging  
**Target Platform:** 1.50 m Wingspan Eagle-Inspired Ornithopter Prototype (AUW: 950 g)  
**Reference Species:** Golden Eagle (*Aquila chrysaetos*) & Bald Eagle (*Haliaeetus leucocephalus*)  
**Location:** `c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals\`  

---

## 1. Executive Summary & Biomimetic Industrial Design Philosophy

The primary objective of this industrial design assignment is to synthesize the unmistakable majesty, predatory presence, and biological elegance of true apex raptors (*Aquila chrysaetos* and *Haliaeetus leucocephalus*) with the rigorous mechanical, structural, and mass constraints of an autonomous robotic flapping-wing aircraft.

Many robotic ornithopters suffer from an unfortunate aesthetic dichotomy: they either resemble skeletal, unclad test-rigs lacking organic character, or they incorporate bulky, heavy decorative shells that ruin aerodynamic efficiency and aerodynamic balance. For our undergraduate model-making team, the design philosophy is **Functional Biomimicry**:
> *Every sculpted contour, feather slot, and biological surface feature must serve a dual purpose — embodying recognizable eagle aesthetics while functioning as an aerodynamic fairing, structural bulkhead, cooling duct, sensor bay, or maintenance access hatch.*

### Baseline Engineering Alignment
All concept graphics and design notes are strictly harmonized with the Week 1 Engineering Specifications:
*   **Total Wingspan ($b$):** $1.50\text{ m}$ ($1500\text{ mm}$)
*   **Root Chord ($c_{root}$):** $0.30\text{ m}$ ($300\text{ mm}$); **Tip Chord ($c_{tip}$):** $0.16\text{ m}$ ($160\text{ mm}$)
*   **Mean Aerodynamic Chord ($\bar{c}$):** $0.24\text{ m}$ ($240\text{ mm}$)
*   **Aspect Ratio ($AR$):** $6.25$  |  **Total Wing Area ($S$):** $0.360\text{ m}^2$
*   **All-Up Weight (AUW, $M$):** $0.950\text{ kg}$ ($950\text{ g}$)  |  **Wing Loading ($W/S$):** $25.88\text{ N/m}^2$
*   **Target Flapping Frequency ($f$):** $3.20\text{ Hz}$ ($2.5 - 4.0\text{ Hz}$ range)
*   **Steady Cruise Airspeed ($V_\infty$):** $8.5\text{ m/s}$ ($30.6\text{ km/h}$)
*   **Target Center of Mass ($X_{CoM}$):** $87.0\text{ mm}$ aft of Root Leading Edge ($36.3\%\text{ MAC}$)
*   **Vertical Center of Mass ($Z_{CoM}$):** $+11.5\text{ mm}$ Nadir (below flapping hinge axis)
*   **Complete Aircraft Neutral Point ($X_{np}$):** $114.6\text{ mm}$ aft of RLE ($47.8\%\text{ MAC}$)
*   **Static Margin ($SM$):** $+11.5\%\text{ to } +18.3\%\text{ MAC}$ (inherently stable pitch trim)

---

## 2. Biological Raptor Anatomy: Comparative Zoological Analysis

To guide students in modeling and styling, we analyze the comparative morphology of the two premier North American / Eurasian eagles: the **Golden Eagle** (*Aquila chrysaetos*) and the **Bald Eagle** (*Haliaeetus leucocephalus*).

```
+==================================================================================================+
|                                BIOLOGICAL COMPARATIVE MATRIX                                     |
+==================================================================================================+
| Feature               | Golden Eagle (Aquila chrysaetos)    | Bald Eagle (Haliaeetus leucocephalus)|
+-----------------------+-------------------------------------+------------------------------------+
| Ecological Niche      | Montane, upland soaring hunter      | Riverine, lacustrine fish hunter   |
| Primary Flight Mode   | Thermal soaring, high L/D gliding   | Deep flapping, active coastal dash |
| Wing Aspect Ratio     | AR ~ 6.5 - 7.2 (broad soaring)      | AR ~ 6.0 - 6.6 (heavy lifting)     |
| Wingtip Emargination  | Deeply slotted primaries (P6-P10)   | Deeply slotted primaries (P6-P10)   |
| Tail Morphology       | Long, wedge-shaped 12-retrix fan    | Broad, fanned wedge (12 rectrices) |
| Cranial / Beak Shape  | Shorter, dark hook, amber eyes      | Massive deep yellow culmen hook    |
| Supraorbital Ridge    | Moderately deep, sharp brow ridge   | Exceptionally prominent, stern brow|
| Pectoral Bulge        | Sleek, aerodynamic breast           | Massive deep carina / sternal keel |
| Plumage Colorway      | Dark bronze/umber with golden nape  | High-contrast white head & tail    |
+==================================================================================================+
```

### 2.1 The Golden Eagle (*Aquila chrysaetos*)
The Golden Eagle is the quintessential thermal soarer. Its wings feature high camber and broad chord across the inboard secondaries, tapering gently toward outer primaries that display pronounced **feather emargination** (narrowed vanes on primaries P6 through P10). When splayed, these emarginated tips act like multi-element winglets, allowing air to circulate through individual slots. This mechanism diffuses the high-energy wingtip vortex, reducing induced drag by $12 - 15\%$ during steady cruising.

Its cranial profile features a moderately hooked bill, warm amber-golden irises, and elongated, lancet-shaped nape feathers (hackles) that shimmer in golden-bronze tones. These hackles help smooth boundary-layer airflow across the cervical transition into the back.

### 2.2 The Bald Eagle (*Haliaeetus leucocephalus*)
The Bald Eagle, a sea eagle (*Haliaeetus* genus), possesses an exceptionally robust muscular structure. Its sternal carina (breastbone keel) is remarkably deep to anchor the massive *pectoralis major* (downstroke) and *supracoracoideus* (upstroke) muscles needed to lift heavy fish from water surfaces.

Visually, the adult Bald Eagle is renowned for its high-contrast colorway: an immaculate snow-white head and tail contrasting sharply with an obsidian/dark chocolate body. Its beak is a formidable, chrome-yellow weapon with a dramatically arched culmen and a distinct tomial tooth. Most importantly for industrial design, the Bald Eagle has an **exceptionally pronounced supraorbital brow ridge** (an osseous overhang above the eye socket), which shields its pale yellow eyes from overhead solar glare while imparting an intimidating, focused, predatory gaze.

### 2.3 The Hybrid Synthesis Strategy for Our Ornithopter
To maximize both aerodynamic performance and visual identity, our robotic ornithopter adopts a **synergistic biomimetic hybrid**:
1.  **Wing Planform & Slotted Primaries:** Sourced from the **Golden Eagle** ($AR = 6.25$, cambered inboard secondaries, and 5-finger slotted wingtip emargination) to maximize lift-to-drag ratio and soaring endurance.
2.  **Cranial, Beak, and Keel Volume:** Sourced from the **Bald Eagle** (dramatic hooked culmen, aggressive supraorbital brow ridge, and deep muscular chest nacelle) to provide ample internal volume for the twin 2830 brushless motors, 24:1 gearboxes, and low-slung 3S LiPo battery.

---

## 3. Anatomical Body Proportions & Mechanical Translation

```
   LONGITUDINAL BODY STATIONS & COMPONENT PACKAGING ARCHITECTURE:

   X = -145 mm (Beak Tip Hook / Impact Bumper)
   |
   |   X = -112 mm (Cere & Nares Pitot Port)
   |   |
   |   |      X = -75 mm (Supraorbital Eye Brow Ridge & Canopy Lock)
   |   |      |
   |   |      |      X = 0 mm (Datum: Wing Root Leading Edge - RLE)
   |   |      |      |
   |   |      |      |   X = 15 mm (3S 1300mAh LiPo in Ventral Keel)
   |   |      |      |   |
   |   |      |      |   |   X = 35 mm (Dual 2830 Brushless Motors)
   |   |      |      |   |   |
   |   |      |      |   |   |  X = 45 mm (24:1 Gearboxes & Flapping Hinges)
   |   |      |      |   |   |  |
   |   |      |      |   |   |  |  X = 60 mm (Wing Aerodynamic Center, 25% MAC)
   |   |      |      |   |   |  |  |
   |   |      |      |   |   |  |  |      X = 87 mm (TARGET CENTER OF MASS, 36.3% MAC)
   |   |      |      |   |   |  |  |      |
   |   |      |      |   |   |  |  |      |     X = 114.6 mm (Complete Aircraft Neutral Point)
   |   |      |      |   |   |  |  |      |     |
   |   |      |      |   |   |  |  |      |     |              X = 530 mm (Tail Micro Servos)
   |   |      |      |   |   |  |  |      |     |              |
   |   |      |      |   |   |  |  |      |     |              |   X = 580 mm (2-DOF Tail Gimbal)
   |   |      |      |   |   |  |  |      |     |              |   |
   v   v      v      v   v   v  v  v      v     v              v   v                  v X = 770 mm
   +---+------+------+---+---+--+--+------+-----+--------------+---+------------------+
   |   HEAD   | NECK |    MUSCULAR CHEST  |   TAPERED SPINE   |   |  12-RETRIX TAIL  |
   |  CANOPY  | COWL |    MOTOR NACELLE   |   AVIONICS BOOM   |   |     FAN BLADES   |
   +---+------+------+---+---+--+--+------+-----+--------------+---+------------------+
```

### 3.1 Head & Cranial Architecture
*   **Hooked Beak & Culmen:**
    *   *Aesthetic Role:* Defines the aggressive raptorial silhouette. Hook curvature drops $25\text{ mm}$ over a length of $35\text{ mm}$.
    *   *Engineering Role:* The beak acts as a forward impact bumper during rough grass landings. The nostrils (nares) at $X = -112\text{ mm}$ serve as intake ports for a miniature Pitot static airspeed sensor or provide an aperture for a forward-facing FPV camera lens ($14 \times 14\text{ mm}$ nano camera).
    *   *Student Prototyping:* 3D-printed in lightweight foamed PLA (LW-PLA) or vacuum-formed from $0.5\text{ mm}$ high-impact PETG, finished in gloss raptor-gold paint.
*   **Supraorbital Brow Ridge:**
    *   *Aesthetic Role:* Creates the piercing, focused eagle gaze by canting forward at $25^\circ$ over the eye socket.
    *   *Engineering Role:* The ridge forms a structural stiffening lip along the canopy parting line. Neodymium disc magnets ($5 \times 2\text{ mm}$) embedded beneath the brow ridge mate with steel pins on the fuselage spine, creating a tool-free quick-release canopy clasp.
*   **Slender Neck Cowl:**
    *   *Aesthetic Role:* Narrow cervical transition ($w = 60\text{ mm}$) that widens gracefully into the shoulders.
    *   *Engineering Role:* Prevents high-energy flow separation between the head and fuselage while maintaining a minimum of $15\text{ mm}$ lateral clearance from the reciprocating wing root horn cleats.

### 3.2 Muscular Chest / Pectoral Nacelle
*   **Avian Keel Parallel:** In biological eagles, the *pectoralis major* muscles account for up to $20\%$ of total body weight. In our robotic bird, the twin brushless motors and reduction gearboxes account for $220\text{ g}$ ($23.16\%$ of AUW).
*   **Fuselage Nacelle Geometry:**
    *   Maximum external width: $w_f = 100\text{ mm}$ ($100\text{ mm}$ across motor bay).
    *   Maximum nacelle depth: $h_f = 95\text{ mm}$ (from dorsal spine to ventral keel).
    *   Cross-sectional shape: Aerodynamic teardrop with rounded shoulders that suppress crossflow vortex shedding during flapping oscillations.
*   **Packaging Architecture:**
    *   **Dual 2830 Outrunner Motors ($1000\text{ KV}$):** Mounted side-by-side at $X = 35\text{ mm}, Y = \pm 30\text{ mm}, Z = -12\text{ mm}$ on dual $2.0\text{ mm}$ carbon/aluminum motor bulkheads.
    *   **Dual 24:1 Spur Gearboxes:** Multi-stage gear trains with eccentric crankpins located at $X = 45\text{ mm}, Y = \pm 35\text{ mm}, Z = 0\text{ mm}$.
    *   **Flapping Root Hinges:** CNC aluminum cleats with dual MR684ZZ ball bearings at $X = 45\text{ mm}, Y = \pm 45\text{ mm}, Z = 0\text{ mm}$.
    *   **Ventral Battery Keel:** 3S 1300mAh LiPo ($145\text{ g}$) positioned in the lowest cavity ($X = 15\text{ mm}, Z = -50\text{ mm}$), ensuring the center of gravity sits safely below the flapping axis ($Z_{CoM} = +11.5\text{ mm}$ nadir). A magnetic lower hatch allows battery changes without disturbing the wing mechanisms.

### 3.3 Tapering Aft Fuselage & Caudal Peduncle
*   *Aesthetic Role:* Smoothly tapers from the wide chest ($100\text{ mm}$) down to a slender caudal peduncle ($20\text{ mm}$ wide at $X = 580\text{ mm}$), echoing the slender pelvic body of an eagle in flight.
*   *Engineering Role:* Minimizes pressure drag and accommodates the central structural boom: a $15 \times 15 \times 1.0\text{ mm}$ roll-wrapped 3K carbon fiber square tube. Houses the STM32H7 flight controller at $X = 75\text{ mm}$, dual ESCs at $X = 30\text{ mm}$, and two Emax ES08MDII digital micro servos ($12\text{ g}$ each) at $X = 530\text{ mm}$ for tail control.

### 3.4 Empennage: Articulated 12-Retrix Fan Tail
*   *Biological Prototype:* Eagles possess 12 primary rectrices arranged in bilateral pairs (6 left, 6 right). During soaring, the tail is fully fanned to increase total lifting area and damp pitch oscillations. During maneuvers, the bird twists and cants the tail fan to generate pitch and yaw moments.
*   *Robotic Articulation:*
    *   **2-DOF Universal Joint Gimbal:** Located at $X = 580\text{ mm}, Y = 0\text{ mm}, Z = 0\text{ mm}$.
    *   **Pitch (Elevator) Authority:** $\pm 25^\circ$ continuous trim via upper pushrod.
    *   **Yaw (Rudder) Authority:** $\pm 20^\circ$ continuous trim via lateral bellcrank.
*   *Fan Structure:* 12 radial feather ribs made of $1.0\text{ mm}$ pultruded carbon rods, fanning out across a span of $380\text{ mm}$ and a chord of $200\text{ mm}$, yielding a total tail area $S_t = 0.072\text{ m}^2$ ($20\%$ of wing area). The ribs are covered with heat-shrunk transparent Mylar or printed Icarex ripstop polyester with scalloped feather tips.

---

## 4. Wing Planform, Aeroelasticity & Primary Feather Emargination

```
  DORSAL WING PLANFORM GEOMETRY & STRUCTURAL ANATOMY (Half-Span = 750 mm):

  Y = 0 mm (Fuselage Centerline)
  |   Y = 50 mm (Wing Root Hinge Station)
  |   |
  |   |    Batten #1 (CFRP Rod, 38 deg sweep)
  |   |    |    Batten #2
  |   |    |    |    Batten #3
  |   |    |    |    |    Batten #4
  |   |    |    |    |    |    Batten #5
  |   |    |    |    |    |    |    Batten #6
  |   |    |    |    |    |    |    |           SLOTTED TIP EMARGINATION:
  |   |    |    |    |    |    |    |           P6  P7  P8  P9  P10 (Slotted Finger Spars)
  v   v    v    v    v    v    v    v           v   v   v   v   v
  +---+----+----+----+----+----+----+-----------+---+---+---+---+---> +Y (Starboard)
  |   | \    \    \    \    \    \            |   |   |   |   |
  |   |  \    \    \    \    \    \           |   |   |   |   |   X = 65 mm (P10 Tip)
  |   |   \    \    \    \    \    \          |   |   |   |   |
  |   |    \    \    \    \    \    \         |   |   |   |   |
  |   |     \    \    \    \    \    \        |   |   |   |   |
  +===+======\====\====\====\====\====\=======+===+===+===+===+  <-- Main Spar (8mm -> 6mm)
  |   |       \    \    \    \    \    \      |   |   |   |   |
  |   |        \    \    \    \    \    \     |   |   |   |   |   X = 160 mm (Effective Tip Chord)
  |   |         \    \    \    \    \    \    |   |   |   |   |
  |   |          \    \    \    \    \    \   |   |   |       |
  |   |           \    \    \    \    \    \  |   |           |   X = 230 mm (P6 Tip)
  |   |            \    \    \    \    \    \ |               |
  |   |             \    \    \    \    \    \|               |
  +---+--------------+----+----+----+----+----+---------------+  <-- Trailing Edge (Billow Membrane)
      X = 300 mm (Root Chord)
```

### 4.1 Planform Sizing & Proportions
*   **Total Wingspan ($b$):** $1.50\text{ m}$ ($1500\text{ mm}$).
*   **Center Fuselage Width ($w_f$):** $0.10\text{ m}$ ($100\text{ mm}$).
*   **Individual Moving Wing Length ($R$):** $R = \frac{b - w_f}{2} = \mathbf{0.70\text{ m}}$ ($700\text{ mm}$).
*   **Root Chord ($c_{root}$):** $0.30\text{ m}$ ($300\text{ mm}$) at the fuselage junction.
*   **Tip Chord ($c_{tip}$):** $0.16\text{ m}$ ($160\text{ mm}$) at the base of the primary finger slots.
*   **Taper Ratio ($\lambda$):** $\lambda = \frac{c_{tip}}{c_{root}} = \frac{0.16}{0.30} = 0.5333$.
*   **Mean Aerodynamic Chord ($\bar{c}$):** $\mathbf{0.240\text{ m}}$ ($240\text{ mm}$).
*   **Wing Area ($S$):** $\mathbf{0.360\text{ m}}^2$ (including fuselage carry-through).
*   **Aspect Ratio ($AR$):** $AR = \frac{b^2}{S} = \frac{1.50^2}{0.360} = \mathbf{6.25}$.

### 4.2 Curved Leading Edge Spar
Biological raptor wings do not feature straight, angular leading edges; they exhibit a gentle, sweeping S-curve that transitions from slight forward sweep at the wrist into graceful aft sweep toward the wingtip.
*   *Spar Sizing:* High-modulus roll-wrapped carbon fiber tube.
    *   Inboard Section ($y = 50\text{ mm to } 450\text{ mm}$): $OD = 8.0\text{ mm}$, wall thickness $t = 1.0\text{ mm}$. Sized to handle peak cyclic downstroke bending moments ($M_{bend,max} \approx 6.8\text{ N}\cdot\text{m}$).
    *   Outboard Section ($y = 450\text{ mm to } 750\text{ mm}$): Stepped down via a precision carbon ferrule to $OD = 6.0\text{ mm}$, $t = 0.8\text{ mm}$. Sizing allows spanwise flexure during stroke reversal, absorbing inertial peak stresses.

### 4.3 Aeroelastic Camber & Diagonal Battens
*   **Skin Membrane:** High-tenacity Icarex 31 ripstop polyester ($31\text{ g/m}^2$) or lightweight Mylar laminate ($25\text{ g/m}^2$). The skin is held under spanwise tension between the root cleat and the tip spar, but remains unsupported along the trailing edge between battens.
*   **Diagonal Battens (6 per wing):** Solid pultruded carbon fiber rods ($1.5\text{ mm}$ diameter) anchored to the leading-edge spar via 3D-printed POM clips and bonded to the membrane along diagonal bias lines ($35^\circ - 45^\circ$ sweep relative to the spar).
*   **Passive Aeroelastic Twisting (Washout):** Under dynamic aerodynamic pressure during the downstroke, the unsupported membrane between battens billows upward, creating a natural $6.0 - 6.5\%$ camber profile. Concurrently, the diagonal orientation of the battens forces the wingtip to twist leading-edge down (washout twist $\Delta \theta_{tip} \approx -6^\circ\text{ to } -8^\circ$), converting vertical lift forces into forward thrust vectors without requiring complex servos.

### 4.4 Primary Feather Emargination (Slotted Wingtips)
Biological eagles possess 5 distinct emarginated primary feathers (P6, P7, P8, P9, and P10) that form open slots at the wingtip during soaring:
*   *Aerodynamic Physics:* On a conventional planar wing, high pressure from the underside spills around the square tip into the low-pressure upper surface, rolling into a single intense tip vortex that induces significant downwash and drag ($C_{Di} \propto \frac{C_L^2}{\pi e AR}$).
*   *Avian Solution:* The 5 separated primary feathers act as a multi-stage vortex diffuser. By splitting the single vortex into 5 smaller, vertically staggered micro-vortices, the downwash velocity is sharply reduced, and viscous dissipation is accelerated. Research demonstrates that this reduces induced drag by $12 - 15\%$ and increases maximum usable lift coefficient ($C_{L,max}$) by $18\%$, postponing stall during high-angle bank maneuvers.
*   *Student Model-Maker Implementation:*
    *   At station $y = 570\text{ mm}$ to $750\text{ mm}$, five $1.5\text{ mm}$ carbon rod fingers are anchored into a lightweight 3D-printed tip bracket.
    *   Each finger is individually covered with an aerodynamic Icarex feather vane with a scalloped trailing edge.
    *   The fingers are molded with a subtle upward dihedral stagger ($+5\text{ mm}$ vertical rise per feather from P6 to P10), replicating biological multi-tier tip geometries.

---

## 5. Center of Mass, Static Margin & Avian Flight Dynamics

### 5.1 Center of Mass ($X_{CoM}$) & Neutral Point ($X_{np}$)
Proper longitudinal stability is the most critical factor determining whether an ornithopter will soar gracefully or stall violently into the ground:

$$\text{Static Margin } (SM) = \frac{X_{np} - X_{CoM}}{\bar{c}} \times 100\%$$

*   **Wing Aerodynamic Center ($X_{ac,w}$):** Located at $25\%\text{ MAC} = 0.25 \times 240.0\text{ mm} = \mathbf{60.0\text{ mm}}$ aft of RLE.
*   **Target Center of Mass ($X_{CoM}$):** Sized and balanced to sit at $X_{CoM} = \mathbf{87.0\text{ mm}}$ ($36.3\%\text{ MAC}$).
*   **Aircraft Neutral Point ($X_{np}$):** Calculated including the stabilizing contribution of the horizontal 12-retrix tail fan ($S_t = 0.072\text{ m}^2, l_t = 0.52\text{ m}, V_H = 0.4333$):
    $$X_{np} = 60.0\text{ mm} + 54.6\text{ mm} = \mathbf{114.6\text{ mm}} \quad (47.75\%\text{ MAC})$$
*   **Resulting Static Margin:**
    $$SM = \frac{114.6\text{ mm} - 87.0\text{ mm}}{240.0\text{ mm}} = \frac{27.6\text{ mm}}{240.0\text{ mm}} = \mathbf{+11.50\%\text{ MAC}}$$

A positive static margin between $+11.5\%$ and $+18.0\%$ guarantees inherent aerodynamic pitch stability ($C_{m,\alpha} < 0$): when encountering a headwind gust or thermal upwelling that increases angle of attack, the ornithopter generates an automatic pitch-down restoring moment without requiring immediate servo correction.

### 5.2 Vertical Center of Mass & Pendulum Restoring Moment
By slinging the heavy 3S LiPo battery pack ($145\text{ g}$) into the lowest keel bay, the vertical center of mass is established at:

$$Z_{CoM} = \mathbf{+11.5\text{ mm}} \quad (\text{Nadir, physically } 11.5\text{ mm below the wing hinge axis})$$

When the aircraft experiences asymmetric roll disturbances from gust shedding or differential wing stroke reversal, this low-slung mass creates a natural pendulum restoring torque:

$$\frac{\partial M_{roll}}{\partial \phi} = - M \cdot g \cdot Z_{CoM} = - (0.950\text{ kg}) (9.81\text{ m/s}^2) (0.0115\text{ m}) = \mathbf{-0.107\text{ N}\cdot\text{m/rad}}$$

This restoring stiffness dampens cycle-to-cycle roll nodding, keeping the eagle stably upright in cruise flight.

### 5.3 Body Pitch Nodding Phenomenon
As the reciprocating wings ($m_{wings} = 140\text{ g}$) oscillate vertically at $3.2\text{ Hz}$ through a stroke amplitude $\Phi = 55^\circ$, the peak inertial reaction force exerted on the central spine reaches $F_{z,inert,max} \approx 8.15\text{ N}$. Because the flapping hinges are located at $X = 45\text{ mm}$ (ahead of $X_{CoM} = 87\text{ mm}$ by $\Delta x = 42\text{ mm}$), this oscillating inertial force induces a periodic pitching moment ($M_{pitch,max} = 0.342\text{ N}\cdot\text{m}$). This produces the characteristic avian "head-nodding" pitch motion ($\pm 2.5^\circ$), which mimics natural bird flight.

---

## 6. Aesthetic Finishing, Liveries & Colorways

Undergraduate model-makers are encouraged to finish their prototypes in one of two authentic, high-impact colorways:

```
+==================================================================================================+
|                                    COLORWAY PALETTES & FINISHES                                  |
+==================================================================================================+
| Component          | Golden Eagle Variant (Woodland / Mountain) | Bald Eagle Variant (Riverine / Marine)|
+--------------------+--------------------------------------------+---------------------------------------+
| Head & Beak        | Tawny-amber head, charcoal beak tip        | Snow-white head, chrome-yellow beak   |
| Supraorbital Ridge | Dark amber / burnt umber brow line         | Crisp white cowl with yellow shadow   |
| Eyes               | Rich amber-gold iris, black pupil          | Pale lemon-yellow iris, black pupil   |
| Fuselage Keel      | Deep bronze-umber (#3e2723), satin finish  | Dark obsidian-brown (#1c1917), matte  |
| Cervical Hackles   | Shimmering tawny-gold dry-brushed streaks  | Pure snow-white transitional collar   |
| Wing Spars & Ribs  | Exposed 3K satin-finish carbon fiber weave | Exposed 3K satin-finish carbon fiber  |
| Wing Membrane Skin | Dark bronze-brown translucent Icarex (#33) | Midnight smoke/slate translucent (#45)|
| Primary Slots      | Matte black tips with pale rachis shafts   | Matte charcoal with white highlights  |
| Tail Fan           | Deep umber with pale grey terminal bar     | Immaculate solid snow-white (#ffffff) |
| Landing Talons     | Golden-yellow legs, gloss black claws      | Bright chrome-yellow legs & talons    |
+==================================================================================================+
```

### Painting & Skinning Guidelines for Students
1.  **Mass Control First:** Heavy paints add dead weight! Use lightweight acrylic hobby paints (e.g., Tamiya or Vallejo) thinned $1:1$ with isopropyl alcohol and applied via airbrush. Total paint mass on the fuselage nacelle must not exceed $12.0\text{ g}$.
2.  **Translucent Membrane Shading:** Avoid painting the flexible Icarex wing membrane with opaque paints, which will flake during cyclic bending. Instead, use waterproof alcohol-based markers (Copic / Prismacolor) to tint feather patterns and coverts directly into the ripstop weave.
3.  **Feather Rachis Highlights:** Use a fine-tip white or silver paint pen to draw subtle feather shafts (rachis lines) along the center of each primary finger and tail retrix. This adds museum-grade biomimetic realism at negligible weight ($< 0.5\text{ g}$).

---

## 7. Undergraduate Model-Maker Fabrication & Assembly Guide

```
  FABRICATION PROCESS WORKFLOW:

  +-----------------------------------------------------------------------------------+
  | 1. SPINE & CHASSIS BENCH:                                                         |
  |    Cut 15x15mm CFRP square boom (580mm length). Drill bulkhead indexing holes.    |
  |    Bond CNC aluminum motor bulkheads at X = 35mm using high-strength DP420 epoxy.  |
  +-----------------------------------------------------------------------------------+
                                            |
                                            v
  +-----------------------------------------------------------------------------------+
  | 2. POWERTRAIN INSTALLATION:                                                       |
  |    Mount dual 2830 1000KV outrunners & 24:1 spur reduction gearboxes.             |
  |    Install MR684ZZ flapping hinge cleats at X = 45mm, Y = +/-45mm. Check lash.   |
  +-----------------------------------------------------------------------------------+
                                            |
                                            v
  +-----------------------------------------------------------------------------------+
  | 3. AEROELASTIC WING FABRICATION:                                                  |
  |    Assemble 8mm -> 6mm stepped carbon spars. Bond 6x diagonal battens (38 deg).   |
  |    Tension & bond Icarex 31g/m² skin. Slot & mount P6-P10 carbon finger tips.     |
  +-----------------------------------------------------------------------------------+
                                            |
                                            v
  +-----------------------------------------------------------------------------------+
  | 4. 2-DOF RAPTOR TAIL & AVIONICS:                                                  |
  |    Assemble universal joint gimbal at X = 580mm. Fan out 12x 1.0mm carbon ribs.  |
  |    Install dual 9g metal-gear servos at X = 530mm. Route M2 titanium pushrods.    |
  +-----------------------------------------------------------------------------------+
                                            |
                                            v
  +-----------------------------------------------------------------------------------+
  | 5. BIOMIMETIC FAIRINGS & BALANCING:                                               |
  |    3D-print LW-PLA head canopy and lower pectoral keel nacelle.                   |
  |    Seat 3S 1300mAh LiPo in ventral tray. VERIFY BALANCE: X_CoM = 87mm, Z = +11.5mm |
  +-----------------------------------------------------------------------------------+
```

### 7.1 Material Selection & Sizing Matrix

| Component | Material Specification | Sizing / Thickness | Target Mass | Fabrication Method |
|---|---|---|:---:|---|
| **Central Spine** | 3K Carbon Fiber Square Boom | $15 \times 15 \times 1.0\text{ mm}$ | $95.0\text{ g}$ | Diamond abrasive cut, drilled jig |
| **Fuselage Nacelle** | Lightweight Foaming PLA (LW-PLA) | $0.4\text{ mm}$ wall, $3\%$ gyroid | $55.0\text{ g}$ | FDM 3D print ($240^\circ\text{C}$, $0.55$ flow) |
| **Leading Edge Spars** | High-Modulus Carbon Tubes | $8.0\text{ mm} \to 6.0\text{ mm}$ | $52.0\text{ g}$ | Stepped ferrule joint, bonded |
| **Chord Battens** | Solid CFRP Pultruded Rods | $1.5\text{ mm}$ diameter | $30.0\text{ g}$ | Precision sheared, heat-shrink clipped |
| **Wing Skin** | Icarex 31 Ripstop Polyester | $31\text{ g/m}^2$ | $28.0\text{ g}$ | Hot-wire template cut, silicone bond |
| **Flapping Cleats** | 7075-T6 Aluminum / Delrin POM | $2.5\text{ mm}$ plate + MR684ZZ | $30.0\text{ g}$ | CNC milled or waterjet cut |
| **Empennage Frame** | Pultruded Carbon Rods + Film | $1.0\text{ mm}$ rods + Mylar | $35.0\text{ g}$ | Radial fan jig, cyanoacrylate bond |
| **Tail Servos & Horns** | Emax ES08MDII Digital Metal | Metal gear, M2 ball links | $32.0\text{ g}$ | Bolted to spine servo mount |
| **Motors & Gearboxes** | 2830 1000KV + 24:1 Spur Gears | POM pinion, 7075 spur | $220.0\text{ g}$ | Assembled on CNC bulkhead |
| **LiPo Battery** | 3S 1300mAh 45C LiPo Pack | $75 \times 35 \times 24\text{ mm}$ | $145.0\text{ g}$ | Secured via Velcro strap in keel |
| **Flight Avionics** | STM32H7 + ESCs + Pitot + IMU | Micro PCB stack | $96.0\text{ g}$ | Vibration-damped silicone grommets |
| **Design Margin** | Structural Contingency | - | $48.0\text{ g}$ | Buffer for CAD/wiring iteration |
| **TOTAL TARGET** | **Fully Clad Robotic Ornithopter** | **$b = 1.50\text{ m}, L = 0.915\text{ m}$** | **$950.0\text{ g}$** | **All-Up Flight Weight** |

### 7.2 Pre-Flight Balance & Quality Assurance Checklist
1.  **Longitudinal CG Balancing ($X_{CoM}$):**
    Place the assembled ornithopter onto balance knife-edges positioned exactly $87.0\text{ mm}$ aft of the wing root leading edge ($X = 0$). The fuselage must balance level or slightly nose-down ($0^\circ\text{ to } -2^\circ$). If tail-heavy, slide the battery forward in its keel tray. Never fly if $X_{CoM} > 95\text{ mm}$ (dangerously close to neutral point $X_{np} = 114.6\text{ mm}$).
2.  **Lateral Symmetry ($Y_{CoM}$):**
    Suspend the bird by the central spine. Both wingtips must hang within $\pm 3\text{ mm}$ of identical height. Asymmetric mass distribution will cause uncommanded roll divergence during flapping.
3.  **Hinge Free-Play & Gear Mesh:**
    Inspect the dual 24:1 spur gearboxes. Gear backlash should be minimal ($0.08 - 0.12\text{ mm}$). Check that MR684ZZ ball bearings rotate smoothly without axial binding.
4.  **Membrane Pre-Tensioning:**
    Ensure the Icarex skin is taut spanwise along the leading spar with zero wrinkles. The trailing edge should show uniform billow elasticity across all 6 batten bays.
5.  **Tail Servo Deflection Calibration:**
    Using the radio transmitter, verify that full pitch stick commands $\pm 25^\circ$ tail deflection without mechanical binding or pushrod flex. Verify full rudder commands $\pm 20^\circ$ yaw cant.

---

## 8. Visual Concept Assets Index & Visual Cross-References

To support the undergraduate CAD and build phases, five high-resolution, publication-grade technical graphics have been rendered into this directory:

### 8.1 `Overall_Concept.png` (Master Concept & Industrial Design Poster)
*   **Purpose:** Comprehensive hero presentation board combining artistic aesthetics with technical specifications.
*   **Key Contents:**
    *   Dynamic 3/4 perspective hero rendering of the eagle ornithopter in soaring flight.
    *   Ghosted mechanical cutaway highlighting the central spine, twin motors, gearboxes, and battery.
    *   Comparative biological anatomy study (Golden Eagle vs. Bald Eagle).
    *   Biomimetic Translation Matrix table for student model-makers.
    *   Complete flight performance, geometric sizing, and mass budget dashboard.
    *   Colorway palette selection guide.

### 8.2 `Three_Quarter_View.png` (3D Isometric Chassis & Mechanism Cutaway)
*   **Purpose:** 3D axonometric view displaying how skeletal mechatronics integrate inside biomimetic eagle fairings.
*   **Key Contents:**
    *   Full 3D coordinate mapping ($X, Y, Z$) of the 15mm carbon spine, motor bulkheads, gearboxes, and crankpins.
    *   Translucent lofted wireframe of the eagle head canopy, supraorbital ridge, and muscular chest nacelle.
    *   3D aeroelastic wing surfaces showing chord camber billow, diagonal battens, and primary slotted fingers.
    *   Actuated 2-DOF tail gimbal and pushrods.
    *   Target Center of Mass ($\bigoplus$) station in 3D space ($X = 87\text{ mm}, Z = +11.5\text{ mm}$).

### 8.3 `Top_Concept.png` (Dorsal Planform & Biomimetic Layout)
*   **Purpose:** Orthographic plan view blueprint defining precise spanwise and chordwise dimensions.
*   **Key Contents:**
    *   Symmetrical fuselage silhouette showing head, neck cowl, motor chest, and caudal peduncle.
    *   Dual-mode wings: Starboard wing displays structural engineering blueprint (main spar, 6 battens, P6-P10 finger slots); Port wing displays biomimetic plumage topology (alula, coverts, secondaries, primary slots).
    *   Critical datum stations marked: RLE ($X=0$), Flapping Hinge ($X=45\text{ mm}$), Wing AC ($X=60\text{ mm}$), Center of Mass ($X=87\text{ mm}$), and Neutral Point ($X=114.6\text{ mm}$).
    *   Complete dimension lines for wingspan ($1500\text{ mm}$), fuselage width ($100\text{ mm}$), chords, and tail span ($380\text{ mm}$).

### 8.4 `Side_Concept.png` (Lateral Elevation Profile)
*   **Purpose:** Orthographic side view detailing longitudinal balance, vertical mass distribution, and aerodynamic angles.
*   **Key Contents:**
    *   Raptorial head profile showing hooked beak, cere, nares Pitot port, and supraorbital eye brow ridge.
    *   Muscular chest nacelle curve showing internal placement of dual motors, gearboxes, and low-slung battery.
    *   Wing root camber profile ($c = 300\text{ mm}, 6.5\%$ camber) and flapping stroke angular arc ($\Phi = 55^\circ$, $+35^\circ / -20^\circ$).
    *   Active tail pitch articulation envelope ($\pm 25^\circ$ elevator trim).
    *   Vertical CG dimension line ($Z_{CoM} = +11.5\text{ mm}$) illustrating the pendulum self-righting moment.

### 8.5 `Front_Concept.png` (Frontal Elevation View)
*   **Purpose:** Orthographic head-on view defining flapping kinematics, dihedral, and frontal aerodynamic styling.
*   **Key Contents:**
    *   Aggressive front view of the eagle face, binocular eye brow cowl, and hooked bill tip.
    *   Frontal cross-section of the muscular pectoral keel ($w_f = 100\text{ mm}$).
    *   Flapping stroke kinematic envelope (peak upstroke at $+35^\circ$, peak downstroke at $-20^\circ$, cruise dihedral at $+4^\circ$).
    *   Motor centerlines ($Y = \pm 30\text{ mm}$) and flapping hinge cleats ($Y = \pm 45\text{ mm}$).
    *   Multi-tier vertical stagger of the slotted primary feathers at the wingtips.

---

## 9. Conclusion & Transition to Week 2 CAD Modeling

This Biomimetic Industrial Design document and its associated concept graphics establish the visual DNA, physical dimensions, and packaging boundaries for the entire project. In **Week 2**, these 2D/3D visual specifications will directly drive the parametric CAD modeling workflow in **Autodesk Fusion 360**:
1.  The fuselage profiles and lofting stations defined herein will be lofted into solid bodies and hollowed into $0.8\text{ mm}$ printable shells.
2.  The wing spar sweep, root cleats, and batten angles will be modeled with exact tolerance fits for carbon tubes and CNC brackets.
3.  The 2-DOF tail gimbal and pushrods will be constrained with kinematic joints.
4.  Mass properties will be extracted directly from Fusion 360 to verify that the virtual model matches our $950\text{ g}$ mass budget and $X_{CoM} = 87\text{ mm}$ balance station prior to URDF export for Gazebo physics simulation.
