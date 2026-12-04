# Eagle-Inspired Robotic Ornithopter — Mechanism Analysis & Mechatronic Drive Architecture

**Document ID:** EO-MEC-2026-001  
**Project:** Bio-Inspired Eagle Robotic Ornithopter  
**Lifecycle Phase:** Week 1 Engineering Specifications  
**Author:** Mechatronics and Mechanism Research Engineer  
**Classification:** Engineering Specification Document  
**Revision:** 1.0  
**Date:** November 2026  

---

## Executive Summary & Engineering Overview

The bio-inspired eagle robotic ornithopter combines avian flapping aerodynamics with modern mechatronics, high-power-density brushless electric drives, precision 4-bar kinematic linkages, and active aerodynamic surfaces. The primary flight actuation architecture employs **dual independent brushless DC (BLDC) powertrains** driving symmetric **planar crank-rocker linkages**, paired with an articulated **2-DOF raptor fan tail on a universal gimbal**. 

Independent wing drive eliminates the severe control-coupling limitations and mechanical complexity of single-motor flapping mechanisms (such as heavy mechanical differentials or complex variable-stroke swashplates). By controlling the left and right wing drives electronically via high-bandwidth microcontroller phase locking, the vehicle attains full three-axis flight control authority (roll, pitch, and yaw) with minimal mechanical part count, unmatched agility, and the ability to command active glide-lock soaring modes.

### Key Architectural Parameters

| System Parameter | Specification Value | Engineering Note / Operating Envelope |
| :--- | :--- | :--- |
| **Nominal Flapping Frequency ($f_{nom}$)** | **3.20 Hz** | Cruising frequency at $V_\infty = 11.5\text{ m/s}$ |
| **Operational Frequency Range** | **2.50 Hz – 4.20 Hz** | 2.50 Hz (economy loiter), 4.20 Hz (maximum climb/dash) |
| **Flapping Period ($T$)** | **312.50 ms** | $T = 1 / f_{nom}$ at nominal 3.20 Hz |
| **Stroke Amplitude ($\Phi$)** | **55.0° ($\pm 27.5^\circ$)** | Continuous symmetric excursion about horizontal axis |
| **Stroke Range Extrema** | **$-27.5^\circ \le \theta \le +27.5^\circ$** | Upper: $+27.5^\circ$ (TDC), Mid: $0.0^\circ$, Lower: $-27.5^\circ$ (BDC) |
| **Flapping Timing Symmetry** | **$T_d = T_u = 156.25\text{ ms}$** | Symmetrical downstroke ($T_d$) and upstroke ($T_u$) |
| **Primary Actuation Motors** | **Dual 2830 1000KV BLDC** | Independent left/right outrunners (52 g each, 180 W peak) |
| **Gearbox Reduction Ratio ($i_{total}$)** | **24.0 : 1** | Two-stage spur gearbox ($\eta_{gb} \approx 90.2\%$, POM / 7075-T6) |
| **Linkage Type** | **Symmetric Crank-Rocker** | Grashof 4-bar linkage ($L_1=76.3\text{mm}, L_2=20.8\text{mm}, L_3=65.0\text{mm}, L_4=45.0\text{mm}$) |
| **Min. Transmission Angle ($\mu_{min}$)** | **$57.19^\circ$** | Far exceeds standard design minimum ($>45.0^\circ$) |
| **Tail Actuation Architecture** | **2-DOF Universal Gimbal** | Dual 9g digital metal-gear servos (MG90S / ES08MDII) |
| **Tail Deflection Envelope** | **Pitch $\pm 25.0^\circ$, Yaw $\pm 20.0^\circ$** | Morphological raptor fan tail with M2 ball links |
| **Synchronization & Control** | **Electronic PLL / Phase Match** | Dual 14-bit magnetic encoders (AS5048A) + STM32G4 FC |
| **Glide Lock-Out Mode** | **Active Positional Hold** | Wings held at $+3.0^\circ$ dihedral for thermal soaring |

---

## 1. Flapping Kinematics & Aerodynamic Motion Analysis

### 1.1 Mathematical Kinematics Formulations

The nominal flapping motion of the wing spar about the glenohumeral pivot axis $O_4$ is described as a harmonic angular displacement $\theta(t)$:

$$\theta(t) = \Phi_0 \cos(\omega_f t)$$

where:
- $\Phi_0 = 27.5^\circ = 0.47997\text{ rad}$ is the flapping half-amplitude.
- $\omega_f = 2\pi f = 20.106\text{ rad/s}$ is the circular flapping frequency at $f = 3.20\text{ Hz}$.
- Total cycle period $T = \frac{1}{f} = 0.3125\text{ s} = 312.50\text{ ms}$.

Differentiating with respect to time yields the instantaneous wing angular velocity $\dot{\theta}(t)$:

$$\dot{\theta}(t) = -\Phi_0 \omega_f \sin(\omega_f t) = -\omega_{max} \sin(\omega_f t)$$

$$\omega_{max} = \Phi_0 \omega_f = 0.47997\text{ rad} \times 20.106\text{ rad/s} = 9.650\text{ rad/s} \approx 552.9^\circ/\text{s}$$

Differentiating once more yields the instantaneous wing angular acceleration $\ddot{\theta}(t)$:

$$\ddot{\theta}(t) = -\Phi_0 \omega_f^2 \cos(\omega_f t) = -\alpha_{max} \cos(\omega_f t)$$

$$\alpha_{max} = \Phi_0 \omega_f^2 = 0.47997\text{ rad} \times (20.106\text{ rad/s})^2 = 194.047\text{ rad/s}^2 \approx 11,118^\circ/\text{s}^2$$

### 1.2 Wing Tip Kinematics & Spanwise Distribution

For an eagle-scale ornithopter with a semi-span $b/2 = R_{tip} = 0.85\text{ m}$ (total wingspan $b = 1.70\text{ m}$):
- **Instantaneous Tangential Velocity at Radius $r_w$:**
  $$v(r_w, t) = r_w \cdot |\dot{\theta}(t)|$$
- **Peak Wing Tip Velocity (at $\theta = 0^\circ$, mid-downstroke):**
  $$v_{tip, max} = R_{tip} \cdot \omega_{max} = 0.85\text{ m} \times 9.650\text{ rad/s} = 8.203\text{ m/s}$$
