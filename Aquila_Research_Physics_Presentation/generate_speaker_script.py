"""
Generate Complete_Presentation_Script.docx for Project Aquila:
Aquila_Research_Physics_Presentation/02_Speaker_Script/Complete_Presentation_Script.docx

Tailored for a Computer Science undergraduate presenting to faculty examiners.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE_DIR = r"C:\Users\moham\Downloads\eagle\Aquila_Research_Physics_Presentation"
OUT_DIR = os.path.join(BASE_DIR, "02_Speaker_Script")
os.makedirs(OUT_DIR, exist_ok=True)
doc_path = os.path.join(OUT_DIR, "Complete_Presentation_Script.docx")

doc = docx.Document()

# Page Margins
sections = doc.sections
for s in sections:
    s.top_margin = Inches(1.0)
    s.bottom_margin = Inches(1.0)
    s.left_margin = Inches(1.0)
    s.right_margin = Inches(1.0)

# Colors
HEX_PRIMARY = RGBColor(11, 19, 37)     # Navy
HEX_SECONDARY = RGBColor(14, 116, 144) # Teal/Cyan
HEX_MUTED = RGBColor(100, 116, 139)    # Slate
HEX_EMPHASIS = RGBColor(180, 83, 9)    # Amber/Gold

def set_cell_shading(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)

# Title Block
title_p = doc.add_paragraph()
title_p.paragraph_format.space_before = Pt(0)
title_p.paragraph_format.space_after = Pt(4)
r_t = title_p.add_run("PROJECT AQUILA: PRESENTATION SPEAKING SCRIPT")
r_t.font.name = "Arial"
r_t.font.size = Pt(20)
r_t.font.bold = True
r_t.font.color.rgb = HEX_PRIMARY

sub_p = doc.add_paragraph()
sub_p.paragraph_format.space_before = Pt(0)
sub_p.paragraph_format.space_after = Pt(14)
r_sub = sub_p.add_run("A Natural, First-Person Conversational Defense Script for CS Undergraduate Faculty Presentation")
r_sub.font.name = "Arial"
r_sub.font.size = Pt(11)
r_sub.font.italic = True
r_sub.font.color.rgb = HEX_SECONDARY

# Meta Box Table
meta_tbl = doc.add_table(rows=4, cols=2)
meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
meta_data = [
    ("Target Presentation Time", "15 – 18 Minutes (~1.2 to 1.5 minutes per slide)"),
    ("Target Audience", "Faculty Examination Board & Academic Supervisors (Computer Science / Mechatronics)"),
    ("Tone & Posture", "Rigorous, analytical, confident, non-defensive, candidly distinguishing analytical proof from simulation targets"),
    ("Presenter Role", "Computer Science Undergraduate Engineer, Project Aquila Lead")
]
for row_idx, (label, val) in enumerate(meta_data):
    row = meta_tbl.rows[row_idx]
    c0 = row.cells[0]
    c1 = row.cells[1]
    c0.width = Inches(2.2)
    c1.width = Inches(4.3)
    set_cell_shading(c0, "F1F5F9")
    set_cell_shading(c1, "FFFFFF")
    
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_after = Pt(2)
    p0.paragraph_format.space_before = Pt(2)
    r0 = p0.add_run(label)
    r0.font.name = "Arial"
    r0.font.size = Pt(9.5)
    r0.font.bold = True
    r0.font.color.rgb = HEX_PRIMARY

    p1 = c1.paragraphs[0]
    p1.paragraph_format.space_after = Pt(2)
    p1.paragraph_format.space_before = Pt(2)
    r1 = p1.add_run(val)
    r1.font.name = "Arial"
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = HEX_PRIMARY

doc.add_paragraph().paragraph_format.space_after = Pt(12)

# Guide for Delivery
p_guide = doc.add_paragraph()
p_guide.paragraph_format.space_after = Pt(16)
r_g_title = p_guide.add_run("EXECUTIVE DELIVERY NOTES & ANNOTATION GUIDE\n")
r_g_title.font.name = "Arial"
r_g_title.font.size = Pt(11)
r_g_title.font.bold = True
r_g_title.font.color.rgb = HEX_PRIMARY

notes_text = (
    "• [SLIDE CLICK]: Exact verbal moment to advance the slide deck.\n"
    "• [POINTER]: Physical gesture or laser pointer cue indicating a specific equation, graph, or CAD dimension.\n"
    "• [EMPHASIS]: Vocal inflection cue to slow down, drop pitch slightly, and assert an audited engineering fact.\n"
    "• [PREEMPTIVE VIVA DEFENSE]: Bracketed notes highlighting how the script actively disarms standard faculty objections before questions are asked."
)
r_g_body = p_guide.add_run(notes_text)
r_g_body.font.name = "Arial"
r_g_body.font.size = Pt(9.5)
r_g_body.font.color.rgb = HEX_MUTED

# Slide Script Content
slides_scripts = [
    {
        "num": 1,
        "title": "Project Introduction: Eagle-Inspired Robotic Ornithopter",
        "time": "1:30 min",
        "content": [
            ("OPENING HOOK & DEFINITION",
             "Good morning, members of the faculty and examination board. [SLIDE CLICK: Slide 1] "
             "When we look at modern autonomous aerial systems, the skies are dominated by fixed-wing airplanes and multi-rotor drones. "
             "Both have served us well, but both operate under severe physical compromises: fixed wings require runways or catapults and cannot loiter efficiently at low speeds, "
             "while multi-rotors burn immense battery power fighting gravitational drag with continuous rotor downdrafts and emit loud, disruptive acoustic signatures.\n\n"
             "Project Aquila explores a biologically superior paradigm: an eagle-inspired robotic ornithopter. "
             "By definition, an ornithopter is a heavier-than-air aircraft that generates both aerodynamic lift and propulsive thrust exclusively through the harmonic oscillation of compliant wings—without any auxiliary propellers."),
            
            ("WHY THE GOLDEN EAGLE?",
             "We specifically chose the Golden Eagle—*Aquila chrysaetos*—because large raptors represent the evolutionary apex of dual-mode aeromechanical efficiency. "
             "They possess a high aspect ratio of AR = 6.25, which gives them the ability to soar on atmospheric thermals at minimum sink rates, "
             "and then seamlessly switch to dynamic flapping propulsion to penetrate turbulent wind or rapidly gain altitude.\n\n"
             "[POINTER: Right-hand specifications card] Here on the right, you see our baseline engineering specifications: "
             "a 1.50-meter wingspan, sized for an all-up weight of 950 grams, cruising at 8.5 meters per second at a flapping frequency of 3.20 Hertz. "
             "[EMPHASIS] Notice that our robotic ornithopter is not a direct mass replica of a biological eagle, which weighs four kilograms; "
             "we deliberately sized our prototype with a conservative wing loading of 25.88 Newtons per square meter so that it can be safely hand-launched and thoroughly audited prior to physical flight testing."),
            
            ("THE CS / ENGINEERING MISSION",
             "As Computer Science and mechatronics engineers, our primary objective in Week 1 has been to establish an airtight aeromechanical and mathematical baseline. "
             "We will not guess our flight dynamics in simulation. Every single equation of motion, every gearbox ratio, and every stability margin presented today "
             "directly seeds the parametric CAD modeling in Autodesk Fusion 360 and dynamic multi-body physics simulation in Gazebo scheduled for Week 2.")
        ]
    },
    {
        "num": 2,
        "title": "Research Background: Benchmark Flapping-Wing Platforms",
        "time": "1:20 min",
        "content": [
            ("LANDSCAPE SYNTHESIS",
             "[SLIDE CLICK: Slide 2] To ensure Project Aquila stands on proven scientific ground, our first step was a deep literature and engineering review "
             "of the benchmark robotic ornithopters developed over the last twenty years. Four platforms in particular defined our design space.\n\n"
             "[POINTER: Festo SmartBird card] First, Festo's SmartBird in 2011 demonstrated that an ornithopter could achieve a remarkable 80% propulsive efficiency. "
             "SmartBird achieved this through active torsional articulation—it physically twisted its spar during flight using internal servo linkages. "
             "However, from an engineering reliability standpoint, SmartBird represents a cautionary tale: it required dozens of fragile mechanical parts, "
             "and any minor gear backlash or hard landing caused catastrophic structural binding."),
            
            ("KEY TAKEAWAYS FROM ROBORAVEN, DELAURIER, AND E-FLAP",
             "[POINTER: RoboRaven card] In contrast, the University of Maryland's RoboRaven demonstrated in 2014 that you do not need complex active wing twisting. "
             "By decoupling the left and right wings with independent brushless DC motors, RoboRaven achieved complete roll and aerobatic authority through differential flapping frequency. "
             "This was a monumental breakthrough: software and electronic phase synchronization replaced fragile mechanical differentials.\n\n"
             "[POINTER: DeLaurier and E-Flap cards] Furthermore, Professor James DeLaurier's full-scale piloted ornithopter validated that unsteady blade element strip theory "
             "accurately predicts flapping thrust, provided we account for aeroelastic membrane compliance. "
             "And most recently, EPFL's E-Flap confirmed that an active raptor tail fan operating in the downstroke wake is crucial for pitch trim and perching maneuvers.\n\n"
             "[EMPHASIS] Project Aquila synthesizes the best of these worlds: RoboRaven's decoupled dual-motor drive, SmartBird's soaring planform, "
             "DeLaurier's passive aeroelastic twist, and E-Flap's active articulated tail.")
        ]
    },
    {
        "num": 3,
        "title": "Research Findings: Translating Biology into Robust Mechatronics",
        "time": "1:30 min",
        "content": [
            ("THE BIOMECHANICAL FEASIBILITY FILTER",
             "[SLIDE CLICK: Slide 3] A classic trap in bio-inspired robotics is attempting to mimic biological features that nature evolved over millions of years, "
             "but which are completely unbuildable and uncontrollable with current engineering actuators. We call our guiding methodology the 'Biomechanical Feasibility Filter.'\n\n"
             "[POINTER: Left red card] Look at what we deliberately rejected. In biological eagles, the shoulder is a 3-DOF ball-and-socket joint, "
             "the elbow and wrist actively flex inward during upstroke, and individual primary quills separate like Venetian blinds. "
             "If an undergraduate team attempts to build a 3-DOF shoulder with micro-servos in the wing frame, the vehicle's mass explodes, "
             "wing inertia increases with the square of the span radius, and the gears strip on the very first stroke reversal. "
             "We explicitly refuse to build cinematic toys that fail in the real world."),
            
            ("ENGINEERING COUNTERMEASURES",
             "[POINTER: Right green card] Instead, we engineered four robust mechanical countermeasures:\n"
             "First, a single 1-DOF planar revolute hinge. All wing oscillation is constrained to a pure, rigid pivot axis, eliminating mechanical slop.\n"
             "Second, passive aeroelastic washout. Instead of servos, we use a flexible ripstop nylon membrane tensioned by diagonal carbon fiber battens. "
             "During the downstroke, aerodynamic pressure naturally inflates the membrane into an optimal camber. During the upstroke, the membrane passively washes out by negative 8 degrees, "
             "feathering the wing and suppressing negative lift without a single active servo!\n"
             "Third, decoupled dual brushless motors with electronic phase locking.\n"
             "And fourth, an active 2-DOF raptor fan tail on a universal gimbal to control vehicle pitch and yaw.")
        ]
    },
    {
        "num": 4,
        "title": "Basic Flight Physics: Aerodynamic Principles",
        "time": "1:20 min",
        "content": [
            ("STEADY FLIGHT EQUILIBRIUM",
             "[SLIDE CLICK: Slide 4] Let us transition to the first-principles physics. In any fixed-wing aircraft, thrust is aligned with the fuselage axis, "
             "generated by a propeller or jet, while lift is generated by steady air moving over a stationary airfoil. "
             "In an ornithopter, the wing must simultaneously do both.\n\n"
             "To maintain steady, level flight at our design cruise velocity of 8.50 meters per second, the aircraft must satisfy two cycle-averaged equilibrium conditions:\n"
             "First, cycle-averaged lift must equal vehicle weight: L_avg = M * g = 0.950 kg * 9.807 m/s² = 9.32 Newtons.\n"
             "Second, cycle-averaged thrust must equal total vehicle drag: T_avg = D_total = 1.86 Newtons, assuming a conservative lift-to-drag ratio of 5.0."),
            
            ("DYNAMIC PRESSURE AND LIFT COEFFICIENT",
             "[POINTER: Left calculation card] At V_inf = 8.5 m/s, the free-stream dynamic pressure is q_inf = 0.5 * rho * V_inf² = 44.25 Pascals. "
             "With a wing area of S = 0.360 square meters, we calculate the required cycle-averaged lift coefficient:\n"
             "C_L_avg = (2 * W) / (rho * V_inf² * S) = 0.585.\n\n"
             "[EMPHASIS] A cycle-averaged C_L of 0.585 is a critical engineering milestone. "
             "Classical thin airfoils stall statically around C_L = 1.1, and dynamic stall in flapping flight does not initiate until C_L exceeds 1.4 to 1.6. "
             "Operating at C_L = 0.585 gives Project Aquila a 45% safety margin against catastrophic aerodynamic stall during steady cruise.")
        ]
    },
    {
        "num": 5,
        "title": "How Flapping Generates Lift and Thrust",
        "time": "1:40 min",
        "content": [
            ("THE VECTOR DECOMPOSITION DISCOVERY",
             "[SLIDE CLICK: Slide 5] This is the central physical slide of our presentation: [POINTER: Force vector diagram] "
             "How does flapping a wing downward produce a forward horizontal force?\n\n"
             "Consider an airfoil cross-section at mid-span, station y = 0.40 meters, during the downstroke. "
             "The wing moves forward through the air at velocity V_inf = 8.5 m/s. Simultaneously, the mechanical linkage drives the wing downward with plunge velocity v_p = 3.86 m/s.\n"
             "The air does not care what the aircraft is doing; the wing experiences the vector sum of both velocities. "
             "This apparent relative velocity vector, V_eff, points upward and backward at an induced inflow angle beta = arctan(v_p / V_inf) = 24.4 degrees."),
            
            ("FORWARD TILT OF THE AERODYNAMIC FORCE",
             "By definition, aerodynamic lift L is perpendicular to the relative inflow V_eff, while drag D is parallel to V_eff. "
             "Because V_eff is tilted upward, the entire lift vector is tilted FORWARD!\n\n"
             "When we decompose this aerodynamic force into the aircraft body frame:\n"
             "Vertical Lift equals L * cos(beta) - D * sin(beta) = 4.55 Newtons per wing station.\n"
             "Horizontal Forward Thrust equals L * sin(beta) - D * cos(beta) = +1.26 Newtons!\n\n"
             "[EMPHASIS] Notice the governing mathematical criterion: forward thrust is positive if and only if L / D > cot(beta). "
             "Since our airfoil L/D is 5.0, and cotangent of 24.4 degrees is 2.20, positive propulsive thrust is mathematically guaranteed!\n\n"
             "[POINTER: Right diagram, upstroke panel] Conversely, during the upstroke, plunge velocity is directed upward. "
             "If the wing were rigid, it would generate reverse thrust and slam the aircraft down. "
             "Our passive aeroelastic battens wash out the angle of attack, feathering the wing into the relative stream so that upstroke drag is minimized.")
        ]
    },
    {
        "num": 6,
        "title": "Unsteady Aerodynamics & Aeroelastic Behavior",
        "time": "1:30 min",
        "content": [
            ("BEYOND QUASI-STEADY ASSUMPTIONS",
             "[SLIDE CLICK: Slide 6] If we relied solely on steady-state aerodynamics, our calculations would underestimate the dynamic forces acting on the aircraft. "
             "Flapping flight at our scale involves three distinct unsteady flow phenomena.\n\n"
             "[POINTER: Top left card: LEV] First is the Leading-Edge Vortex, or LEV. "
             "When a flapping wing accelerates downward at high effective angles of attack, boundary layer separation does not immediately cause stall. "
             "Instead, the separated shear layer rolls up into a stable, coherent vortex pinned to the leading edge. "
             "The intense low-pressure suction core of this vortex dramatically augments lift—a phenomenon proven by Ellington and Dickinson. "
             "Furthermore, our raptor wing planform features slight backward sweep, which sets up a spanwise axial flow that bleeds vorticity toward the tip, stabilizing the LEV against shedding."),
            
            ("WAKE VORTICITY AND APPARENT MASS",
             "[POINTER: Top right card: Wake Jet] Second is the formation of a Reverse Kármán Vortex Street. "
             "Unlike a bluff body which sheds vortices producing a momentum deficit and drag, a tuned flapping wing sheds alternating counter-rotating vortex pairs "
             "that induce a high-speed momentum jet downstream. That downstream jet is the physical reaction force that propels our ornithopter forward.\n\n"
             "[POINTER: Bottom left card: Added Mass] Third is the apparent or added mass effect: F_added = (pi/4) * rho * c² * d²z/dt². "
             "Because the wing reverses stroke direction twice per cycle, it must accelerate the volume of air immediately surrounding the chord. "
             "Our calculations show this added mass contributes 8 to 12% of peak vertical inertial force at Top and Bottom Dead Center. "
             "This is critical data for sizing our spur gearbox.")
        ]
    },
    {
        "num": 7,
        "title": "Flapping Kinematics: Harmonics & Stroke Dynamics",
        "time": "1:30 min",
        "content": [
            ("EXACT KINEMATIC FORMULATION",
             "[SLIDE CLICK: Slide 7] Turning to kinematics: our mechanical crank-rocker mechanism produces a near-pure sinusoidal flapping waveform about the fuselage hinge O4. "
             "[POINTER: Left card, Equation 1] The instantaneous angular stroke position is given by theta(t) = Phi_0 * cos(omega * t), "
             "where Phi_0 is the semi-amplitude of 27.5 degrees, or 0.480 radians, and the total peak-to-peak stroke Phi is 55.0 degrees. "
             "At our cruise frequency of f = 3.20 Hertz, the circular frequency omega is 20.106 radians per second, yielding a cycle period T of 312.5 milliseconds. "
             "Downstroke and upstroke occupy equal halves: 156.25 milliseconds each."),
            
            ("WAVEFORM DIFFERENTIATION & INERTIAL LOADS",
             "[POINTER: Right-hand kinematics plots] Differentiating theta(t) yields the instantaneous angular velocity: "
             "d(theta)/dt = -Phi_0 * omega * sin(omega * t). "
             "At Top Dead Center and Bottom Dead Center, angular velocity is zero as the wing reverses direction. "
             "At mid-stroke—78.1 milliseconds into the downstroke—angular velocity reaches its maximum of 9.65 radians per second, or 552.9 degrees per second!\n\n"
             "Multiplying by the semi-span of R = 0.70 meters gives a peak wingtip plunge velocity of 6.76 meters per second. "
             "Differentiating once more gives peak wingtip acceleration: a_tip,max = 135.8 meters per second squared, or 13.8 g's! "
             "[EMPHASIS] This 13.8 g tip acceleration proves why carbon fiber composite construction is mandatory; "
             "any excess mass at the wingtips would create catastrophic inertial bending moments on the main spar.")
        ]
    },
    {
        "num": 8,
        "title": "Aerodynamic Sizing Calculations: Worked Engineering Equations",
        "time": "1:40 min",
        "content": [
            ("DIMENSIONLESS SIMILITUDE",
             "[SLIDE CLICK: Slide 8] On this slide, we present our complete mathematical sizing audit, verifying aerodynamic similitude against biological benchmarks.\n\n"
             "[POINTER: Wing Loading] First: Wing loading. Sized at W/S = 25.88 Newtons per square meter. "
             "Biological raptors operate between 65 and 85 N/m². By designing for 35% of biological wing loading, "
             "Project Aquila possesses benign low-speed handling, lower required cruising power, and zero reliance on high-speed catapults."),
            
            ("REYNOLDS AND STROUHAL AUDIT",
             "[POINTER: Reynolds Number] Second: The Reynolds number. "
             "With mean chord c = 0.24 meters and cruise velocity V_inf = 8.5 m/s, Re = 139,642, approximately 1.4 x 10^5. "
             "[EMPHASIS] This is the classic transitional low-Re flight regime. Thick conventional airfoils suffer massive laminar separation bubbles and stall prematurely. "
             "This mathematical fact validates our decision to use a thin, flexible, cambered membrane with battens, which suppresses separation.\n\n"
             "[POINTER: Strouhal Number] Third, and most importantly: The Strouhal number, St = (f * A) / V_inf. "
             "With flapping frequency f = 3.20 Hz, peak-to-peak tip excursion A = 0.646 meters, and V_inf = 8.5 m/s, "
             "St = (3.20 * 0.646) / 8.50 = 0.243.\n"
             "In 2003, Taylor, Nudds, and Thomas published a seminal Nature survey proving that 42 species of flying birds, bats, and aquatic swimmers "
             "all operate strictly within a Strouhal domain of 0.20 to 0.40 to achieve peak propulsive efficiency. "
             "At St = 0.243, Project Aquila sits squarely at the theoretical efficiency peak of eta_p = 78.5%!\n\n"
             "Finally, multiplying thrust by airspeed and dividing by efficiency yields aerodynamic cruise power: P_aero = 20.14 Watts. "
             "Factoring in motor and gearbox efficiencies (90% gearbox, 85% motor), total electrical power draw is 26.3 Watts. "
             "On a 3S 1500 mAh battery, this guarantees over 14 minutes of sustained cruising flight.")
        ]
    },
    {
        "num": 9,
        "title": "Mechatronic Movement: Powertrain & 4-Bar Linkage Synthesis",
        "time": "1:30 min",
        "content": [
            ("MECHANISM TOPOLOGY & SIZING",
             "[SLIDE CLICK: Slide 9] To translate motor rotation into pure wing flapping, we engineered a symmetrical planar 4-bar crank-rocker linkage. "
             "[POINTER: Left linkage geometry card] The four link lengths are sized as follows:\n"
             "Frame ground link L1 = 76.3 mm, formed by the CNC carbon fuselage bulkhead.\n"
             "Crank link L2 = 20.8 mm, directly driven by the 24:1 reduction gearbox.\n"
             "Coupler link L3 = 65.0 mm, a titanium connecting rod.\n"
             "Rocker link L4 = 45.0 mm, forming the wing horn rigidly clamped to the carbon main spar."),
            
            ("GRASHOF THEOREM & TRANSMISSION ANGLE PROOF",
             "[POINTER: Grashof verification equation] To guarantee that the crank rotates continuously through a full 360 degrees without toggle lockup, "
             "the mechanism must satisfy Grashof's Theorem: the sum of the shortest and longest links must be less than or equal to the sum of the remaining two.\n"
             "Shortest link s = L2 = 20.8 mm; Longest link l = L1 = 76.3 mm. Sum: 97.1 mm.\n"
             "Remaining links p + q = 45.0 + 65.0 = 110.0 mm.\n"
             "Since 97.1 mm is strictly less than 110.0 mm, this is a mathematically certified Class I Grashof Crank-Rocker!\n\n"
             "[POINTER: Right-hand transmission angle curve] Next, we audited the transmission angle mu over all 360 degrees of crank rotation. "
             "In mechanical engineering, a transmission angle below 45 degrees causes extreme bearing side loads and joint binding. "
             "As plotted on the right, our minimum transmission angle is mu_min = 57.19 degrees—well above the 45-degree threshold, "
             "ensuring high mechanical efficiency and zero binding throughout the flapping cycle.")
        ]
    },
    {
        "num": 10,
        "title": "Center of Mass & Flight Stability: Longitudinal and Lateral Balance",
        "time": "1:30 min",
        "content": [
            ("LONGITUDINAL STATIC MARGIN",
             "[SLIDE CLICK: Slide 10] A flapping-wing vehicle cannot sustain flight without rigorous static and dynamic stability. "
             "On this slide, we demonstrate how Project Aquila achieves aeromechanical equilibrium in pitch and roll.\n\n"
             "[POINTER: Panel A, Longitudinal diagram] Along the longitudinal axis, our mean aerodynamic chord is c = 240 mm. "
             "The aerodynamic center of the wing lies at 25% MAC, or 60 mm aft of the MAC leading edge. "
             "When we include the stabilizing raptor fan tail, the complete aircraft Neutral Point lies at 48.3% MAC, or 116 mm aft of MAC LE.\n\n"
             "By arranging our heavy battery and gearboxes forward in the fuselage, we place the aircraft Center of Mass at exactly 30.0% MAC—72 mm from MAC LE, or 87 mm from root LE. "
             "This yields a positive Static Margin of: SM = (X_NP - X_CoM) / c = (116 - 72) / 240 = +18.3% MAC.\n"
             "[EMPHASIS] A positive static margin of 18.3% guarantees that the pitch stability derivative C_m_alpha is strictly negative. "
             "Any upward gust that increases angle of attack instantly generates an aeromechanical nose-down restoring moment."),
            
            ("VERTICAL PENDULUM ROLL STABILITY",
             "[POINTER: Panel B, Roll pendulum diagram] Now examine the front view in Panel B. "
             "In an ornithopter, cyclic flapping creates slight left-right asymmetry that can induce roll wobble. "
             "We counter this by positioning the Center of Mass 11.5 mm BELOW the wing flapping hinge axis (z_CoM = -11.5 mm). "
             "The underslung fuselage acts as a physical pendulum. When the aircraft banks by angle phi, gravity creates a restoring torque: "
             "M_roll = -M * g * h * sin(phi), passively damping roll perturbations without requiring rapid aileron corrections.")
        ]
    },
    {
        "num": 11,
        "title": "Consolidated Design Decisions: Engineering Specifications",
        "time": "1:20 min",
        "content": [
            ("THREE-COLUMN ARCHITECTURE SUMMARY",
             "[SLIDE CLICK: Slide 11] Slide 11 consolidates our complete engineering architecture across three cohesive domains:\n\n"
             "[POINTER: Column 1] In Airframe & Aerodynamics: a 1.50-meter wingspan with 0.360 square meters of area, built around an 8x6 mm pultruded carbon fiber leading spar, "
             "0.75-ounce PU-coated ripstop nylon membrane, 1.5 mm carbon battens, and an active 0.048 square meter raptor tail fan.\n\n"
             "[POINTER: Column 2] In Powertrain & Avionics: dual 2830 1000KV brushless outrunners delivering 180 Watts peak each through custom 24:1 spur gearboxes, "
             "monitored by AS5048A 14-bit magnetic angle encoders and controlled by an STM32G4 microcontroller running phase-locked control loops.\n\n"
             "[POINTER: Column 3] In Mass Budget & Performance: total All-Up Weight is exactly 950 grams, partitioned into 480 grams for fuselage mechanics, "
             "140 grams for the wing pair, 165 grams for the 3S LiPo, 75 grams for the tail gimbal, and 90 grams for avionics. "
             "This delivers a nominal cruise speed of 8.5 m/s and an endurance exceeding 14 minutes.")
        ]
    },
    {
        "num": 12,
        "title": "Academic Integrity: Limitations, Assumptions, and Week 2 Simulation",
        "time": "1:40 min",
        "content": [
            ("HONEST ACADEMIC AUDIT",
             "[SLIDE CLICK: Slide 12] As our final slide, we want to maintain the highest standard of academic integrity. "
             "In engineering research, what you do *not* know is just as critical as what you have calculated.\n\n"
             "[POINTER: Left card: Honest Audit] We divide our work into three transparent tiers:\n"
             "First, what is ANALYTICALLY PROVEN: the Class I Grashof criterion, the transmission angle envelope (mu_min = 57.2°), the geometric static margin (+18.3%), and the dimensionless Strouhal tuning (St = 0.243).\n"
             "Second, what is ASSUMED: we used modified quasi-steady strip theory, assumed a linear tail downwash factor (1 - deps/dalpha = 0.70), and modeled a constant 90% gearbox efficiency.\n"
             "Third, what CANNOT BE PROVEN ON PAPER: dynamic stall vortex bursting under atmospheric turbulence, gear tooth impact fatigue under cyclic 13.8 g stroke reversals, and fluid-structure membrane wrinkle flutter."),
            
            ("WEEK 2 SIMULATION ROADMAP & CLOSING",
             "[POINTER: Right card: Week 2 Roadmap] These unresolved engineering questions directly define our Week 2 milestones:\n"
             "1. Parametric 3D CAD modeling in Autodesk Fusion 360 to extract exact rotational inertia tensors.\n"
             "2. Exporting URDF/SDF models into Gazebo for multi-body dynamic simulation under full gravity and joint friction.\n"
             "3. Implementing custom Gazebo plugins that simulate unsteady DeLaurier aerodynamics and vortex downwash.\n"
             "4. Coding Central Pattern Generator (CPG) controllers in ROS and Python for autonomous phase-locked flight.\n\n"
             "Project Aquila is an analytically validated, mechatronically sized platform ready for multi-body simulation. "
             "Thank you for your time and attention, and we now welcome your questions.")
        ]
    }
]

for slide_info in slides_scripts:
    # Heading
    p_h = doc.add_paragraph()
    p_h.paragraph_format.space_before = Pt(16)
    p_h.paragraph_format.space_after = Pt(2)
    r_num = p_h.add_run(f"SLIDE {slide_info['num']:02d}: {slide_info['title'].upper()}\n")
    r_num.font.name = "Arial"
    r_num.font.size = Pt(12)
    r_num.font.bold = True
    r_num.font.color.rgb = HEX_PRIMARY

    p_time = doc.add_paragraph()
    p_time.paragraph_format.space_before = Pt(0)
    p_time.paragraph_format.space_after = Pt(8)
    r_time = p_time.add_run(f"Allocated Delivery Time: {slide_info['time']}  |  Presenter Posture: Formal & Engaging")
    r_time.font.name = "Arial"
    r_time.font.size = Pt(9)
    r_time.font.italic = True
    r_time.font.color.rgb = HEX_SECONDARY

    for sec_title, sec_body in slide_info["content"]:
        p_sec = doc.add_paragraph()
        p_sec.paragraph_format.space_before = Pt(4)
        p_sec.paragraph_format.space_after = Pt(8)
        
        r_st = p_sec.add_run(f"[{sec_title}]\n")
        r_st.font.name = "Arial"
        r_st.font.size = Pt(10)
        r_st.font.bold = True
        r_st.font.color.rgb = HEX_EMPHASIS

        r_sb = p_sec.add_run(sec_body)
        r_sb.font.name = "Arial"
        r_sb.font.size = Pt(10)
        r_sb.font.color.rgb = HEX_PRIMARY

    # Add divider line
    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(6)
    p_div.paragraph_format.space_after = Pt(6)
    r_div = p_div.add_run("―" * 55)
    r_div.font.name = "Arial"
    r_div.font.size = Pt(10)
    r_div.font.color.rgb = HEX_MUTED

doc.save(doc_path)
print(f"Successfully generated {doc_path}")
