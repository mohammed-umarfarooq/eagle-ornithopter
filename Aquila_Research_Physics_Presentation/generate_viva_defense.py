"""
Generate Faculty_Viva_Questions.docx for Project Aquila:
Aquila_Research_Physics_Presentation/05_Viva/Faculty_Viva_Questions.docx

Comprehensive viva defense preparation guide for CS undergraduate facing faculty examiners.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE_DIR = r"C:\Users\moham\Downloads\eagle\Aquila_Research_Physics_Presentation"
OUT_DIR = os.path.join(BASE_DIR, "05_Viva")
os.makedirs(OUT_DIR, exist_ok=True)
doc_path = os.path.join(OUT_DIR, "Faculty_Viva_Questions.docx")

doc = docx.Document()

for s in doc.sections:
    s.top_margin = Inches(1.0)
    s.bottom_margin = Inches(1.0)
    s.left_margin = Inches(1.0)
    s.right_margin = Inches(1.0)

HEX_PRIMARY = RGBColor(15, 23, 42)    # #0F172A
HEX_SECONDARY = RGBColor(37, 99, 235) # #2563EB
HEX_TRAP = RGBColor(220, 38, 38)      # #DC2626
HEX_ANSWER = RGBColor(22, 101, 52)    # #166534
HEX_MATH = RGBColor(30, 58, 138)      # #1E3A8A
HEX_AVOID = RGBColor(153, 27, 27)     # #991B1B

def set_cell_shading(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)

# Title Block
title_p = doc.add_paragraph()
r = title_p.add_run("PROJECT AQUILA: FACULTY VIVA DEFENSE PREPARATION MANUAL")
r.font.name = "Arial"
r.font.size = Pt(20)
r.font.bold = True
r.font.color.rgb = HEX_PRIMARY
title_p.paragraph_format.space_after = Pt(2)

sub_p = doc.add_paragraph()
r = sub_p.add_run("25 Comprehensive Examination Defense Questions, Trap Analysis, Mathematical Proofs & Model Answers")
r.font.name = "Arial"
r.font.size = Pt(11)
r.font.italic = True
r.font.color.rgb = HEX_SECONDARY
sub_p.paragraph_format.space_after = Pt(12)

# Guide Box
guide_p = doc.add_paragraph()
guide_p.paragraph_format.space_after = Pt(14)
r = guide_p.add_run(
    "HOW TO USE THIS MANUAL DURING FACULTY DEFENSE:\n"
    "Faculty examiners rarely ask questions to test pure memory; they probe the boundaries of your engineering judgment, "
    "testing whether you understand the difference between theoretical proofs, engineering assumptions, and simulation goals. "
    "Every question in this manual breaks down the Examiner's Hidden Trap, provides a Model First-Person Answer, "
    "supplies the Exact Mathematical Equation to Cite, and warns against Common Pitfalls."
)
r.font.name = "Arial"
r.font.size = Pt(9.5)
r.font.color.rgb = HEX_PRIMARY

viva_categories = [
    {
        "category": "CATEGORY 1: AERODYNAMICS & FLUID MECHANICS",
        "questions": [
            {
                "q": "Q1: Explain physically how moving a wing purely downward in the downstroke produces forward horizontal thrust.",
                "trap": "Examiner is testing if you understand relative velocity vector addition and blade element strip theory, or if you will give a hand-waving 'birds push air backward' answer.",
                "answer": "During the downstroke, any wing section at radius y has forward flight velocity V_inf and downward plunge velocity v_p = y * d(theta)/dt. The wing sees the vector difference: an effective inflow V_eff approaching from ahead and below at angle beta = arctan(v_p / V_inf). Aerodynamic lift L is perpendicular to V_eff, which tilts the entire lift vector forward. Resolving into the aircraft body frame yields forward thrust T = L * sin(beta) - D * cos(beta). Forward thrust is strictly positive whenever L/D > cot(beta). For Aquila at mid-span, L/D = 5.0 and cot(24.4°) = 2.20, mathematically guaranteeing +1.26 N of net forward thrust.",
                "equations": "T_body = L * sin(beta) - D * cos(beta) > 0  <===>  (L / D) > cot(beta) = V_inf / v_p",
                "avoid": "Never say 'the wing acts like a paddle pushing air back.' A flapping wing is not a canoe paddle; it is a lifting airfoil whose lift vector is tilted forward by plunging motion."
            },
            {
                "q": "Q2: Why did you not use a standard NACA 4-digit rigid cambered airfoil like the NACA 2412 for your wings?",
                "trap": "Examiner is testing your understanding of low Reynolds number fluid mechanics (Re = 1.4 x 10^5) versus high Reynolds number commercial aviation (Re > 10^6).",
                "answer": "At Aquila's chord Reynolds number of Re = 1.4 x 10^5, conventional rigid airfoils with thickness over 9-12% suffer from catastrophic Laminar Separation Bubbles (LSBs). The laminar boundary layer separates under adverse pressure gradients and fails to reattach smoothly, causing premature deep stall and severe profile drag. In contrast, thin cambered flexible membranes with diagonal battens maintain attached flow far more effectively at low Re. Furthermore, our flexible membrane naturally cambers on the downstroke under aerodynamic pressure and washes out (-8°) on the upstroke, passively solving the upstroke negative-lift problem without complex internal servos.",
                "equations": "Re = (rho * V_inf * c_bar) / mu = (1.225 * 8.50 * 0.240) / (1.789 x 10^-5) = 139,642 ~ 1.4 x 10^5",
                "avoid": "Do not claim rigid airfoils are 'too heavy to build.' The primary failure mode of rigid airfoils at Re = 10^5 is aerodynamic separation, not just structural weight."
            },
            {
                "q": "Q3: What is the physical basis of the Strouhal number, and why is your design tuned to St = 0.243?",
                "trap": "Examiner wants to know if St = 0.243 is an arbitrary number you picked from a textbook or if you understand the vortex wake dynamics behind it.",
                "answer": "The Strouhal number St = f * A / V_inf is the dimensionless ratio of unsteady plunging velocity to convective forward velocity. Hydrodynamically, Triantafyllou (1993) proved that when St is between 0.20 and 0.40, the spatial growth rate of counter-rotating vortex pairs shed from the trailing edge reaches maximum resonance, forming a coherent Reverse Kármán Vortex Street that ejects a high-speed downstream momentum jet. Taylor, Nudds, and Thomas (Nature 2003) empirically verified this across 42 flying and swimming species. Below 0.20, the wake produces a drag deficit; above 0.40, the vortex street becomes turbulent and chaotic. With f = 3.20 Hz, A = 0.646 m, and V = 8.50 m/s, Aquila's St = 0.243 sits right at peak propulsive efficiency (eta_p ~ 78.5%).",
                "equations": "St = (f * A) / V_inf = (3.20 * 0.646) / 8.50 = 0.243  (Optimal: 0.20 <= St <= 0.40)",
                "avoid": "Do not say '0.243 is just the standard eagle number.' Explain the fluid mechanics of the Reverse Kármán jet."
            },
            {
                "q": "Q4: If the downstroke generates 85% of your lift, what happens during the upstroke? Doesn't the upward motion slam the aircraft downward?",
                "trap": "Examiner is probing whether you have accounted for the parasitic cost of the recovery stroke or ignored half of the flapping cycle.",
                "answer": "In a completely rigid flapping wing, the upstroke plunge velocity (-v_p) tilts relative inflow downward, causing negative effective AoA and severe downward force. Project Aquila mitigates this entirely through passive aeroelastic tailoring. The ripstop membrane is anchored to the leading carbon spar but free along the trailing edge, supported by diagonal carbon battens. When the wing accelerates upward, aerodynamic pressure deflects the membrane, producing a progressive spanwise washout reaching -8° at mid-span and -12° at the tip. This aligns the chord with the downward-tilted relative airflow, feathering the wing into the relative wind. Net upstroke vertical force is nearly zero (~ -0.8 N residual), preventing the aircraft from sinking.",
                "equations": "alpha_eff_upstroke = alpha_0 - arctan(v_p / V_inf) - theta_washout ~ 0° (Feathered State)",
                "avoid": "Never say 'we just flap up faster than we flap down.' Our crank-rocker mechanism has symmetric timing (T_d = T_u = 156.25 ms); mitigation is entirely aeroelastic, not kinematic."
            },
            {
                "q": "Q5: What is a Leading-Edge Vortex (LEV) and how does Aquila maintain LEV stability without dynamic stall?",
                "trap": "Examiner is testing your knowledge of unsteady aerodynamics and dynamic lift augmentation.",
                "answer": "When an airfoil pitches or plunges dynamically past its static stall angle, boundary layer separation does not immediately cause stall. Instead, the separated shear layer rolls into a coherent Leading-Edge Vortex pinned to the suction surface. The low core pressure of this vortex creates an intense suction peak that augments lift coefficient up to C_L ~ 1.4-1.6 (Ellington 1996). However, in 2D airfoils, the LEV quickly detaches and sheds, causing dynamic stall. In Project Aquila, the swept eagle planform introduces a spanwise pressure gradient that drains excess vorticity toward the wingtip as an axial flow. This spanwise drainage stabilizes the LEV against shedding throughout the downstroke.",
                "equations": "C_L,dynamic_peak ~ 1.40 - 1.60  vs.  C_L,static_max ~ 1.10",
                "avoid": "Do not claim you modeled 3D Navier-Stokes LEV formation analytically in Week 1. Acknowledge that LEV stabilization is an established biological principle that will be simulated in Gazebo using unsteady vortex plugins."
            }
        ]
    },
    {
        "category": "CATEGORY 2: KINEMATICS, MECHANISMS & MECHATRONICS",
        "questions": [
            {
                "q": "Q6: Why did you choose a planar 4-bar crank-rocker mechanism instead of a Scotch-Yoke or direct servo actuation?",
                "trap": "Examiner is checking mechanical design rigor, part count trade-offs, and torque transmission.",
                "answer": "Direct servo actuation was rejected because commercial digital servos cannot sustain cyclic 3.20 Hz reciprocal reversals at 13.8 g tip acceleration without stripping gear trains and overheating motor H-bridges. A Scotch-Yoke mechanism was evaluated, but Scotch-Yokes suffer from high sliding friction, rapid slot wear, and side binding under aerodynamic bending moments. A planar Grashof 4-bar crank-rocker converts continuous, smooth 360° motor rotation into harmonic flapping purely through revolute pin joints supported by sealed ball bearings. It delivers high mechanical transmission efficiency (eta_gb = 90.2%), zero sliding friction, and high structural resilience against aerodynamic impact.",
                "equations": "Mechanical Efficiency: eta_linkage > 95%  |  Transmission Angle: mu_min = 57.19° > 45°",
                "avoid": "Do not say 'Scotch-Yoke was too hard to draw in CAD.' State the mechanical reasons: sliding friction, side binding, and pin wear."
            },
            {
                "q": "Q7: Prove mathematically that your 4-bar mechanism will not jam or encounter a kinematic toggle lockup.",
                "trap": "Examiner wants to hear Grashof's theorem and the transmission angle formula with your exact numbers.",
                "answer": "To prevent kinematic locking, the linkage must satisfy two criteria: Grashof's Theorem for continuous input rotation, and Alt's transmission angle criterion for force transmission. Our link lengths are: Frame L1 = 76.3 mm, Crank L2 = 20.8 mm, Coupler L3 = 65.0 mm, Rocker L4 = 45.0 mm. Shortest link s = L2 = 20.8 mm; Longest link l = L1 = 76.3 mm. Sum: s + l = 97.1 mm. Remaining links: p + q = 45.0 + 65.0 = 110.0 mm. Because 97.1 < 110.0 mm, it is a strictly certified Class I Grashof mechanism. Furthermore, the minimum transmission angle between coupler and rocker occurs at crank angle 180°: mu_min = arccos((L3² + L4² - (L1 - L2)²)/(2*L3*L4)) = arccos((4225 + 2025 - 3080.25)/5850) = 57.19°. Because 57.19° is far above the machine design safety limit of 45°, toggle lockup is physically impossible.",
                "equations": "s + l <= p + q  ===>  20.8 + 76.3 = 97.1 mm < 45.0 + 65.0 = 110.0 mm  |  mu_min = 57.19° > 45.0°",
                "avoid": "Do not mix up link designations. Know your numbers cold: 76.3, 20.8, 65.0, 45.0."
            },
            {
                "q": "Q8: Why did you choose independent dual brushless motors instead of a single motor driving both wings through a central gearbox?",
                "trap": "Examiner wants to know if dual motors add unnecessary weight or if they provide essential control authority.",
                "answer": "Single-motor ornithopters (like early ParkZone models) face a fundamental control bottleneck: because both wings are physically geared to the same crank, the aircraft cannot generate roll or yaw moments from the wings. They must rely entirely on tiny rudder/elevator tails, which suffer from control reversal in the flapping wake. To achieve roll, single-motor systems require heavy mechanical differentials or variable-stroke swashplates, which add 120-150 grams of dead weight and numerous failure points. Dual 2830 brushless outrunners decouple the wings. By varying the relative frequency or phase between the left and right wings electronically in software (STM32 microcontroller), we achieve full roll and yaw control authority with zero added mechanical parts.",
                "equations": "Roll Control Torque: M_roll_dyn = (T_left - T_right) * y_thrust + (L_left - L_right) * y_lift",
                "avoid": "Do not say 'dual motors are lighter.' Two motors weigh roughly the same as one large motor plus gearbox; the advantage is control authority and mechanical simplicity, not raw weight savings."
            },
            {
                "q": "Q9: How do you prevent gear teeth from stripping during the 13.8 g stroke reversal deceleration?",
                "trap": "Examiner is testing structural dynamic sizing and peak torque calculations.",
                "answer": "At 3.20 Hz, peak wingtip acceleration reaches 135.8 m/s² (13.8 g). The wing assembly inertia (I_wing ~ 0.0085 kg·m²) creates cyclic inertial torque reversals of T_inertial = I * alpha_max ~ 1.65 N·m. We engineered three layers of protection: First, the total wing pair mass is constrained to just 140 grams by using thin-walled carbon fiber spars and 0.75 oz membrane, keeping inertia minimal. Second, our two-stage spur gearbox uses high-modulus POM (polyoxymethylene) gears for the first stage and 7075-T6 hard-anodized aluminum for the final output stage, rated for 3.2 N·m peak impact torque (giving a 1.75 safety factor over the 1.82 N·m peak). Third, the brushless ESCs run sinusoidal FOC (Field-Oriented Control) current limiting to clamp peak electrical braking torque.",
                "equations": "T_peak = T_aero + I_wing * alpha_max = 0.556 + (0.0085 * 148.0) = 1.814 N·m < T_gear_rating (3.2 N·m)",
                "avoid": "Never say 'we will 3D print the gears from PLA.' PLA teeth will strip within 30 seconds under 1.8 N·m shock torques. Specify CNC POM / 7075-T6 aluminum."
            },
            {
                "q": "Q10: What gearbox reduction ratio did you select, and how does it match the motor KV rating to the 3.20 Hz flapping frequency?",
                "trap": "Examiner is checking powertrain matching and basic electromechanical calculation rigor.",
                "answer": "Our motor is a Sunnysky 2830 1000KV outrunner powered by a 3S LiPo battery (nominal 11.1 V). Under load, motor speed is approximately omega_mot = 11.1 V * 1000 RPM/V * 0.75 (load factor) = 8,325 RPM (138.75 rev/s). To achieve our target flapping frequency of f = 3.20 Hz (192 RPM at the crank), the required total reduction ratio is i_total = 8325 / 192 = 43:1 if direct. However, running the motor at lower throttle (~55% duty cycle via PWM) drops operating speed to 4,608 RPM, allowing a compact two-stage 24.0:1 spur reduction gearbox: Stage 1 = 4.0:1, Stage 2 = 6.0:1. This operates the motor at its peak efficiency sweet spot (~85%) while delivering 0.556 N·m average torque per wing.",
                "equations": "i_total = N_motor / N_crank = 4,608 RPM / 192 RPM = 24.0 : 1  (Two-stage: 12T/48T into 10T/60T)",
                "avoid": "Do not assume motors run at 100% KV with zero load drop. Always account for the 70-80% loaded RPM factor."
            }
        ]
    },
    {
        "category": "CATEGORY 3: STABILITY, CONTROL & MASS BUDGET",
        "questions": [
            {
                "q": "Q11: Where is your aircraft Center of Mass located, and how does your Static Margin guarantee longitudinal pitch stability?",
                "trap": "Examiner wants to see if you understand neutral points, aerodynamic centers, and the sign of C_m_alpha.",
                "answer": "Longitudinal static stability requires that the pitching moment derivative with respect to angle of attack be strictly negative: C_m_alpha < 0. For Project Aquila, with mean chord c_bar = 240 mm, the wing aerodynamic center is at 25.0% MAC (60.0 mm from MAC LE). The aircraft Neutral Point with the 2-DOF raptor tail is at 48.3% MAC (116.0 mm from MAC LE). By positioning the battery and gearboxes forward in the fuselage, the aircraft Center of Mass is located at exactly 30.0% MAC (72.0 mm from MAC LE, or 87.0 mm from root LE). This yields a positive Static Margin of: SM = (X_NP - X_CoM) / c_bar = (116 - 72) / 240 = +18.3% MAC (+44 mm). Because CoM lies well ahead of the Neutral Point, any upward gust generates an inherent nose-down restoring moment.",
                "equations": "Static Margin = (X_NP - X_CoM) / c_bar = (116.0 - 72.0) / 240.0 = +18.33% MAC  ===>  C_m_alpha < 0",
                "avoid": "Do not confuse the Aerodynamic Center of the wing alone (25%) with the Neutral Point of the complete aircraft with tail (48.3%)."
            },
            {
                "q": "Q12: How does Project Aquila achieve roll stability without ailerons or active wing morphing?",
                "trap": "Examiner is checking lateral-directional dynamics and passive stability mechanisms.",
                "answer": "We achieve roll stability through two complementary mechanisms: passive pendulum restoring torque and active differential motor control. Passively, the vehicle Center of Mass is located h = 11.5 mm BELOW the wing flapping hinge axis (z_CoM = -11.5 mm). The underslung fuselage mass acts as a physical pendulum. When the aircraft banks by angle phi, gravity creates a restoring counter-torque: M_roll = -M * g * h * sin(phi), passively damping roll wobble caused by stroke asymmetries. Actively, because the left and right wings are driven by independent brushless motors, the flight controller can command a momentary differential flapping frequency (e.g. 3.4 Hz left vs 3.0 Hz right) to generate rapid roll and yaw corrections without needing physical ailerons.",
                "equations": "M_pendulum = -M * g * h * sin(phi)  |  M_roll_active = Delta_L * y_arm + Delta_T * z_arm",
                "avoid": "Do not say 'the dihedral angle stabilizes roll.' Our baseline dihedral bias is only +3.0°; the primary passive stabilizer is the vertical pendulum mass offset."
            },
            {
                "q": "Q13: What is the aerodynamic role of the 2-DOF raptor fan tail, and how does it interact with the downstroke wake?",
                "trap": "Examiner wants to know if the tail is decorative bio-mimicry or a functional aerodynamic control surface.",
                "answer": "The 2-DOF raptor fan tail (area S_tail = 0.048 m², 13.3% of wing area) is an active control surface mounted on a universal gimbal actuated by dual 9g digital servos. It serves three critical functions: First, pitch trim: flapping wings produce cyclic pitching moments as the center of pressure moves; the tail elevator deflection (±25°) trims out cycle-averaged pitch moments. Second, yaw damping: vertical fin-less raptors rely on tail sweep and bank (±20° yaw) for directional stability. Third, perching and deep stall: EPFL's E-Flap research proved that during landing, pitching the tail up to +25° allows the vehicle to enter a stable deep-stall flare at high AoA. We account for tail immersion in the wing downstroke wake by incorporating a downwash correction factor (1 - deps/dalpha = 0.70).",
                "equations": "Tail Volume Coeff: V_h = (S_t * l_t) / (S_w * c_bar) = (0.048 * 0.480) / (0.360 * 0.240) = 0.267",
                "avoid": "Never call the tail 'cosmetic.' It provides the neutral point aft-shift (from 25% to 48.3%) that makes the entire aircraft stable."
            },
            {
                "q": "Q14: Walk me through your mass budget. What is your mass contingency margin, and what is your heaviest subsystem?",
                "trap": "Examiner is testing whether your 950-gram AUW is realistic or wishful thinking.",
                "answer": "Our total All-Up Weight is exactly 950 grams, partitioned into five audited subsystem groups: 1. Fuselage & Mechanical Powertrain: 480 g (50.5% AUW), including two 2830 motors (104 g), two 24:1 gearboxes (130 g), 4-bar titanium/CF linkages (65 g), CF fuselage frames (125 g), and bearings/hardware (56 g). 2. Wing Assembly Pair: 140 g (14.7% AUW), including Ø8x6 mm pultruded CF main spars (62 g), 0.75 oz ripstop membrane (42 g), diagonal carbon battens (22 g), and hinge clamps (14 g). 3. Flight Battery: 165 g (17.4% AUW) for a 3S 1500 mAh 75C LiPo pack. 4. Tail Assembly: 75 g (7.9% AUW) for dual metal-gear servos (20 g), gimbal mechanics (25 g), and CF tail fan (30 g). 5. Avionics & Harness: 90 g (9.5% AUW), including STM32 flight controller (18 g), dual 20A ESCs (24 g), receiver/sensors (18 g), and wiring/contingency margin (30 g). Our built-in contingency margin is 9.5% of AUW.",
                "equations": "M_total = 480g (mech) + 140g (wings) + 165g (batt) + 75g (tail) + 90g (avionics/margin) = 950 g",
                "avoid": "Do not guess mass numbers. Cite the exact breakdown down to the gram."
            },
            {
                "q": "Q15: How did you calculate flight endurance, and what happens if your electrical power estimate is off by 20%?",
                "trap": "Examiner is checking battery sizing, discharge depth, and sensitivity analysis.",
                "answer": "At cruise velocity V_inf = 8.50 m/s and total drag D = 1.863 N (L/D = 5.0), aerodynamic power required is P_aero = (D * V_inf) / eta_p = (1.863 * 8.50) / 0.785 = 20.17 Watts. Factoring in mechanical gearbox efficiency (90.2%) and motor efficiency (85.0%), electrical power draw is P_elec = 20.17 / (0.902 * 0.850) = 26.31 Watts. On a 3S 11.1 V battery, cruise current draw is I = 26.31 W / 11.1 V = 2.37 Amperes. For a 1500 mAh battery discharged to an 80% Depth-of-Discharge (DoD = 1200 mAh usable capacity), theoretical endurance is: t = (1.20 Ah / 2.37 A) * 60 min = 30.4 minutes. Applying a conservative 50% derating factor to account for climb phases, headwind, and maneuvering, our baseline flight endurance is 14.5 minutes. Even if electrical power draw increases by 20% (to 31.6 W), endurance remains over 12.0 minutes, strictly satisfying the project requirement.",
                "equations": "P_elec = 26.31 W  |  I_cruise = 2.37 A  |  Endurance = (1.2 Ah / 2.37 A) * 60 = 30.4 min (Ideal) -> 14.5 min (Derated)",
                "avoid": "Do not assume you can discharge a LiPo battery to 100%. Always cite the standard 80% Depth-of-Discharge rule to prevent cell destruction."
            }
        ]
    },
    {
        "category": "CATEGORY 4: ACADEMIC INTEGRITY, ASSUMPTIONS & SIMULATION ROADMAP",
        "questions": [
            {
                "q": "Q16: Be completely candid: what in your Week 1 report is proven physics, and what is merely an unverified engineering assumption?",
                "trap": "This is the ultimate academic integrity trap. If you claim everything is proven, you fail. Examiners want to see honesty and clear demarcation.",
                "answer": "We maintain strict academic transparency. Four core elements are ANALYTICALLY PROVEN: 1. The Class I Grashof kinematic condition (97.1 < 110.0 mm guarantees continuous crank rotation). 2. Transmission angle envelope (mu_min = 57.2° proves zero linkage jamming). 3. Geometric static pitch margin (+18.3% MAC guarantees C_m_alpha < 0). 4. Dimensionless Strouhal similitude (St = 0.243 matches empirical peak bio-efficiency). Conversely, three elements are SIMPLIFIED ASSUMPTIONS: 1. We used quasi-steady strip theory, which approximates instantaneous lift using 2D steady airfoil tables rather than solving unsteady 3D Navier-Stokes equations. 2. We assumed a constant linear tail downwash factor (1 - deps/dalpha = 0.70), ignoring turbulent vortex core impingement. 3. We assumed a constant 90.2% gearbox efficiency across all torque levels. These three assumptions cannot be proven on paper and represent the explicit validation targets for our Week 2 multi-body Gazebo simulation.",
                "equations": "Proven: Kinematics, Static Balance, Strouhal Scaling  |  Assumed: Quasi-steady strip coefficients, Downwash factor, Gearbox friction",
                "avoid": "Never pretend your analytical calculations replace simulation or wind-tunnel testing. Confidently state what is proven vs assumed."
            },
            {
                "q": "Q17: How will you model this ornithopter in Autodesk Fusion 360 in Week 2, and what exact data will you export for Gazebo?",
                "trap": "Examiner is checking the transition pipeline between CAD, mass properties, and robotic simulation.",
                "answer": "In Fusion 360, we will model the vehicle as an assembly of rigid bodies connected by mechanical joints: revolute joints at the motor shafts, crank pins, coupler pins, wing hinge axis (O4), and tail gimbal axes. Once materials are assigned (carbon composite density 1550 kg/m³, 7075-T6 aluminum 2810 kg/m³, POM 1410 kg/m³), Fusion 360 will compute the exact 3x3 rotational inertia tensor (I_xx, I_yy, I_zz, I_xy, I_xz, I_yz) and precise center of mass coordinates for every link. We will then export the complete assembly as a Unified Robot Description Format (URDF) / Simulation Description Format (SDF) file, including visual meshes, collision geometry, joint effort limits (motor torque saturation), and joint velocity limits.",
                "equations": "Outputs to Gazebo: Inertia Matrix [I_3x3], Joint Limits [Torque, Velocity], Collision Meshes",
                "avoid": "Do not say 'we will just draw a pretty 3D model.' The entire purpose of CAD in Week 2 is mass property extraction and kinematic joint definition for Gazebo."
            },
            {
                "q": "Q18: Gazebo is a rigid-body physics engine. How can it simulate an aeroelastic flexible flapping membrane?",
                "trap": "Examiner is testing your knowledge of simulation physics engines and custom plugin architecture.",
                "answer": "Standard Gazebo (ODE/Bullet/DART engines) simulates rigid multi-body dynamics, not continuum fluid-structure interaction (FSI). To simulate Project Aquila accurately without running prohibitive multi-day finite element CFD, we adopt the proven robotic methodology established by UMD (RoboRaven) and EPFL (E-Flap): we discretize each wing semi-span into 5 spanwise rigid chord strips connected by torsional spring-damper revolute joints. A custom C++ / Python Gazebo ModelPlugin computes aerodynamic forces on each strip at every 1 ms simulation step using DeLaurier strip theory. Aerodynamic lift and drag forces act on the strips, causing them to twist against the calibrated torsional springs. This reproduces the passive aeroelastic cambering and upstroke washout (-8°) in real time.",
                "equations": "Strip Aerodynamic Twist: I_strip * d²(theta)/dt² + c_damp * d(theta)/dt + k_spring * theta = M_aero(t)",
                "avoid": "Never claim 'Gazebo has built-in CFD.' Gazebo does not solve Navier-Stokes equations; it requires custom aerodynamic force plugins."
            },
            {
                "q": "Q19: How will you implement the flight control architecture in Week 3? What algorithm synchronizes the two wings?",
                "trap": "Examiner is checking software architecture, control theory, and microcontroller implementation.",
                "answer": "Our control architecture employs Central Pattern Generators (CPGs) implemented as coupled non-linear phase oscillators running on the STM32G4 microcontroller within a ROS2 environment. The CPG generates coordinated sinusoidal position setpoints for the left and right wing motor velocity loops: theta_i(t) = A_i * sin(phi_i), where d(phi_i)/dt = 2*pi*f_i + sum(k_ij * sin(phi_j - phi_i)). For steady cruising, phase coupling gains k_ij enforce zero phase lag (in-phase flapping). To execute a roll or yaw maneuver, the flight controller introduces a frequency or stroke amplitude bias between the oscillators. 14-bit magnetic angle encoders (AS5048A) on the crank shafts provide closed-loop phase feedback, guaranteeing sub-millisecond synchronization.",
                "equations": "CPG Oscillator: d(phi_i)/dt = omega_i + K_sync * sin(phi_j - phi_i - Delta_target)",
                "avoid": "Do not say 'we will just use simple PID on motor speed.' Simple independent PID will drift in phase within 5 seconds, causing asymmetric flapping. CPG phase coupling is mandatory."
            },
            {
                "q": "Q20: How does the ornithopter transition from zero airspeed at launch to cruise speed without stalling?",
                "trap": "Examiner is probing the launch flight envelope and low-speed thrust limitations.",
                "answer": "At zero forward velocity (V_inf = 0), the Strouhal number approaches infinity, and pure forward thrust is limited because relative airflow is dominated by vertical plunge. If dropped from rest, the vehicle would enter high-AoA dynamic stall. Therefore, Project Aquila is designed for an initial hand-launch assist at V_launch >= 5.0 m/s (18 km/h). Because our wing loading is conservatively sized at W/S = 25.88 N/m², stall speed in level flight is only V_stall = sqrt((2*W)/(rho*S*C_L_max)) = sqrt((2*9.32)/(1.225*0.360*1.10)) = 6.2 m/s, and dynamic flapping lift lowers this effective stall speed to 4.8 m/s. A moderate human hand launch instantly places the vehicle into its stable forward flight envelope.",
                "equations": "V_stall_static = sqrt((2 * W) / (rho * S * C_L_max)) = sqrt(18.64 / 0.4851) = 6.20 m/s",
                "avoid": "Do not claim Aquila can perform vertical VTOL takeoff from a dead stop. Acknowledge that raptor-scale ornithopters require an initial forward launch velocity."
            },
            {
                "q": "Q21: What is the Kramer effect and the Wagner effect in unsteady aerodynamics, and do they apply to Aquila?",
                "trap": "Examiner is testing advanced classical aerodynamics (Theodorsen, Wagner, Kramer).",
                "answer": "The Wagner effect describes the time lag in circulation buildup around an airfoil undergoing a step change in angle of attack: bound circulation does not instantly reach quasi-steady values because shed starting vortices induce a counter-acting downwash (reaching ~50% of steady lift initially, and taking about 4-6 chord lengths of travel to reach 90%). The Kramer effect describes the dynamic stall lift augmentation during rapid positive pitch rates (alpha_dot > 0), where flow separation is delayed to angles far exceeding static stall. In Aquila, flapping frequency f = 3.20 Hz at V = 8.5 m/s yields a reduced frequency k = omega * c / (2 * V) = 0.284. At k = 0.284, the flow is strongly unsteady. The Wagner lag slightly attenuates mid-downstroke lift, while the Kramer effect delays stall during rapid stroke acceleration.",
                "equations": "Reduced Frequency: k = (omega * c_bar) / (2 * V_inf) = (20.106 * 0.240) / 17.0 = 0.284  (k > 0.20 = Unsteady)",
                "avoid": "Do not brush off reduced frequency. If k > 0.20, unsteady effects cannot be ignored."
            },
            {
                "q": "Q22: Why did you size the aspect ratio at AR = 6.25? Why not AR = 10 for higher efficiency or AR = 4 for structural stiffness?",
                "trap": "Examiner is checking aeromechanical trade-offs between induced drag, root bending moments, and wing inertia.",
                "answer": "Aspect ratio selection is a multi-objective trade-off between induced drag, structural root bending moments, and rotational wing inertia. If AR = 10 (span b = 1.90 m for S = 0.36 m²), the wing semi-span increases, which increases root bending moment linearly and rotational inertia with the cube of span (I proportional to m * R³). Peak wingtip acceleration would exceed 25 g, necessitating heavy structural spar reinforcement that would blow our mass budget. Conversely, if AR = 4 (span b = 1.20 m), the root bending moment is low, but induced drag coefficient explodes: C_Di = C_L² / (pi * AR * e) = (0.585)² / (pi * 4 * 0.8) = 0.0340—a 56% induced drag penalty. AR = 6.25 precisely mirrors the biological Golden Eagle, providing an optimal compromise: induced drag is held to C_Di = 0.0218 while keeping wingtip acceleration within manageable structural limits (13.8 g).",
                "equations": "C_Di(AR=6.25) = 0.0218  vs.  C_Di(AR=4.0) = 0.0340  |  I_wing proportional to m * R²",
                "avoid": "Do not treat aspect ratio purely as an aerodynamic number. Always discuss the structural mass and inertia penalties of high aspect ratio wings."
            },
            {
                "q": "Q23: How will you handle motor phase alignment if one wing experiences a gust and drops behind the other?",
                "trap": "Examiner is probing fault tolerance and control loop bandwidth.",
                "answer": "Each motor shaft is equipped with an AS5048A 14-bit magnetic rotary encoder sampling at 1 kHz, providing absolute crank position feedback with 0.022° resolution. The flight controller runs a dual-layer control loop: an inner Field-Oriented Control (FOC) current/velocity loop updating at 20 kHz, and an outer phase-locked loop (PLL) updating at 1 kHz. If a wind gust induces aerodynamic drag on the left wing causing a phase lag Delta_phi > 2.0°, the PLL instantly commands a transient feedforward voltage boost to the lagging motor and slightly throttles the leading motor. Synchronization is restored within 15 to 25 milliseconds (less than one-tenth of a flapping cycle).",
                "equations": "Encoder Resolution: 360° / 2^14 = 0.0219°  |  Phase Correction Bandwidth: t_corr < 25 ms",
                "avoid": "Do not say 'the motors are strong enough that they won't lag.' In unsteady aerodynamics, gusts will always induce asymmetric torque; active software phase-locking is essential."
            },
            {
                "q": "Q24: What is the thermal envelope of your motors? Squeezing 180W peak out of a 52g motor seems aggressive.",
                "trap": "Examiner is checking thermal dissipation and continuous vs peak power ratings.",
                "answer": "Examiner is correct that 180 W continuous would overheat a 52g brushless motor. However, our power calculations distinguish between peak maneuver power and cruise power. In steady cruise at V_inf = 8.5 m/s, total electrical power draw for the ENTIRE aircraft is only 26.31 Watts, which splits to just 13.15 Watts per motor! Running 13 Watts through a 52g outrunner generates negligible heat (less than 2 Watts dissipated as thermal loss per motor at 85% efficiency). The 180 W rating is a short-duration burst limit (10-second peak) reserved for aggressive hand-launch climb-outs or high-g pitch-up perching maneuvers. During normal cruise, the motors operate at just 7.3% of their peak power rating.",
                "equations": "P_cruise_per_motor = 13.15 W  (7.3% of 180 W peak)  |  Thermal Dissipation: P_heat ~ 1.97 W",
                "avoid": "Do not claim the motor runs at 180W continuously. Distinguish clearly between cruise power (13W) and peak burst capability (180W)."
            },
            {
                "q": "Q25: If you had to redesign Project Aquila with double the budget, what single architectural feature would you change?",
                "trap": "Examiner is testing your architectural vision, understanding of system bottlenecks, and awareness of cutting-edge research.",
                "answer": "If granted higher resources, I would implement active variable wing twist using spanwise-distributed macro-fiber composite (MFC) piezoelectric actuators or tendon-actuated compliant carbon ribs, similar to the Festo SmartBird concept but without fragile mechanical gear linkages. While our current passive aeroelastic membrane with carbon battens works effectively and reliably, active twist would allow the flight computer to dynamically optimize the spanwise angle-of-attack distribution in real time for varying flight regimes—maintaining zero twist during high-speed gliding and commanding dynamic +15° to -12° active twist during maximum climb. For our current scope, however, passive aeroelasticity is the most reliable, lightweight, and buildable solution.",
                "equations": "Future Upgrade: Active Piezoelectric MFC Wing Twist vs Current Passive Aeroelastic Membrane",
                "avoid": "Do not suggest adding heavier motors or auxiliary propellers. That defeats the biomimetic mission. Propose advanced compliant aeroelastic morphing."
            }
        ]
    }
]

for cat_data in viva_categories:
    p_cat = doc.add_paragraph()
    p_cat.paragraph_format.space_before = Pt(16)
    p_cat.paragraph_format.space_after = Pt(8)
    r_cat = p_cat.add_run(cat_data["category"])
    r_cat.font.name = "Arial"
    r_cat.font.size = Pt(13)
    r_cat.font.bold = True
    r_cat.font.color.rgb = HEX_PRIMARY

    for q_item in cat_data["questions"]:
        # Question Block Table
        tbl = doc.add_table(rows=5, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False

        rows_info = [
            ("FACULTY QUESTION", q_item["q"], "0F172A", "FFFFFF", True),
            ("EXAMINER'S TRAP", q_item["trap"], "DC2626", "FEF2F2", False),
            ("MODEL ANSWER", q_item["answer"], "166534", "F0FDF4", False),
            ("EQUATIONS TO CITE", q_item["equations"], "1E3A8A", "EFF6FF", False),
            ("WHAT NOT TO SAY", q_item["avoid"], "991B1B", "FEF2F2", False)
        ]

        for r_idx, (tag, content, tag_col, cell_bg, is_q) in enumerate(rows_info):
            row = tbl.rows[r_idx]
            c0 = row.cells[0]
            c1 = row.cells[1]
            c0.width = Inches(1.8)
            c1.width = Inches(4.7)
            
            set_cell_shading(c0, "F8FAFC")
            set_cell_shading(c1, cell_bg)

            p0 = c0.paragraphs[0]
            p0.paragraph_format.space_before = Pt(3)
            p0.paragraph_format.space_after = Pt(3)
            r0 = p0.add_run(tag)
            r0.font.name = "Arial"
            r0.font.size = Pt(8.5)
            r0.font.bold = True
            r0.font.color.rgb = RGBColor.from_string(tag_col)

            p1 = c1.paragraphs[0]
            p1.paragraph_format.space_before = Pt(3)
            p1.paragraph_format.space_after = Pt(3)
            p1.paragraph_format.line_spacing = 1.15
            r1 = p1.add_run(content)
            r1.font.name = "Arial"
            r1.font.size = Pt(9 if not is_q else 9.5)
            r1.font.bold = is_q
            r1.font.color.rgb = HEX_PRIMARY

        doc.add_paragraph().paragraph_format.space_after = Pt(6)

doc.save(doc_path)
print(f"Successfully generated {doc_path}")