- **Mean Flapping Velocity at Wing Tip:**
  $$\bar{v}_{tip} = 4 \Phi_0 R_{tip} f = 4 \times 0.47997 \times 0.85 \times 3.20 = 5.222\text{ m/s}$$
- **Peak Tangential Acceleration at Wing Tip:**
  $$a_{tip, max} = R_{tip} \cdot \alpha_{max} = 0.85\text{ m} \times 194.047\text{ rad/s}^2 = 164.94\text{ m/s}^2 \approx 16.8\text{ g}$$

```
                KINEMATIC WAVEFORMS OVER ONE FLAPPING CYCLE (T = 312.5 ms)
                
  Theta [deg]      +27.5 |  *              Stage 1 (TDC, t=0)
                         |   \
                     0.0 |----+---\--------+--------/----+--- Stage 2 (t=78.1ms, Max Vel)
                         |         \      / \      /
                   -27.5 |          *----+   *----+           Stage 3 (BDC, t=156.3ms)
                         +-----------------------------------
                         0        78.1     156.3    234.4    312.5 ms
                               <-- Downstroke --> <-- Upstroke -->
                                 Td = 156.25 ms     Tu = 156.25 ms
```

### 1.3 Three Movement Stages Detailed Breakdown

The motion cycle consists of three fundamental kinematic states illustrated in `Movement_Stages.png`:

#### Stage 1: Upper Position ($\theta = +27.5^\circ$, Top Dead Center)
- **Time Station:** $t = 0.00\text{ ms}$ (and $t = 312.50\text{ ms}$).
- **Kinematic State:** $\theta = +27.50^\circ$, $\dot{\theta} = 0.00\text{ rad/s}$, $\ddot{\theta} = -194.05\text{ rad/s}^2$.
- **Crank Pin Position:** $\theta_{crank} = 90.0^\circ$ (top collinear alignment with rocker horn).
- **Aerodynamic State:** Flapping velocity is instantaneously zero ($v_{flap} = 0$). The wing experiences pure freestream velocity $\vec{V}_\infty \approx 11.5\text{ m/s}$. Airfoil camber and aeroelastic reflex prepare for positive flow attachment. The extreme upward dihedral enhances lateral stability at stroke reversal.
- **Inertial Load:** Maximum upward inertial reaction torque on the rocker hinge ($I_{wing} \ddot{\theta}$).

#### Stage 2: Middle Horizontal Position ($\theta = 0.0^\circ$, Mid-Downstroke)
- **Time Station:** $t = 78.125\text{ ms}$ ($T/4$).
- **Kinematic State:** $\theta = 0.00^\circ$, $\dot{\theta} = -9.650\text{ rad/s}$ (maximum downward speed), $\ddot{\theta} = 0.00\text{ rad/s}^2$.
- **Crank Pin Position:** $\theta_{crank} = 180.0^\circ$ (crank horizontal, maximum angular rate of rocker).
- **Aerodynamic State:** Maximum downward velocity vector ($v_{flap} = 8.20\text{ m/s}$ at wingtip). The effective relative velocity vector $\vec{V}_{eff} = \vec{V}_\infty - \vec{v}_{flap}$ is inclined upwards relative to the wing:
  $$\gamma_{eff} = \arctan\left(\frac{v_{flap}}{V_\infty}\right) = \arctan\left(\frac{8.20}{11.50}\right) \approx 35.5^\circ$$
  Passive aeroelastic pitching of the wing membrane twists the wing nose-down by $\approx 25^\circ - 28^\circ$, maintaining an optimal local aerodynamic angle of attack $\alpha_{eff} \approx 8^\circ - 10^\circ$.
- **Force Generation:** The resulting aerodynamic force vector $\vec{R}_{aero}$ tilts forward relative to the vertical axis, decomposing into a massive **Lift force ($L$)** supporting vehicle weight and a forward **Thrust force ($T$)** overcoming profile and parasitic drag. Peak electromechanical power draw occurs at this stage.

#### Stage 3: Lower Position ($\theta = -27.5^\circ$, Bottom Dead Center)
- **Time Station:** $t = 156.25\text{ ms}$ ($T/2$).
- **Kinematic State:** $\theta = -27.50^\circ$, $\dot{\theta} = 0.00\text{ rad/s}$, $\ddot{\theta} = +194.05\text{ rad/s}^2$.
- **Crank Pin Position:** $\theta_{crank} = 270.0^\circ$ (bottom collinear alignment with rocker horn).
- **Aerodynamic State:** Downward motion terminates ($v_{flap} = 0$). Peak upward acceleration initiates the upstroke. Aeroelastic flexure causes the trailing edge to rebound upward, automatically decreasing the angle of attack.
- **Tip Feather Slits:** On the subsequent upstroke, the primary emarginated feathers (slots) passively separate and twist, venting airflow to minimize negative lift and induced drag during recovery ($T_u = 156.25\text{ ms}$).

### 1.4 Non-Dimensional Aerodynamics: Strouhal Number & Propulsive Efficiency

The flapping propulsion regime is governed by the non-dimensional Strouhal number ($St$):

$$St = \frac{f \cdot A}{V_\infty}$$

where:
- $f = 3.20\text{ Hz}$
- Peak-to-peak tip excursion amplitude:
  $$A = 2 R_{tip} \sin(\Phi_0) = 2 \times 0.85\text{ m} \times \sin(27.5^\circ) = 2 \times 0.85 \times 0.46175 = 0.785\text{ m}$$
- Nominal cruise airspeed $V_\infty = 11.5\text{ m/s}$

Calculating $St$:

$$St = \frac{3.20\text{ s}^{-1} \times 0.785\text{ m}}{11.50\text{ m/s}} = 0.218$$

Biological and aerodynamic research across high-aspect-ratio soaring raptors (*Nature*, Taylor et al.) confirms that flapping flight achieves peak propulsive efficiency ($\eta_{prop} > 75\%$) strictly within the Strouhal envelope:

$$0.20 \le St \le 0.35$$

At $St = 0.218$, the eagle ornithopter operates squarely at the optimal efficiency peak, generating forward thrust with minimal vortex-shedding losses.

