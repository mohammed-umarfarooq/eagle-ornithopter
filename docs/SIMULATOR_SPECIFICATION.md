# Aquila Orni-2 — Simulator Physics & Control Specification

> **Canonical Reference:** All numbers below derive from [`Eagle_Ornithopter_Week1/04_Engineering_Specifications/generate_all_spreadsheets.py`](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/04_Engineering_Specifications/generate_all_spreadsheets.py), [`Eagle_Ornithopter_Week1/07_Project_Validation/INDEPENDENT_CALCULATION_AUDIT_REPORT.md`](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/07_Project_Validation/INDEPENDENT_CALCULATION_AUDIT_REPORT.md), [`Eagle_Ornithopter_Week1/04_Engineering_Specifications/MECHANISM_ANALYSIS.md`](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/04_Engineering_Specifications/MECHANISM_ANALYSIS.md), and [`Eagle_Ornithopter_Week1/05_Research_Library/SCIENTIFIC_LITERATURE_INVESTIGATION.md`](file:///c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/05_Research_Library/SCIENTIFIC_LITERATURE_INVESTIGATION.md).

---

## 1. Audited Airframe, Mass & Balance Constants

- **All-Up Weight (AUW):** `0.950 kg` (`950.0 g ± 10.8 g`, $W = 9.3163\text{ N}$). Optional `3S 2200 mAh` pack config adds `+45.0 g` (`0.995 kg`).
- **Coordinate Datum:** Origin `(0, 0, 0)` at Wing Root Leading Edge (RLE) on fuselage centerline (`+X` aft, `+Y` starboard, `+Z` down in NED engineering docs; converted cleanly to MuJoCo/Three.js frames).
- **Center of Mass (CoM):** `X_CoM = +87.00 mm` (`36.25% MAC`), `Y_CoM = 0.00 mm`, `Z_CoM = +11.50 mm` below hinge plane.
  - **Live CG Trim:** Sliding battery rail (`BAT-01`, `145 g`) shifts `X` over `±25.0 mm` dynamically in-sim.
  - **Pendulum Restoring Stiffness:** $-M g Z_{CoM} = -0.1072\text{ N}\cdot\text{m/rad}$.
- **Static Stability:** Neutral point `X_np = +114.60 mm` (`47.75% MAC`), Static Margin **`SM = +11.50% MAC` (`+27.60 mm`)**.
- **Wing Planform:**
  - Wingspan `b = 1.500 m` (`w_f = 0.100 m` centerbody + `2 × 0.700 m` moving wings).
  - `c_root = 0.300 m`, `c_tip = 0.160 m`, Taper $\lambda = 0.5333$, Exact $\bar{c} = 0.2371\text{ m}$.
  - Geometric area `S_geom = 0.3520 m²` (exposed `0.3220 m²`), `AR = 6.392`, `W/S = 26.47 N/m²`.
  - **Hinge Alignment:** Positioned at `X = +45.0 mm, Y = ±50.0 mm, Z = 0.0 mm` with `+5.0°` forward cant and `+2.5°` dihedral bias (`+30.0°` top to `-25.0°` bottom).

---

## 2. Electromechanical Powertrain & 4-Bar Linkage

1. **Battery (`3S 1300 mAh 75C` default / `3S 2200 mAh 45C` optional):**
   - Open-circuit voltage curve $V_{oc}(\text{SoC})$ from `12.6 V` (100%) → `11.1 V` (nominal) → `9.9 V` (cutoff), internal resistance $R_{int} = 0.018\ \Omega$, bus sag $V_{bus} = V_{oc} - I_{total} R_{int}$.
2. **Dual Independent BLDC Motors (`2× Sunnysky X2830-1000KV`):**
   - $K_v = 1000\text{ RPM/V}$, $R_m = 0.085\ \Omega$, $I_0 = 0.60\text{ A}$, $180\text{ W}$ continuous.
   - Dynamic current $I = (V_{cmd} - K_e \omega_m) / R_m$, motor torque $\tau_m = K_t (I - I_0)$ driving motor+gear inertia against reflected aerodynamic & flapping inertial torque ($\tau_{load} = (\tau_{aero} + I_{wing}\ddot{\phi}) / (i \cdot \eta_{gb})$).
3. **Dual `24:1` Two-Stage Spur Gearboxes:**
   - Stage 1 `12T` Brass → `48T` POM (`4:1`) + Stage 2 `12T` Brass → `72T` 7075-T6 (`6:1`), efficiency $\eta_{gb} = 90.2\%$.
   - Nominal cruise: `4608 RPM` motor → `192 RPM` crank (`3.20 Hz`), operational band `0–4.5 Hz`.
4. **Closed-Form Grashof 4-Bar Crank-Rocker (`L1=76.28, L2=20.78, L3=65.00, L4=45.00 mm`):**
   - Analytically solved every 500 Hz step for exact $\phi(\theta_2)$, $\dot{\phi}$, $\ddot{\phi}$, transmission angle $\mu(\theta_2) \ge 57.19^\circ$, and `55.00°` stroke arc ($\pm 27.50^\circ$).

---

## 3. Unsteady Blade-Element Aerodynamics & Environment

- **24 Spanwise Strips per Wing + 5 Tip-Slot Elements (`P6–P10`):**
  - Local relative wind $\vec{V}_{eff}$ combining 6-DOF body velocity $(u, v, w)$, body rates $(p, q, r) \times \vec{r}_i$, flapping plunge $r_i \dot{\phi}$, and wing folding sweep velocity.
  - **Aero-Eagle-6.5% Airfoil + Dynamic Camber:** `6–7.5%` positive camber on downstroke, flattening `<2%` on upstroke (`Fan & Mulleners 2024`, `Gehrke & Mulleners 2024`).
  - **Passive/Active Washout Twist:** `22–28°` spanwise washout at mid-downstroke + pilot twist bias.
  - **Unsteady Corrections (`DeLaurier 1993`):** Theodorsen deficiency $C(k)$ magnitude & phase lag, partial leading-edge suction ($\eta_s \approx 0.74$), non-circulatory apparent mass ($\frac{\pi}{4}\rho c^2 \ddot{h}$), dynamic stall / bound shear layer, Tucker slotted wingtip efficiency ($e_{eff} \approx 0.96$, `-14–18%` $C_{Di}$), and ground effect ($h < b$).
- **3-DOF Articulated Raptor Tail:**
  - `±25°` pitch (elevator), `±20°` yaw (rudder), and `280→440 mm` fan spread (`S_tail` dynamic scaling `0.045–0.092 m²`), operating in wing downwash $(1 - d\epsilon/d\alpha = 0.70)$.
- **Atmospheric & Weather Field:**
  - ISA air density $\rho(h)$, 3D steady wind + shear, **Dryden turbulence**, **orographic ridge lift**, and **3D convective thermal columns**.

---

## 4. Controllable Subsystems & Flight Modes (14+ DOFs)

| Subsystem | Controllable Channels | Range / Behavior |
| :--- | :--- | :--- |
| **Propulsion** | Master Throttle, L/R Differential Split, Crank Phase Offset, Glide-Lock | `0–100%`, split frequency/amplitude roll-yaw, `+3.5°` dihedral lock |
| **Wing Morphing** | Elbow/Wrist Fold (Tuck), Active Twist/Camber Bias, Primary Feather Splay, Alula | `0–35%` tuck (stoop/upstroke), `±15°` twist, auto/manual slat |
| **3-DOF Tail** | Tail Pitch (Elevator), Tail Yaw (Rudder), Tail Fan Spread (Airbrake/Soar) | `±25°` P, `±20°` Y, `280–440 mm` fan |
| **Body & Gear** | Live Battery CG Slider, Retractable Legs/Talons, 2-DOF Head Gimbal | `±25 mm` CG fore/aft, Gear Up/Down/Perch, Horizon-lock head |
| **Flight Modes** | `MANUAL`, `FBW_STAB`, `AUTO_SOAR`, `STOOP_PERCH` | Raw / ArduPilot PID / Thermal circling / `50°` flare perching |
| **Hardware Input** | Keyboard, Dual Virtual RC Sticks, Gamepad / USB HOTAS / RC TX | Standard HTML5 Gamepad API with deadzone & expo curves |
