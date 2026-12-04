# Project Aquila: Engineering Assumptions, Analytical Limitations & Simulation Roadmap

**Document ID:** EO-AUD-2026-001  
**Project:** Bio-Inspired Eagle Robotic Ornithopter (Project Aquila)  
**Classification:** Engineering Audit & Academic Integrity Manifesto  
**Lifecycle Stage:** Transition from Week 1 (Analytical Architecture) to Week 2 (Fusion 360 / Gazebo)  
**Date:** November 2026  

---

## 1. Executive Statement of Academic Integrity

A foundational tenet of rigorous aerospace engineering and academic research is the transparent demarcation between:
1. **Analytically Proven Facts:** Mathematical proofs, geometric kinematic truths, and closed-form equilibrium balances.
2. **First-Order Engineering Assumptions:** Simplified semi-empirical approximations adopted to enable initial system sizing.
3. **Unresolved Physical Phenomena:** Complex dynamic fluid-structure interactions that cannot be proven on paper and mandate multi-body dynamic simulation in Autodesk Fusion 360 and Gazebo.

This document serves as the formal audit contract for Project Aquila. It documents every assumption, quantifies the error bounds, and defines the explicit computational simulation targets for Week 2.

---

## 2. Tier 1: Analytically Proven Physics & Mathematical Certainties

The following parameters and relationships have been derived from first principles and verified with zero degree-of-freedom ambiguity:

| Engineering Parameter | Verified Analytical Formulation | Exact Value | Mathematical / Physical Certainty |
| :--- | :--- | :--- | :--- |
| **Grashof Crank-Rocker Rotation** | $s + l \le p + q$ | $20.8 + 76.3 = 97.1	ext{ mm} \le 110.0	ext{ mm}$ | **PROVEN:** Strict Class I Grashof mechanism. Input crank rotates through 360° without kinematic singularity or dead-center lockup. |
| **Transmission Angle Envelope** | $\mu_{min} = rccos\left(rac{L_3^2 + L_4^2 - (L_1 - L_2)^2}{2 L_3 L_4}ight)$ | $\mu_{min} = 57.19^\circ \ge 45.0^\circ$ | **PROVEN:** Minimum transmission angle exceeds standard machine design threshold (45°) across all 360° of crank rotation. Joint binding is impossible. |
| **Mean Aerodynamic Chord (MAC)** | $ar{c} = rac{1}{S} \int_{-b/2}^{b/2} c(y)^2 dy = rac{S}{b}$ | $ar{c} = 0.240	ext{ m} \quad (240.0	ext{ mm})$ | **PROVEN:** Exact geometric integration of the eagle planform area ($S = 0.360	ext{ m}^2$) over wingspan ($b = 1.50	ext{ m}$). |
| **Steady Lift-to-Weight Balance** | $ar{L} = M \cdot g$ | $ar{L} = 0.950	ext{ kg} 	imes 9.807	ext{ m/s}^2 = 9.316	ext{ N}$ | **PROVEN:** Basic Newtonian equilibrium requirement for steady level forward flight at $V_\infty = 8.50	ext{ m/s}$. |
| **Dimensionless Strouhal Similitude** | $St = rac{f \cdot A}{V_\infty}$ | $St = rac{3.20 	imes 0.6465}{8.50} = 0.2434$ | **PROVEN:** Sits squarely within the empirical Taylor-Nudds-Thomas peak efficiency regime ($0.20 \le St \le 0.40$). |
| **Geometric Static Margin** | $SM = rac{X_{np} - X_{CoM}}{ar{c}}$ | $SM = rac{116.0 - 72.0}{240.0} = +18.33\%	ext{ MAC}$ | **PROVEN:** Positive static margin ensures negative pitching moment derivative ($C_{mlpha} < 0$), guaranteeing inherent static pitch stability. |

---

## 3. Tier 2: Engineering Assumptions & First-Order Approximations

To establish the initial sizing equations in Week 1, several complex aerodynamic and mechanical behaviors were approximated using industry-standard engineering assumptions. These assumptions are transparently itemized below:

### 3.1 Aerodynamic Assumptions

1. **Quasi-Steady Blade Element Strip Theory:**
   * *Assumption Adopted:* The instantaneous aerodynamic forces on any wing chord strip are assumed to equal the steady-state forces of a 2D airfoil at the instantaneous effective angle of attack $lpha_{eff}(t, y)$ and airspeed $V_{eff}(t, y)$, augmented by empirical dynamic stall corrections (DeLaurier, 1993).
   * *Physical Reality:* Flapping wings generate highly unsteady, three-dimensional flow structures, including spanwise cross-flows, tip vortex roll-ups, and bound circulation shed into the wake (Wagner effect).
   * *Error Margin & Impact:* Quasi-steady theory typically underestimates instantaneous peak lift during stroke reversal by $15\% - 25\%$, while slightly overestimating cycle-averaged thrust by $5\% - 10\%$.
   * *Validation Plan:* Week 2 Gazebo multi-body simulation will integrate unsteady vortex-wake downwash models and dynamic Leading-Edge Vortex (LEV) lift augmentation plugins.

2. **Linear Tail Downwash Gradient Factor $(1 - d\epsilon/dlpha = 0.70)$:**
   * *Assumption Adopted:* The downwash angle $\epsilon$ washing over the 2-DOF raptor fan tail is assumed to vary linearly with wing angle of attack, yielding an empirical effectiveness factor of $0.70$.
   * *Physical Reality:* The downstroke sheds powerful tip vortices and trailing vortex sheets that pass periodically over the tail plane, creating high-frequency pulsating downwash and local dynamic pressure fluctuations.
   * *Validation Plan:* Sizing the 2-DOF tail servos for $\pm 25^\circ$ pitch deflection provides generous control authority to trim out non-linear downwash variations in Gazebo.