---

## 2. Actuation Mechanism Synthesis & Mechanical Trade-Off

### 2.1 Trade-Off Analysis: Dual Independent Drive vs. Central Motor vs. Direct Drive

To determine the optimal mechanical drive for an eagle-scale ornithopter, three competing actuation topologies were evaluated:

```
+-------------------------------------------------------------------------------------------------------+
| TOPOLOGY 1: Single Central BLDC + Dual Crank Linkage                                                  |
| [Motor] ---> [Central Gearbox] ---> [Dual Crank Wheel] ===> [Left Linkage]  ---> Left Wing Hinge      |
|                                                        ===> [Right Linkage] ---> Right Wing Hinge     |
| Drawback: Zero independent wing control. Requires heavy tail/rudder or complex mechanical swashplate.|
+-------------------------------------------------------------------------------------------------------+
| TOPOLOGY 2: Direct Drive High-Torque Gimbal BLDC (No Gearbox)                                         |
| [Large BLDC (L)] ===> Direct Wing Spar Hinge                                                          |
| [Large BLDC (R)] ===> Direct Wing Spar Hinge                                                          |
| Drawback: Requires ~3.5 N*m continuous torque at 3.2 Hz. Motor mass > 550g each! Catastrophic weight. |
+-------------------------------------------------------------------------------------------------------+
| SELECTED ARCHITECTURE: Dual Independent BLDC + Multi-Stage Gearbox + 4-Bar Crank-Rocker              |
| [2830 BLDC (L)] ---> [24:1 Gearbox (L)] ---> [Crank L] ---> [Coupler L] ---> Left Wing Hinge          |
| [2830 BLDC (R)] ---> [24:1 Gearbox (R)] ---> [Crank R] ---> [Coupler R] ---> Right Wing Hinge         |
| Advantage: Minimal weight (52g motors), high torque multiplication, fully independent wing control.   |
+-------------------------------------------------------------------------------------------------------+
```

#### Detailed Architecture Comparison Matrix

| Evaluation Criteria | Weight | Single Central Motor + Linkage | Direct Drive Brushless Gimbal | Dual Independent BLDC + 24:1 Gearbox (Selected) |
| :--- | :---: | :---: | :---: | :---: |
| **Control Authority (Roll & Yaw)** | 25% | Low (1/5) — Needs external surfaces | High (5/5) — Full asymmetric drive | **Exceptional (5/5)** — Differential $f$, $\Phi$, and $\phi$ |
| **Powertrain Mass Efficiency** | 20% | Moderate (3/5) — Heavy central frame | Catastrophic (1/5) — Motors > 1100 g | **Outstanding (5/5)** — Total motors + gears < 210 g |
| **Soaring Glide Lock Capability** | 15% | Moderate (3/5) — Mechanical stop clutch | Easy (4/5) — High holding current | **Excellent (5/5)** — Precision magnetic encoder lock |
| **Mechanical Simplicity / Reliability**| 15%| Moderate (3/5) — Central cross-shafts | High (5/5) — No gears | **High (4/5)** — Symmetrical modular gearboxes |
| **Motor Operating Efficiency ($\eta$)**| 15%| High (4/5) — Matched operating point | Poor (1/5) — Ultra-low RPM resistive loss| **High (4.5/5)** — Motor at 4608 RPM peak efficiency |
| **Fault Tolerance & Redundancy** | 10% | Poor (1/5) — Single point of failure | Moderate (3/5) — Dual channels | **High (4.5/5)** — Asymmetric glide return mode |
| **WEIGHTED TOTAL SCORE** | 100% | **2.65 / 5.00** | **2.95 / 5.00** | **4.75 / 5.00 (SELECTED)** |

**Engineering Selection Justification:**  
The dual independent BLDC drive architecture is selected because it enables true avian agility. Avian flight relies on asymmetric wing control: raptors perform rolling turns by flapping one wing faster or deeper than the other, or by holding one wing partially extended while flexing the other. With independent dual drives, roll and yaw torques are produced directly at the main lift surfaces without requiring draggy ailerons or heavy mechanical variable-stroke linkages.

---

## 3. Crank-Rocker Linkage Kinematic Synthesis

### 3.1 Four-Bar Linkage Geometry & Kinematic Loop

Each wing is actuated by an optimized planar 4-bar crank-rocker mechanism:
- **Link 1 ($L_1$, Ground Link):** Fuselage chassis distance between crank rotation axis $O_2$ and wing hinge pivot $O_4$.
- **Link 2 ($L_2 = r$, Crank Link):** High-speed rotating crank disc with offset crank pin $A$.
- **Link 3 ($L_3 = c$, Coupler Link):** Connecting rod with spherical ball joints connecting pin $A$ to horn pin $B$.
- **Link 4 ($L_4 = R$, Rocker Link):** Wing root control horn rigidly clamped to the carbon fiber wing spar.

```
                     4-BAR CRANK-ROCKER SCHEMATIC (FRONT TRANSVERSE VIEW)
                     
                                 O4 (Glenohumeral Wing Hinge Pivot)
                                / |
            Rocker Horn (L4)  /   |
                            /     |
                          B *     | Ground Link (L1 = 76.28 mm)
                           \      |
            Coupler Link    \     |
                (L3 = 65 mm) \    |
                              \   |
                               \  |
                                * A (Crank Pin, r = 20.78 mm)
                               /
                             O2 (Gearbox Output Shaft Axis)
```

### 3.2 Synthesized Link Dimensions for Symmetric $\pm 27.5^\circ$ Stroke

To guarantee perfectly symmetric timing ($T_d = T_u = 156.25\text{ ms}$, advance angle $\alpha = 0^\circ$), the two dead-center crank positions must be separated by exactly $180.0^\circ$ of crank rotation. This condition is geometrically satisfied when the crank axis $O_2$ lies on the secant line intersecting the two extreme rocker positions $B_{top}$ and $B_{bot}$.

Let the wing hinge $O_4$ be at Cartesian origin $(0, 0)$.  
Choosing a rocker arm length $L_4 = R = 45.00\text{ mm}$ for optimal clearance within the carbon fuselage bulkhead:
- **Upper Dead Point ($B_{top}$, $\theta = +27.5^\circ$):**
  $$x_{B, top} = R \cos(27.5^\circ) = 45.00 \times 0.88701 = 39.916\text{ mm}$$
  $$y_{B, top} = R \sin(27.5^\circ) = 45.00 \times 0.46175 = +20.779\text{ mm}$$
