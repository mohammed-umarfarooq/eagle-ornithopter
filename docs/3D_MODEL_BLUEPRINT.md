# Aquila Orni-2 — Ground-Up 3D Model Blueprint (`Eagle_Aquila_Master.glb`)

> **Clean-Slate Rule:** Built 100% from scratch in **Blender 5.2 LTS** (`aquila_sim_v2/blender/build_aquila_master.py`). Zero reuse of old STL blobs, `Eagle_Ornithopter_3D_Reference.blend`, or fake AI concept art.

---

## 1. Visual Target: Real Flying Robotic Eagle
Modeled directly after real-world flying robotic raptors (**Clear Flight Solutions Robird Eagle**, **Thomas Sand Golden Eagle**, **E-Flap / GRIFFIN**, **Festo SmartBird**), faithful to your engineering station drawings ([Side_Concept.png](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/03_Model_Visuals/Side_Concept.png), [Three_Quarter_View.png](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/03_Model_Visuals/Three_Quarter_View.png), [Mechanical_Assembly.png](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/03_Model_Visuals/Mechanical_Assembly.png)) and [CONCEPT_DESIGN_NOTES.md](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/03_Model_Visuals/CONCEPT_DESIGN_NOTES.md):
- **Not** sci-fi robot armor or glowing chest reactors.
- **Not** un-subdivided spheres/cylinders.
- Looks like a real, lightweight, carbon-and-ripstop **flying robot eagle** from the outside, with an **X-Ray Glass Cutaway** toggle exposing the exact internal mechatronics working inside.

---

## 2. Exact Exterior Geometry (`X = -145 mm` Beak to `+770 mm` Tail TE)

1. **Raptor Head & Neck (`X = -145` to `0 mm`, 2-DOF neck gimbal):**
   - Subdivision-smooth anatomical eagle cranium with **25° supraorbital brow ridge** (`X = -75 mm`).
   - Sculpted **hooked beak** (`25 mm` hook drop over `35 mm`), with recessed **pitot airspeed port / FPV camera aperture in the nares** (`X = -112 mm`).
   - Recessed glossy dark sensor eyes with internal iris glint.
   - Smooth `60 mm` cervical neck collar tapering into the chest (`≥15 mm` clearance from flapping rocker horns).
2. **Pectoral Chest Nacelle & Tapered Tail Boom (`X = 0` to `+580 mm`):**
   - Lofted aerodynamic teardrop shell (`100 mm` wide × `95 mm` deep at motor/gearbox bay, tapering cleanly to `20 mm` caudal peduncle at `X = +580 mm`).
   - Split dorsal canopy hatch + ventral battery keel; supports dynamic opacity fade for **X-Ray Cutaway Mode**.
3. **Articulated Wings (`b = 1.500 m`, `c_r = 300 mm` → `c_t = 160 mm`, `+5°` cant, `+2.5°` dihedral):**
   - Curved eagle leading-edge **stepped roll-wrapped carbon D-spar** (`OD 8 mm` 0–450 mm → `6061` aluminum ferrule → `OD 6 mm` 450–700 mm).
   - `7075-T6` CNC root clevises & rocker horns + `6×` swept **`Ø1.5 mm` pultruded CFRP battens (`38°`)** + Dacron LE sleeve.
   - **Skinned `Icarex 31` Ripstop Membrane** with real `Aero-Eagle-6.5%` airfoil section + **blendshapes (shape keys)** for `6–7.5%` downstroke camber billowing & `-25°` spanwise washout twist, plus **elbow/wrist tuck** (`0–35%` fold).
   - **Alula thumb feather slat** + **5 discrete slotted emarginated primary feathers (`P6–P10`, `Y = 570–750 mm`)** with `+5 mm` vertical dihedral stagger and individual twist/splay bones.
   - Layered dorsal covert plumage shingles blending wing root into body.
4. **12-Retrix Spreading Fan Tail (`X = +580` to `+770 mm`, `S_t = 0.072 m²`):**
   - `12` radial tapered carbon quills (`Ø1.5 → 0.8 mm`) + scalloped feather blades rigged to `tail_pitch` (`±25°`), `tail_yaw` (`±20°`), and `tail_spread` (`280 → 440 mm`).
5. **Retractable Landing Gear & Talons:**
   - Ventral articulated carbon legs + 4-toe raptor claws tucked flush under the aft belly during cruise, extending & flexing for runway landing or branch perching.

---

## 3. Exact Internal Working Mechatronics (Visible in X-Ray Cutaway)

Modeled strictly to the dimensions in `Master_Dimension_Table.xlsx`:
- `FUS-01..05`: `15×15×620 mm` 3K square carbon spine + CNC carbon bulkheads & avionics tray.
- `DRV-01`: Dual `Sunnysky X2830-1000KV` outrunners (`Ø28×30 mm` at `X=+35, Y=±30, Z=+12 mm`) with spinning rotor bells.
- `DRV-02..06`: Dual `24:1` spur gearboxes (`12T` Brass `OD 7 mm` → `48T` POM `OD 25 mm` / `12T` Brass → `72T` 7075-T6 Crank `OD 37 mm`) with actual gear teeth rotating at exact ratios!
- `4-Bar Linkage`: `L2=20.78 mm` crank pins, `L3=65.00 mm` 7075-T6 con-rods, `L4=45.00 mm` rocker horns, `Ø4×28 mm` Ti-6Al-4V hinge pins at `Y = ±50 mm`.
- `ELC-01..06` & `EMP`: Sliding `3S LiPo` pack (`74×35×24 mm` at `X=+15, Z=+35 mm` on live CG rail), `STM32H7` FC (`36×36×14 mm`), `BLHeli_32` Dual ESC, `2× Emax ES08MDII` tail servos (`X=+480 mm`), `M2` titanium pushrods, and `6061-T6` 2-DOF gimbal.

---

## 4. Materials, Liveries & Visual Gate

- **Three Toggleable Liveries in Simulator:**
  1. **Golden Eagle Robot (Default):** Dark bronze-umber (`#3e2723`) feathered ripstop shading, tawny-amber head & hackles, dark hooked beak, amber eyes, pale terminal tail bar.
  2. **Bald Eagle Robot:** Obsidian-brown body/wings, snow-white head & 12-retrix tail, chrome-yellow beak & talons.
  3. **Lab Carbon Prototype / X-Ray:** Satin 3K carbon shell + translucent smoked `Icarex 31` (`3×3 mm` ripstop micro-grid) + clear glass cutaway shell.
- **Mandatory Stage 2 Gate:** Render `turnaround`, `head_closeup`, `wingtip_P6_P10`, `stroke_stages`, and `xray_cutaway` PNGs into `aquila_sim_v2/renders/` and visually verify every detail before Stage 3.