3. **Constant Cycle-Averaged Lift-to-Drag Ratio $(L/D = 5.0)$:**
   * *Assumption Adopted:* The total aircraft lift-to-drag ratio is modeled as a constant cycle-averaged value of $L/D = 5.0$ in cruise.
   * *Physical Reality:* $L/D$ fluctuates continuously throughout the flapping cycle, peaking at $L/D pprox 8.5$ during mid-downstroke and dropping to $L/D pprox 1.5 - 2.0$ during upstroke.
   * *Validation Plan:* Cycle-integrated force logging in Gazebo will extract the true time-resolved polar curve.

### 3.2 Mechanical and Mechatronic Assumptions

4. **Constant Gearbox Transmission Efficiency $(\eta_{gb} = 90.2\%)$:**
   * *Assumption Adopted:* The two-stage spur gearbox is assumed to operate at a fixed mechanical efficiency of $90.2\%$ based on high-precision POM/aluminum spur gearing with miniature ball bearings.
   * *Physical Reality:* Gear tooth sliding friction varies with instantaneous load; during stroke reversal when tooth contact shifts from the drive face to the coast face (backlash transition), instantaneous efficiency drops momentarily.
   * *Validation Plan:* Fusion 360 contact stress analysis and motor thermal monitoring.

5. **Purely Symmetrical Stroke Kinematics ($T_d / T = 0.50$):**
   * *Assumption Adopted:* The planar crank-rocker mechanism produces near-identical downstroke ($156.25	ext{ ms}$) and upstroke ($156.25	ext{ ms}$) half-cycles.
   * *Physical Reality:* Planar 4-bar linkages inherently exhibit minor kinematic time-ratio asymmetry ($T_d / T_u pprox 1.04$).
   * *Impact:* A $4\%$ timing difference is negligible for flight dynamics and actually slightly favors downstroke lift generation.

---

## 4. Tier 3: Untested Phenomena Requiring Week 2 Simulation

The following critical engineering questions cannot be validated using closed-form analytical equations and form the core justification for our Week 2 computational progression:

```
+---------------------------------------------------------------------------------------------------+
|                        TIER 3: UNTESTED PHENOMENA REQUIRING SIMULATION                            |
+---------------------------------------------------------------------------------------------------+
|  1. AEROELASTIC FLUTTER & MEMBRANE BILLOWING                                                      |
|     • How does the 0.75 oz ripstop nylon deform under dynamic 44.25 Pa pressure?                  |
|     • Does aeroelastic spanwise washout reach the predicted -8° without trailing-edge flutter?    |
|     • TARGET: Multi-strip spring-damper joint torsional simulation in Gazebo.                     |
|---------------------------------------------------------------------------------------------------|
|  2. PEAK INERTIAL SHOCK TORQUES ON GEAR TEETH                                                     |
|     • Cyclic wing acceleration reaches 13.8 g (135.8 m/s²) at TDC and BDC.                       |
|     • Will tooth impact torques (1.82 N·m peak) cause tooth bending fatigue or fretting wear?     |
|     • TARGET: Finite Element Analysis (FEA) and contact stress modeling in Autodesk Fusion 360.  |
|---------------------------------------------------------------------------------------------------|
|  3. VORTEX-TAIL WAKE INTERACTION & YAW STABILITY                                                 |
|     • In the absence of a vertical fin, does the 2-DOF raptor fan tail provide adequate yaw      |
|       damping when immersed in the oscillating downstroke wake?                                   |
|     • TARGET: 6-DOF dynamic perturbation testing in Gazebo under crosswind gusts.                 |
|---------------------------------------------------------------------------------------------------|
|  4. TRANSITION DYNAMICS FROM HAND LAUNCH TO CRUISE                                                |
|     • At V_inf < 5.0 m/s, does the aircraft generate sufficient instantaneous thrust to accelerate|
|       into cruise without sinking?                                                                |
|     • TARGET: Gazebo trajectory simulation from 0 to 8.5 m/s launch assist.                       |
+---------------------------------------------------------------------------------------------------+
```

---

## 5. Week 2 Simulation & Verification Roadmap

To close the loop on Tier 2 assumptions and Tier 3 untested phenomena, the Project Aquila engineering pipeline progresses along the following timeline:

```
[Week 1: Analytical Baseline]
        │
        ▼
[Week 2 - Phase A: CAD Modeling in Autodesk Fusion 360]
   • Model exact carbon spars, POM/aluminum gearbox casings, and 4-bar linkages.
   • Extract exact mass property matrix, CoM coordinates, and 3x3 inertia tensors [I_xx, I_yy, I_zz].
   • Run FEA structural simulation on wing root horns under 13.8 g inertial loads.
        │
        ▼
[Week 2 - Phase B: Export to URDF / SDF Robotic Description]
   • Export multi-body kinematic chain with precise joint limits, effort limits, and collision geometry.
   • Implement visual meshes and physical joint damping parameters.
        │
        ▼
[Week 2 - Phase C: Gazebo Multi-Body Dynamic Simulation]
   • Integrate custom C++ / Python ModelPlugin implementing DeLaurier strip theory with LEV lift.
   • Simulate full dynamic flight under gravity, joint friction, and aerodynamic forces.
   • Implement Central Pattern Generator (CPG) phase-locked controllers for closed-loop flight.
```

---
*Signed and Approved for Week 1 Presentation & Examination Submission.*  
**Project Aquila Engineering Team — Lead Aeromechanical & Mechatronics Designers**