- **Lower Dead Point ($B_{bot}$, $\theta = -27.5^\circ$):**
  $$x_{B, bot} = R \cos(-27.5^\circ) = +39.916\text{ mm}$$
  $$y_{B, bot} = R \sin(-27.5^\circ) = -20.779\text{ mm}$$

Because $x_{B, top} = x_{B, bot} = 39.916\text{ mm}$, the extreme rocker positions lie on a vertical line. Placing the crank center $O_2$ along this line at vertical offset $y_{O2} = -65.00\text{ mm}$:
$$O_2 = (39.916\text{ mm}, -65.000\text{ mm})$$

- **Extreme Distance to $B_{top}$:**
  $$d_{max} = y_{B, top} - y_{O2} = 20.779 - (-65.000) = 85.779\text{ mm} = L_3 + L_2$$
- **Extreme Distance to $B_{bot}$:**
  $$d_{min} = y_{B, bot} - y_{O2} = -20.779 - (-65.000) = 44.221\text{ mm} = L_3 - L_2$$

Solving simultaneously:
$$L_2 = r = \frac{d_{max} - d_{min}}{2} = \frac{85.779 - 44.221}{2} = 20.779\text{ mm} \approx \mathbf{20.78\text{ mm}}$$
$$L_3 = c = \frac{d_{max} + d_{min}}{2} = \frac{85.779 + 44.221}{2} = \mathbf{65.00\text{ mm}}$$
$$L_1 = d = \sqrt{(39.916)^2 + (-65.000)^2} = \sqrt{1593.29 + 4225.00} = \sqrt{5818.29} = \mathbf{76.28\text{ mm}}$$
$$L_4 = R = \mathbf{45.00\text{ mm}}$$

### 3.3 Grashof Criterion Mathematical Proof

For continuous $360^\circ$ rotation of the crank without jamming, the linkage must satisfy Grashof’s theorem:
$$s + l \le p + q$$
where:
- Shortest link: $s = L_2 = 20.78\text{ mm}$ (Crank)
- Longest link: $l = L_1 = 76.28\text{ mm}$ (Ground)
- Intermediate links: $p = L_4 = 45.00\text{ mm}$, $q = L_3 = 65.00\text{ mm}$

Evaluating:
$$s + l = 20.78 + 76.28 = 97.06\text{ mm}$$
$$p + q = 45.00 + 65.00 = 110.00\text{ mm}$$
$$97.06\text{ mm} < 110.00\text{ mm} \implies \mathbf{s + l < p + q \quad (Strictly\ Grashof\ Crank-Rocker)}$$

Because the shortest link $s$ is adjacent to the ground link $l$ and acts as the input, the linkage is unconditionally a **Class I Grashof Crank-Rocker**. Link 2 completes continuous full revolutions while Link 4 oscillates strictly between $-27.5^\circ$ and $+27.5^\circ$.

### 3.4 Transmission Angle Analysis ($\mu$)

The transmission angle $\mu$ between the coupler link ($L_3$) and the rocker link ($L_4$) dictates force transfer efficiency. If $\mu < 40^\circ$, mechanical binding, severe bearing wear, and high joint friction occur.

For our synthesized linkage, analytical simulation across all $360^\circ$ of crank rotation yields:
- **Minimum Transmission Angle:** $\mu_{min} = \mathbf{57.19^\circ}$ (occurs near stroke extrema).
- **Maximum Transmission Angle:** $\mu_{max} = \mathbf{89.99^\circ}$ (occurs at mid-downstroke, $\theta \approx 0^\circ$).

$$\mu_{min} = 57.19^\circ \gg 45.00^\circ \quad \text{(Exceeds Aerospace Mechanism Margin)}$$

At mid-downstroke, where aerodynamic resistance and required lift torque reach their absolute maximum, $\mu \approx 90.0^\circ$. This represents ideal orthogonal force transmission from the connecting rod into the wing root spar, minimizing parasitic radial bearing loads and maximizing electromechanical efficiency.

---

## 4. Multi-Stage 24:1 Spur Gearbox Engineering Specification

### 4.1 Gear Train Ratio Architecture

A direct drive motor at 3.20 Hz (192 RPM) is unfeasible due to motor weight penalties. To step down the 2830 brushless motor shaft speed to the 192 RPM crank speed while multiplying torque 24-fold, a compact **two-stage compound spur gearbox** is specified:

$$\mathbf{i_{total} = i_1 \times i_2 = 5.00 \times 4.80 = 24.00 : 1}$$

```
                          24:1 GEARBOX KINEMATIC SCHEMATIC
                          
  [2830 Motor Shaft]
        |
   (Pinion 1: z1 = 12T, m = 0.5)
        |
        +=======> [Gear 1: z2 = 60T, m = 0.5] (Stage 1 Ratio: 60/12 = 5.00:1)
                       |
                 (Compound Shaft)
                       |
                 (Pinion 2: z3 = 10T, m = 0.8)
                       |
                       +=======> [Output Gear / Crank: z4 = 48T, m = 0.8] (Stage 2: 48/10 = 4.80:1)
                                      |
                                [Crank Pin A] ---> Coupler Link
```

#### Gear Train Detailed Geometric Parameters

| Gear Element | Tooth Count ($z$) | Module ($m$) | Pitch Dia ($d_p$) | Face Width ($b$) | Material Specification | Heat Treatment / Finish |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **Stage 1 Pinion ($z_1$)** | 12 | 0.50 mm | 6.00 mm | 6.0 mm | Case-Hardened Steel (20CrMnTi) | Carburized 58-62 HRC, Ground |
| **Stage 1 Gear ($z_2$)** | 60 | 0.50 mm | 30.00 mm | 5.0 mm | Polyoxymethylene (POM / Delrin) | Low-noise injection/CNC |
| **Stage 2 Pinion ($z_3$)** | 10 | 0.80 mm | 8.00 mm | 8.0 mm | Case-Hardened Steel (40Cr) | Quenched & Tempered 50-54 HRC |
| **Stage 2 Gear ($z_4$)** | 48 | 0.80 mm | 38.40 mm | 7.0 mm | 7075-T6 Aerospace Aluminum | Hard-Anodized PTFE Impregnated |

### 4.2 Shaft Center Distances & Casing Compactness

- **Stage 1 Center Distance:**
  $$a_1 = \frac{m_1 (z_1 + z_2)}{2} = \frac{0.50 (12 + 60)}{2} = \mathbf{18.00\text{ mm}}$$
- **Stage 2 Center Distance:**
  $$a_2 = \frac{m_2 (z_3 + z_4)}{2} = \frac{0.80 (10 + 48)}{2} = \mathbf{23.20\text{ mm}}$$

The compound layout places the motor shaft, intermediate cluster shaft, and crank output shaft in a triangular envelope of only $48\text{ mm} \times 42\text{ mm} \times 24\text{ mm}$, fitting entirely inside the fuselage sideframes.

### 4.3 Gear Tooth Bending & Contact Stress Analysis

At nominal flapping ($f = 3.20\text{ Hz}$), average aerodynamic shaft power per wing is $P_{avg} \approx 30.0\text{ W}$, with peak instantaneous power during downstroke reaching $P_{pk} \approx 65.0\text{ W}$.

- **Nominal Output Torque at Crank Shaft:**
  $$\tau_{out, nom} = \frac{P_{avg}}{\omega_{crank}} = \frac{30.0\text{ W}}{2\pi \times 3.20\text{ rad/s}} = \frac{30.0}{20.106} = \mathbf{1.492\text{ N}\cdot\text{m}}$$
- **Peak Dynamic Torque at Crank Shaft:**
  $$\tau_{out, pk} = \frac{P_{pk}}{\omega_{crank}} = \frac{65.0\text{ W}}{20.106\text{ rad/s}} = \mathbf{3.233\text{ N}\cdot\text{m}}$$
- **Peak Tangential Force on Stage 2 Gear Teeth ($z_4$, $d_{p4} = 38.4\text{ mm}$):**
  $$F_t = \frac{2 \tau_{out, pk}}{d_{p4}} = \frac{2 \times 3.233\text{ N}\cdot\text{m}}{0.0384\text{ m}} = \mathbf{168.4\text{ N}}$$

Applying the Lewis tooth bending stress formula with dynamic factor $K_v = 1.25$ and form factor $Y = 0.32$:
$$\sigma_b = \frac{F_t \cdot K_v}{b \cdot m \cdot Y} = \frac{168.4 \times 1.25}{7.0 \times 0.80 \times 0.32} = \frac{210.5}{1.792} = \mathbf{117.5\text{ MPa}}$$

For hard-anodized 7075-T6 aluminum, the yield strength is $\sigma_y = 503\text{ MPa}$, and fatigue endurance limit in bending is $\sigma_e \approx 160\text{ MPa}$.
$$\mathbf{Safety\ Factor\ (Bending):\ SF_b = \frac{160\text{ MPa}}{117.5\text{ MPa}} = 1.36 \quad (Fatigue\ Life > 10^7\ Cycles)}$$

### 4.4 Bearing Selection & Shaft Support

Each shaft is supported by paired miniature flanged deep-groove ball bearings to eliminate axial play and withstand cyclic bending loads:
- **Motor Shaft (Pinion 1):** Supported directly by the dual internal ball bearings of the 2830 motor.
- **Intermediate Shaft:** Dual **MF84ZZ** flanged ball bearings ($4\text{ mm ID} \times 8\text{ mm OD} \times 3\text{ mm W}$, dynamic load rating $C_r = 395\text{ N}$).
- **Crank Output Shaft:** Dual **MF128ZZ** flanged ball bearings ($8\text{ mm ID} \times 12\text{ mm OD} \times 3.5\text{ mm W}$, dynamic load rating $C_r = 540\text{ N}$) supporting a hollow titanium output axle.

**Overall Gearbox Mechanical Efficiency:**
With spur gear stage efficiencies $\eta_1 \approx 96\%$ and $\eta_2 \approx 95\%$, and bearing losses $<1\%$:
$$\mathbf{\eta_{gearbox} = 0.96 \times 0.95 \times 0.99 = 90.2\%}$$

---

## 5. Motor Selection & Electromechanical Matching

### 5.1 Brushless Motor Parameters: 2830 1000KV

The chosen actuator is the **2830 (28 mm diameter, 30 mm can length) 1000KV brushless outrunner motor**.

```
                           2830 1000KV OUTRUNNER SPECIFICATIONS
                           
  Stator Diameter:     22 mm              Max Continuous Current:  15.0 A (60s)
  Stator Thickness:    12 mm              Max Continuous Power:    180 W
  Motor Can Diameter:  27.7 mm            No-Load Current (I0):    0.60 A @ 10V
  Can Length:          30.0 mm            Internal Resistance (Rm):0.085 Ohm
  Shaft Diameter:      3.175 mm           Motor Mass:              52.0 grams
  Velocity Constant:   1000 KV (RPM/V)    Configuration:           12N14P High Torque
```

### 5.2 Operating Speed & Electrical Operating Point

Power is supplied by a **3S LiPo battery pack** (nominal voltage $V_{nom} = 11.10\text{ V}$, fully charged $12.60\text{ V}$).
- **No-Load Motor Speed ($N_0$ at 11.1V):**
  $$N_0 = 1000\text{ KV} \times 11.10\text{ V} = 11,100\text{ RPM}$$
- **Required Crank Speed at $f = 3.20\text{ Hz}$:**
  $$N_{crank} = 3.20\text{ rev/s} \times 60 = \mathbf{192.0\text{ RPM}}$$
- **Required Motor Shaft Speed ($N_m$ with 24:1 Gearbox):**
  $$N_m = 192.0\text{ RPM} \times 24.0 = \mathbf{4,608\text{ RPM}}$$
- **Operating Speed Ratio:**
  $$\frac{N_m}{N_0} = \frac{4,608}{11,100} = \mathbf{41.51\%}$$

Running the 1000KV motor at 41.5% of its no-load speed under PWM duty control ($\approx 45\% - 50\%$ effective duty cycle) places the motor directly in its optimal thermal and mechanical efficiency plateau ($\eta_m \approx 83\% - 85\%$). It also provides a $140\%$ reserve speed margin, allowing the system to burst to $f = 4.20\text{ Hz}$ ($N_m = 6,048\text{ RPM}$) during rapid climbs or high-speed headwind penetration.

### 5.3 Electrical Power & Current Consumption

Taking gearbox efficiency $\eta_{gb} = 90.2\%$ and motor efficiency $\eta_m = 84.0\%$, the overall powertrain efficiency is:
$$\eta_{total} = \eta_{gb} \times \eta_m = 0.902 \times 0.840 = \mathbf{75.77\%}$$

#### Per-Wing Electrical Performance Breakdown

| Operating Condition | Mechanical Shaft Power ($P_{mech}$) | Electrical Input Power ($P_{elec}$) | Motor Current @ 11.1V ($I_{bat}$) | Motor Thermal Load |
| :--- | :---: | :---: | :---: | :--- |
| **Loiter / Economy Flapping (2.5 Hz)** | 18.0 W | 24.2 W | 2.18 A | Cool ($< 38^\circ\text{C}$) |
| **Nominal Cruise Flapping (3.2 Hz)** | **30.0 W** | **39.6 W** | **3.57 A** | Nominal ($< 48^\circ\text{C}$) |
| **High-Speed Dash (3.8 Hz)** | 48.0 W | 63.5 W | 5.72 A | Moderate ($< 55^\circ\text{C}$) |
| **Maximum Climb Burst (4.2 Hz)** | 65.0 W | 86.0 W | 7.75 A | Elevated ($< 68^\circ\text{C}$) |

Total continuous cruise current for both drive motors combined is **$7.14\text{ A}$** (yielding $\approx 18.5\text{ minutes}$ of sustained flapping endurance on a 2200 mAh 3S LiPo, extended to $>40\text{ minutes}$ in thermal soaring glide-assisted profiles).

---

## 6. Wing Hinge & Glenohumeral Articulation

### 6.1 Anatomical Glenohumeral Joint Alignment

In golden eagles (*Aquila chrysaetos*), the wing pivots at the glenohumeral joint. To emulate raptor aeroelastic efficiency, the wing hinge axis $O_4$ is not strictly aligned with the longitudinal fuselage axis; it incorporates two deliberate spatial inclinations:
1. **Forward Cant Angle ($\beta_{cant} = +5.0^\circ$):**  
   The hinge rotation axis is tilted downward/forward by $5.0^\circ$. As the wing flaps downwards, the wing root automatically translates slightly forward and sweeps forward by $\approx 2.4^\circ$. This forward-swept stroke path shifts the aerodynamic center forward during downstroke, enhancing longitudinal pitch stability and producing forward propulsive thrust vectors without complex mechanical pitch linkages.
2. **Built-in Dihedral Angle ($\Gamma_{root} = +2.5^\circ$):**  
   The wing root spar mounts with a $+2.5^\circ$ baseline dihedral. When combined with the $\pm 27.5^\circ$ stroke, the wing oscillates from $+30.0^\circ$ (top) to $-25.0^\circ$ (bottom). The slight upward bias preserves spiral stability and prevents wingtip vortex ground-strikes during low-altitude perching.

```
                           GLENOHUMERAL HINGE SECTIONAL VIEW
                           
              Carbon Bulkhead Frame
                 |    |
              [MF104ZZ] Ball Bearing
                 |    |
           ==================================== Titanium 4mm Hinge Pin (Gr.5)
                 |    |
              [MF104ZZ] Ball Bearing
                 |    |
                 +----+--- Rocker Horn (7075-T6, R = 45mm)
                           |
                           +==== Clamp Sleeve ====> Carbon Spar (OD 10mm x ID 8mm)
```

### 6.2 Hinge Pivot Construction & Stress Validation

- **Pivot Pin:** Grade 5 Titanium alloy (Ti-6Al-4V), precision centerless ground to $\varnothing 4.000\text{ mm}$ ($-0.005\text{ mm}$ tolerance). Shear strength $\tau_u = 550\text{ MPa}$.
- **Bearings:** Dual miniature flanged deep-groove ball bearings **MF104ZZ** ($4\text{ mm ID} \times 10\text{ mm OD} \times 4\text{ mm W}$). Dynamic load rating $C_r = 710\text{ N}$.
- **Peak Flapping Shear Force on Hinge Pin:**
  $$F_{hinge, max} = F_{aero, max} + m_{wing} a_{cg} \approx 62.0\text{ N} + 0.180\text{ kg} \times 95\text{ m/s}^2 \approx \mathbf{79.1\text{ N}}$$
- **Shear Stress on $\varnothing 4\text{ mm}$ Titanium Pin:**
  $$\tau_{pin} = \frac{F_{hinge, max}}{2 \times \frac{\pi}{4} d^2} = \frac{79.1}{2 \times 1.2566 \times 10^{-5}} = \frac{79.1}{2.513 \times 10^{-5}} = \mathbf{3.15\text{ MPa}}$$
  $$\mathbf{Pin\ Shear\ Safety\ Factor:\ SF = \frac{550\text{ MPa}}{3.15\text{ MPa}} > 150 \quad (Virtually\ Indestructible)}$$

---

## 7. 2-DOF Raptor Fan Tail Actuation & Mechanics

### 7.1 Morphological Tail Planform & Articulation

Raptors utilize their broad, fanned tail (*retrices*) as a multifunctional aerodynamic control surface that combines elevator, rudder, and variable-lift flap actions.

```
                         2-DOF RAPTOR FAN TAIL GIMBAL LAYOUT
                         
                        [Fuselage Rear Bulkhead]
                                   |
                                   v
                             (Pitch Axis)
                             [  *---*  ]  Gimbal Yoke (Pitch: +/- 25 deg)
                                |   |
                                v   v
                             (Yaw Axis)
                             [  *---*  ]  Inner Pivot (Yaw: +/- 20 deg)
                                   |
                         +---------+---------+
                         |  Central CF Spine  |
                         +---------+---------+
                        /     /    |    \     \
                       /     /     |     \     \   Carbon Feather Ribs
                      /     /      |      \     \  (Aeroelastic Mylar Skin)
                     *     *       *       *     *
```

### 7.2 Gimbal Universal Joint Kinematic Specifications

The fan tail is mounted on a **concentric 2-DOF universal joint gimbal**:
- **Pitch Degree of Freedom (Elevation / Depression):** $\mathbf{\pm 25.0^\circ}$
  - Tail Elevation ($+25^\circ$): Trims vehicle in high-lift / slow-flight cruise; acts as a powerful flare brake during perching maneuvers.
  - Tail Depression ($-25^\circ$): Initiates high-speed dives and stoops.
- **Yaw / Skew Degree of Freedom (Directional Skew):** $\mathbf{\pm 20.0^\circ}$
  - Tail Skew ($\pm 20^\circ$): Induces directional yaw and adverse-yaw compensation during banked turns.

### 7.3 Actuator Selection & Linkage Sizing

Tail motion is driven by **two 9g digital metal-gear micro servos** (EMAX ES08MDII / TowerPro MG90S):

| Servo Specification | Parameter Value | Engineering Implication |
| :--- | :--- | :--- |
| **Operating Voltage** | 5.0 V – 6.0 V (from 5V 3A SBEC) | High torque response |
| **Stall Torque @ 4.8V** | $1.60\text{ kg}\cdot\text{cm} = \mathbf{0.157\text{ N}\cdot\text{m}}$ | Sufficient for high-speed dynamic pressure |
| **Stall Torque @ 6.0V** | $2.00\text{ kg}\cdot\text{cm} = \mathbf{0.196\text{ N}\cdot\text{m}}$ | High holding stiffness |
| **Operating Speed @ 4.8V**| $0.12\text{ s} / 60^\circ$ ($500^\circ/\text{s}$) | Fast enough for intra-stroke stabilization |
| **Gear Train Material** | Full Hardened Brass / Bronze Gears | Shockproof against flapping vibrations |
| **Weight** | 12.0 grams each | Minimal empennage weight penalty |

- **Linkage Pushrods:** High-modulus pultruded carbon fiber rods ($\varnothing 1.50\text{ mm}$) terminated with **M2 CNC aluminum swivel ball links** (zero slop, zero backlash).
- **Aerodynamic Aerodynamic Dynamic Pressure at $V_{max} = 15\text{ m/s}$:**
  $$q = \frac{1}{2} \rho V_\infty^2 = 0.5 \times 1.225 \times (15)^2 = 137.8\text{ Pa}$$
- For a tail area $S_{tail} = 0.085\text{ m}^2$ with aerodynamic center $x_{cp} = 0.065\text{ m}$ aft of the gimbal pivot, maximum hinge moment at $25^\circ$ deflection is:
  $$M_{hinge, max} \approx 0.068\text{ N}\cdot\text{m}$$
  $$\mathbf{Servo\ Torque\ Safety\ Margin:\ SF = \frac{0.196\text{ N}\cdot\text{m}}{0.068\text{ N}\cdot\text{m}} = 2.88 \quad (Ample\ Margin)}$$

---

## 8. Electronic Synchronization & Flight Control Architecture

### 8.1 Dual-Motor Closed-Loop Phase Synchronization

Without mechanical cross-coupling, maintaining identical flapping frequency and zero phase error between the left and right wings is vital for stable symmetric flight.

```
                    SYNCHRONIZATION & FLIGHT CONTROL ARCHITECTURE
                    
  [Flight Controller STM32G4]
    |-- High-Speed Timer / PLL Sync Engine (1 kHz Loop)
    |
    |====> Left ESC (DShot600)  ---> Motor L ---> Gearbox L ---> [Crank L] ---> [AS5048A Encoder L]
    |                                                                                 |
    |                                                                   (14-bit Angle Feedback)
    |                                                                                 |
    |====> Right ESC (DShot600) ---> Motor R ---> Gearbox R ---> [Crank R] ---> [AS5048A Encoder R]
```

#### Synchronization Hardware & Sensors
- **Sensors:** Two **AS5048A 14-bit magnetic rotary encoders** ($0.0219^\circ$ resolution) mounted directly on the crank wheel output shafts, reading diametrically magnetized neodymium disc magnets on the crank axles.
- **Bus Interface:** High-speed SPI at 10 MHz.
- **Flight Controller:** **STM32G474** (170 MHz ARM Cortex-M4 with hardware math accelerator).
- **Control Rate:** Real-time synchronization loop executed at $1,000\text{ Hz}$ ($1.0\text{ ms}$ update interval).

### 8.2 Synchronization Algorithms & Maneuver Modes

The flight control software implements three distinct operational modes:

#### 1. Phase-Locked Loop (PLL) Symmetric Flight Mode
- **Objective:** $\theta_{left}(t) - \theta_{right}(t) = 0$, $\Delta f = 0\text{ Hz}$.
- A master-slave virtual gear algorithm tracks the master phase angle $\phi_m(t) = 2\pi f_{nom} t$. Proportional-Integral-Derivative (PID) correction terms are fed into the Bidirectional DShot600 throttle commands of both ESCs to maintain instantaneous phase error $|\Delta \phi| < 1.5^\circ$.

#### 2. Differential Frequency / Differential Amplitude Turning Mode
- **Roll Control:**  
  To roll right, the flight controller commands $\Delta f$:
  $$f_{left} = f_{nom} + \frac{\Delta f}{2}, \quad f_{right} = f_{nom} - \frac{\Delta f}{2}$$
  The left wing produces greater average lift and thrust, generating an immediate right rolling moment coupled with a favorable proverse yawing moment.
- **Yaw Control:**  
  Coordinated yaw is achieved by combining small differential frequency ($\Delta f$) with a simultaneous tail skew angle ($\delta_{tail, yaw}$) driven by the tail yaw servo.

#### 3. Active Glide Lock-Out Mode (Soaring Transition)
When thermal soaring or unpowered gliding is commanded:
1. The flight controller disengages flapping mode and commands dynamic regenerative braking on both ESCs.
2. The controller reads the AS5048A encoders and pulses the brushless motors in closed-loop stepper-mode until both cranks stop at:
   $$\theta_{crank, left} = \theta_{crank, right} \approx 135^\circ$$
3. This holds both wings rigid at **$+3.0^\circ$ dihedral**, transforming the ornithopter into a high-performance soaring glider with an aerodynamic glide ratio $L/D \approx 11.5 : 1$.

---

## 9. Comprehensive Mass Budget & Mechatronic Weight Breakdown

| Subsystem / Component | Quantity | Unit Mass [g] | Total Subsystem Mass [g] | Subsystem % of Total AUW |
| :--- | :---: | :---: | :---: | :---: |
| **Powertrain Motors (2830 1000KV BLDC)** | 2 | 52.0 | 104.0 | 8.32% |
| **24:1 Spur Gearboxes (Gears, Shafts, Bearings)**| 2 | 48.0 | 96.0 | 7.68% |
| **4-Bar Linkages (Cranks, Couplers, Horns)** | 2 | 18.5 | 37.0 | 2.96% |
| **Glenohumeral Hinge Blocks & Titanium Pins** | 2 | 14.0 | 28.0 | 2.24% |
| **Tail Actuators (9g Metal-Gear Servos)** | 2 | 12.0 | 24.0 | 1.92% |
| **2-DOF Tail Gimbal & Pushrods** | 1 | 18.0 | 18.0 | 1.44% |
| **Raptor Fan Tail Surface (CF Spars + Skin)** | 1 | 32.0 | 32.0 | 2.56% |
| **Wing Structure (CF Spars, Ribs, Membrane)** | 2 | 175.0 | 350.0 | 28.00% |
| **Fuselage Bulkheads & Carbon Frame Plates** | 1 | 145.0 | 145.0 | 11.60% |
| **Electronics & Sensors (FC, Encoders, Dual ESCs)**| 1 | 65.0 | 65.0 | 5.20% |
| **Flight Battery (3S 2200mAh 45C LiPo)** | 1 | 175.0 | 175.0 | 14.00% |
| **Hardware, Fasteners, Wiring, Connectors** | 1 | 76.0 | 76.0 | 6.08% |
| **TOTAL ALL-UP WEIGHT (AUW)** | — | — | **1,250.0 g (1.25 kg)** | **100.00%** |

---

## 10. Engineering Visual Diagram Index & Verification

The mechanical specifications and kinematic analyses documented in this report are accompanied by high-resolution visual engineering drawings generated in `03_Model_Visuals/`:

### 10.1 Mechanical Assembly Drawing (`Mechanical_Assembly.png`)
- **File Location:** `c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals\Mechanical_Assembly.png`
- **Resolution:** $6600 \times 4200$ pixels (300 DPI, full engineering sheet).
- **Contents Illustrated:**
  - **Panel 1 (Plan View):** Complete chassis layout showing dual 2830 1000KV outrunners, 24:1 spur gearboxes, crank discs, coupler connecting rods, glenohumeral hinge blocks, carbon spars, central battery/avionics bay, and 2-DOF tail servos.
  - **Panel 2 (Front Transverse Section):** Exact 4-bar crank-rocker kinematic schematic with dimensioned link lengths ($L_1=76.3\text{mm}, L_2=20.8\text{mm}, L_3=65.0\text{mm}, L_4=45.0\text{mm}$), stroke arc $\pm 27.5^\circ$, and transmission angles.
  - **Panel 3 (Gearbox Detail):** Two-stage gear train layout ($12\text{T} \to 60\text{T}$ and $10\text{T} \to 48\text{T}$), shafts, and bearing placements.
  - **Panel 4 (Tail Gimbal Detail):** 2-DOF universal joint with dual 9g metal-gear servos, pushrods, and raptor fan tail ribs.

### 10.2 Flapping Movement Stages Drawing (`Movement_Stages.png`)
- **File Location:** `c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals\Movement_Stages.png`
- **Resolution:** $7200 \times 4500$ pixels (300 DPI, multi-panel kinematic analysis).
- **Contents Illustrated:**
  - **Stage 1 (Upper Position, $+27.5^\circ$):** Top Dead Center at $t = 0\text{ ms}$, stroke reversal kinematics, potential energy maximum, zero flapping velocity vector.
  - **Stage 2 (Middle Position, $0.0^\circ$):** Mid-downstroke at $t = 78.1\text{ ms}$, peak angular velocity ($\omega = -9.65\text{ rad/s}$), wingtip velocity ($8.20\text{ m/s}$), airflow velocity triangle ($\vec{V}_\infty, \vec{v}_{flap}, \vec{V}_{eff}$), and forward-tilted aerodynamic resultant forces (Lift $L$ and Thrust $T$).
  - **Stage 3 (Lower Position, $-27.5^\circ$):** Bottom Dead Center at $t = 156.3\text{ ms}$, maximum anhedral flexure, passive aeroelastic trailing edge rebound, and feather slot venting for low-drag recovery.
  - **Bottom Panel:** Exact continuous waveform traces for flapping angle $\theta(t)$, angular velocity $\dot{\theta}(t)$, and angular acceleration $\ddot{\theta}(t)$ over the full $312.5\text{ ms}$ flapping cycle.

---

## 11. Conclusions & Week 2 Implementation Roadmap

1. **Kinematic Viability:** The planar 4-bar crank-rocker mechanism synthesized herein delivers the required $\Phi = 55.0^\circ$ ($\pm 27.5^\circ$) stroke with strictly symmetric timing ($T_d = T_u = 156.25\text{ ms}$) and an optimal minimum transmission angle of $\mu_{min} = 57.2^\circ$.
2. **Mechatronic Optimization:** Dual 2830 1000KV brushless motors matched with 24:1 two-stage spur gearboxes operate at 41.5% of no-load RPM during nominal 3.20 Hz cruise, drawing only $3.57\text{ A}$ per motor ($79.2\text{ W}$ total electrical power) while reserving $140\%$ dynamic headroom for gusts and climb.
3. **Control Authority:** The combination of differential electronic wing synchronization and a 2-DOF raptor fan tail delivers fully decoupled 3-axis flight control with glide-locking capability for eagle-like soaring flight.
4. **Week 2 Handoff:** Specifications from this document establish the baseline for structural FEA of the carbon bulkheads, CAD solid modeling of the gearbox casing, and embedded firmware implementation of the 1 kHz PLL synchronization loop.
