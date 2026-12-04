"""
Generate 16:9 publication-quality presentation PDF matching the 12 slides:
Aquila_Research_Physics_Presentation/01_Presentation/Aquila_Research_Physics.pdf
"""

import os
from reportlab.lib.pagesizes import landscape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import inch

BASE_DIR = r"C:\Users\moham\Downloads\eagle\Aquila_Research_Physics_Presentation"
OUT_DIR = os.path.join(BASE_DIR, "01_Presentation")
VIS_DIR = os.path.join(BASE_DIR, "06_Visual_Explanations")

pdf_path = os.path.join(OUT_DIR, "Aquila_Research_Physics.pdf")

# Page Dimensions (16:9 Widescreen in points: 960 x 540)
PAGE_WIDTH = 960.0
PAGE_HEIGHT = 540.0

# Colors
C_BG = HexColor("#0B1325")          # Deep Navy
C_CARD_BG = HexColor("#16213E")     # Deep Slate Card
C_BORDER = HexColor("#1E3A6E")      # Border Navy
C_WHITE = HexColor("#F8FAFC")       # Crisp White
C_MUTED = HexColor("#94A3B8")       # Cool Gray
C_GOLD = HexColor("#EAB308")        # Eagle Gold
C_CYAN = HexColor("#38BDF8")        # Cyan
C_GREEN = HexColor("#22C55E")       # Green
C_RED = HexColor("#EF4444")         # Red

c = canvas.Canvas(pdf_path, pagesize=(PAGE_WIDTH, PAGE_HEIGHT))

def draw_header_footer(slide_num, tracker, title, subtitle, citation):
    # Background
    c.setFillColor(C_BG)
    c.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, fill=True, stroke=False)

    # Top tracker
    c.setFillColor(C_GOLD)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(45, PAGE_HEIGHT - 35, f"{slide_num:02d} / 12  |  {tracker.upper()}")

    # Title
    c.setFillColor(C_WHITE)
    c.setFont("Helvetica-Bold", 19)
    c.drawString(45, PAGE_HEIGHT - 60, title)

    # Subtitle
    c.setFillColor(C_CYAN)
    c.setFont("Helvetica", 10.5)
    c.drawString(45, PAGE_HEIGHT - 77, subtitle)

    # Footer rule
    c.setStrokeColor(C_BORDER)
    c.setLineWidth(1.0)
    c.line(45, 32, PAGE_WIDTH - 45, 32)

    # Footer text
    c.setFillColor(C_MUTED)
    c.setFont("Helvetica", 8)
    c.drawString(45, 20, f"PROJECT AQUILA  •  ACADEMIC VIVA & FACULTY REVIEW  •  CITATION: {citation}")

def draw_card(x, y, w, h, border=C_BORDER, fill=C_CARD_BG):
    c.setFillColor(fill)
    c.setStrokeColor(border)
    c.setLineWidth(1.2)
    c.roundRect(x, y, w, h, 8, fill=True, stroke=True)

# -------------------------------------------------------------
# SLIDE 1
# -------------------------------------------------------------
draw_header_footer(1, "Project Introduction",
                   "Project Aquila: Eagle-Inspired Robotic Ornithopter",
                   "Aeromechanical Sizing, Biomimetic Kinematics, and Autonomous Flight Synthesis",
                   "Pennycuick (2008) 'Modelling the Flying Bird'; Taylor et al. (Nature 2003)")

draw_card(45, 48, 420, 395)
# Text in Left Card
c.setFillColor(C_CYAN)
c.setFont("Helvetica-Bold", 10.5)
c.drawString(65, 415, "WHAT IS AN ORNITHOPTER?")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 9)
lines1 = [
    "A heavier-than-air aircraft achieving sustained forward propulsion",
    "and aerodynamic lift exclusively via the synchronized flapping of",
    "compliant wings, eliminating auxiliary tractor or pusher propellers."
]
for i, l in enumerate(lines1):
    c.drawString(65, 398 - i*13, l)

c.setFillColor(C_GOLD)
c.setFont("Helvetica-Bold", 10.5)
c.drawString(65, 335, "WHY GOLDEN EAGLE (Aquila chrysaetos)?")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 9)
lines2 = [
    "Large raptors exhibit peak soaring and flapping dual-mode efficiency.",
    "With an aspect ratio of AR = 6.25, eagles glide on atmospheric thermals",
    "at minimum sink rates, then switch to high-thrust dynamic flapping",
    "for rapid dash, climb, and wind penetration."
]
for i, l in enumerate(lines2):
    c.drawString(65, 318 - i*13, l)

c.setFillColor(C_GREEN)
c.setFont("Helvetica-Bold", 10.5)
c.drawString(65, 245, "THE CORE CS / ENGINEERING MISSION:")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 9)
lines3 = [
    "Design, mathematically audit, and simulate a 1.50-meter wingspan",
    "robotic platform with decoupled brushless drives. Week 1 establishes",
    "rigorous analytical physics; Week 2 transitions to parametric Fusion 360",
    "CAD and multi-body Gazebo dynamic simulation."
]
for i, l in enumerate(lines3):
    c.drawString(65, 228 - i*13, l)

# Right Card: Specifications Table
draw_card(495, 48, 420, 395)
c.setFillColor(C_GOLD)
c.setFont("Helvetica-Bold", 11)
c.drawString(515, 415, "BASELINE ENGINEERING SPECIFICATIONS")

specs1 = [
    ("Total All-Up Weight (AUW)", "M = 0.950 kg (9.32 N)"),
    ("Wingspan (b)", "b = 1.50 m (Semi-span R = 0.70 m)"),
    ("Wing Planform Area (S)", "S = 0.360 m² (Aspect Ratio AR = 6.25)"),
    ("Mean Aerodynamic Chord (MAC)", "c = 0.240 m (Root Chord Cr = 0.280 m)"),
    ("Cruise Airspeed (V_inf)", "V_inf = 8.50 m/s (30.6 km/h)"),
    ("Wing Loading (W/S)", "W/S = 25.88 N/m² (Sub-stall envelope)"),
    ("Flapping Frequency (f)", "f = 3.20 Hz (T = 312.5 ms cycle period)"),
    ("Total Stroke Amplitude (Phi)", "Phi = 55.0° (±27.5° excursion)"),
    ("Strouhal Number (St)", "St = 0.243 (Optimal 0.20-0.40 bio-regime)"),
    ("Primary Actuation Architecture", "Dual Independent 2830 BLDC + 24:1 Spur")
]
for i, (label, val) in enumerate(specs1):
    y_pos = 385 - i * 32
    c.setFillColor(C_MUTED)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(515, y_pos, f"•  {label}")
    c.setFillColor(C_WHITE)
    c.setFont("Helvetica", 9)
    c.drawString(515, y_pos - 13, f"    {val}")

c.showPage()

# -------------------------------------------------------------
# SLIDE 2
# -------------------------------------------------------------
draw_header_footer(2, "Research Background",
                   "State of the Art: Benchmark Flapping-Wing Platforms",
                   "Critical Analysis of Seminal Academic and Industrial Robotic Ornithopters",
                   "Send et al. (2011) SmartBird; Gerdes et al. (2014) RoboRaven; DeLaurier (2006); Phan et al. (2020) E-Flap")

platforms = [
    ("FESTO SMARTBIRD (2011)", "2.0 m Span | 0.45 kg | 2.0 Hz", [
        "• Active torsional articulation via split spar",
        "• Unsurpassed 80% propulsive efficiency in cruise",
        "• Limitation: Extreme mechanical complexity,",
        "  high servo part count, fragile gears vulnerable",
        "  to real-world crash shock."
    ]),
    ("UMD ROBORAVEN (2014)", "1.1 m Span | 0.29 kg | 4.0 Hz", [
        "• Decoupled dual-motor actuation (one per wing)",
        "• First platform to achieve aerobatic rolls and loops",
        "• Finding: Independent wing frequency/phase control",
        "  eliminates mechanical swashplates and heavy",
        "  differentials."
    ]),
    ("DELAURIER ORNITHOPTER (2006)", "12.6 m Span | 350 kg | 1.2 Hz", [
        "• First human-piloted flapping aircraft in history",
        "• Validated modified blade element strip theory",
        "• Finding: Membrane aeroelastic shear compliance",
        "  is necessary to prevent premature dynamic",
        "  tip stall."
    ]),
    ("EPFL E-FLAP (2020)", "1.5 m Span | 0.51 kg | 3.5 Hz", [
        "• High-AoA perching and deep-stall landing",
        "• Multi-DOF articulated raptor tail for pitch/brake",
        "• Finding: Tail immersion in downstroke wake",
        "  requires active pitch trim compensation."
    ])
]

for i, (title, meta, bullet_lines) in enumerate(platforms):
    bx = 45 + i * 218
    draw_card(bx, 48, 205, 395)
    c.setFillColor(C_GOLD)
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(bx + 12, 415, title)
    c.setFillColor(C_CYAN)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(bx + 12, 398, meta)
    
    c.setFillColor(C_WHITE)
    c.setFont("Helvetica", 8)
    for j, bline in enumerate(bullet_lines):
        c.drawString(bx + 12, 370 - j * 16, bline)

c.showPage()

# -------------------------------------------------------------
# SLIDE 3
# -------------------------------------------------------------
draw_header_footer(3, "Research Findings",
                   "Translating Avian Biology into Robust Mechatronics",
                   "The Biomechanical Feasibility Filter and Project Aquila Architectural Choices",
                   "Bieler et al. (Bioinspiration & Biomimetics 2021); Lentink et al. (Science 2007)")

draw_card(45, 48, 420, 395, border=C_RED)
c.setFillColor(C_RED)
c.setFont("Helvetica-Bold", 11)
c.drawString(65, 415, "BIOLOGICAL FEATURES WE DELIBERATELY REJECT")

rej = [
    ("3-DOF Shoulder Ball-Joints", "Biological shoulder joints exhibit complex multi-axis elevation and pronation. In robotics, multi-axis joints introduce severe backlash and mass penalties."),
    ("Multi-Joint Articulated Elbow/Wrist", "Active spanwise folding requires dozens of micro-servos inside the wing frame, sharply elevating wing inertia (I = m*r²) and breaking gearboxes."),
    ("Individual Primary Feather Actuation", "Attempting active quill articulation exceeds payload budgets without meaningful aerodynamic gain at Re = 1.4 x 10^5."),
    ("Antagonistic Elastic Muscular Actuation", "Pneumatic or artificial muscles lack the continuous power density and thermal resilience of brushless DC gearmotors.")
]
for i, (t, d) in enumerate(rej):
    c.setFillColor(C_RED)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(65, 385 - i * 82, f"✗  {t}")
    c.setFillColor(C_WHITE)
    c.setFont("Helvetica", 8)
    # wrap text
    words = d.split()
    line = ""
    y_off = 370 - i * 82
    for w in words:
        if len(line + " " + w) > 65:
            c.drawString(75, y_off, line)
            line = w
            y_off -= 11
        else:
            line += " " + w if line else w
    if line:
        c.drawString(75, y_off, line)

draw_card(495, 48, 420, 395, border=C_GREEN)
c.setFillColor(C_GREEN)
c.setFont("Helvetica-Bold", 11)
c.drawString(515, 415, "IMPLEMENTED ENGINEERING COUNTERMEASURES")

acc = [
    ("1-DOF Revolute Flapping Hinge", "Constrains motion to a pure planar flapping axis (O4 pivot). Eliminates cross-axis play, reduces part count, and ensures predictable kinematics in Gazebo."),
    ("Passive Aeroelastic Tailoring", "Flexible ripstop membrane supported by diagonal carbon battens cambers naturally under downstroke lift and twists (-8° washout) during upstroke."),
    ("Decoupled Dual-BLDC Powertrains", "Independent left/right motors allow differential frequency for roll/yaw control, plus symmetric lock-out for high-efficiency soaring mode."),
    ("2-DOF Articulated Raptor Tail", "Morphological fan tail actuated by dual metal-gear servos on a universal gimbal provides longitudinal pitch trim and active yaw stabilization.")
]
for i, (t, d) in enumerate(acc):
    c.setFillColor(C_GREEN)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(515, 385 - i * 82, f"✓  {t}")
    c.setFillColor(C_WHITE)
    c.setFont("Helvetica", 8)
    words = d.split()
    line = ""
    y_off = 370 - i * 82
    for w in words:
        if len(line + " " + w) > 65:
            c.drawString(525, y_off, line)
            line = w
            y_off -= 11
        else:
            line += " " + w if line else w
    if line:
        c.drawString(525, y_off, line)

c.showPage()

# -------------------------------------------------------------
# SLIDE 4
# -------------------------------------------------------------
draw_header_footer(4, "Basic Flight Physics",
                   "Aerodynamic Equilibrium and Relative Airflow Fundamentals",
                   "Dynamic Pressure, Inflow Angles, and Force Balance in Cruising Flight",
                   "Anderson (2017) 'Fundamentals of Aerodynamics'; DeLaurier (1993) AIAA J. Aircraft")

draw_card(45, 48, 440, 395)
c.setFillColor(C_CYAN)
c.setFont("Helvetica-Bold", 10.5)
c.drawString(65, 415, "1. THE EQUILIBRIUM FLIGHT REQUIREMENT:")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8.5)
p4_1 = [
    "For steady, level forward cruise at constant airspeed V_inf = 8.50 m/s:",
    "• Cycle-averaged Lift: L_avg = W = M*g = 0.950 * 9.807 = 9.32 N",
    "• Cycle-averaged Thrust: T_avg = D_total = 1.86 N (at target L/D = 5.0)"
]
for i, l in enumerate(p4_1):
    c.drawString(65, 398 - i*13, l)

c.setFillColor(C_GOLD)
c.setFont("Helvetica-Bold", 10.5)
c.drawString(65, 335, "2. FREE-STREAM DYNAMIC PRESSURE:")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8.5)
p4_2 = [
    "q_inf = 0.5 * rho * V_inf² = 0.5 * 1.225 * (8.50)² = 44.25 Pa",
    "At this dynamic pressure, structural deflections are governed by steady",
    "aerodynamic lift rather than destructive transonic flutter."
]
for i, l in enumerate(p4_2):
    c.drawString(65, 318 - i*13, l)

c.setFillColor(C_GREEN)
c.setFont("Helvetica-Bold", 10.5)
c.drawString(65, 255, "3. CYCLE-AVERAGED LIFT COEFFICIENT:")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8.5)
p4_3 = [
    "C_L_avg = (2 * W) / (rho * V_inf² * S) = (2 * 9.32) / (1.225 * 72.25 * 0.360)",
    "C_L_avg = 0.585",
    "A C_L of 0.585 sits comfortably below the static stall threshold",
    "(C_L_max ~ 1.1) and dynamic stall boundary (C_L_dyn ~ 1.5), guaranteeing",
    "robust aerodynamic margin against stall."
]
for i, l in enumerate(p4_3):
    c.drawString(65, 238 - i*13, l)

draw_card(505, 48, 410, 395)
img_fv = os.path.join(VIS_DIR, "Force_Vectors.png")
if os.path.exists(img_fv):
    c.drawImage(img_fv, 515, 60, width=390, height=370, preserveAspectRatio=True)

c.showPage()

# -------------------------------------------------------------
# SLIDE 5
# -------------------------------------------------------------
draw_header_footer(5, "Flapping Aerodynamics",
                   "Force Generation and Vector Decomposition Over the Stroke Cycle",
                   "Why Flapping Downward Propels the Vehicle Forward: The Vector Tilting Mechanism",
                   "Rayner (1979) 'A vortex theory of animal flight'; Norberg (1990) 'Vertebrate Flight'")

draw_card(45, 48, 400, 395)
c.setFillColor(C_CYAN)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 415, "THE DOWNSTROKE (POWER STAGE):")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p5_1 = [
    "• Wing plunges downward at speed v_p = y * d(theta)/dt (up to 5.2 m/s).",
    "• Effective airflow vector V_eff arrives from ahead and BELOW.",
    "• Resultant force vector F_aero is TILTED FORWARD.",
    "• Resolving F_aero into aircraft body axes produces:",
    "   1. Vertical Lift: L_body = L*cos(beta) - D*sin(beta) > 0",
    "   2. Forward Thrust: T_body = L*sin(beta) - D*cos(beta) > 0",
    "• Crucial condition: Thrust > 0 whenever L/D > cot(beta).",
    "   Here L/D = 5.0 > cot(24.4°) = 2.20, guaranteeing forward thrust!"
]
for i, l in enumerate(p5_1):
    c.drawString(65, 398 - i*12, l)

c.setFillColor(C_GOLD)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 275, "THE UPSTROKE (RECOVERY STAGE):")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p5_2 = [
    "• Plunge velocity directs upward; relative inflow tilts downward.",
    "• If rigid, the wing would generate catastrophic negative lift.",
    "• Countermeasure: Passive aeroelastic flex twists wing by -8° washout",
    "  and membrane billows upward.",
    "• Effective angle of attack approaches 0° (feathering), reducing",
    "  upstroke parasite drag to near zero."
]
for i, l in enumerate(p5_2):
    c.drawString(65, 258 - i*12, l)

draw_card(465, 48, 450, 395)
img_fp = os.path.join(VIS_DIR, "Flapping_Physics.png")
if os.path.exists(img_fp):
    c.drawImage(img_fp, 475, 75, width=430, height=340, preserveAspectRatio=True)

c.showPage()

# -------------------------------------------------------------
# SLIDE 6
# -------------------------------------------------------------
draw_header_footer(6, "Unsteady Aerodynamics",
                   "Unsteady Flow Phenomena and Aeroelastic Wing Dynamics",
                   "Leading-Edge Vortices, Apparent Mass Effects, and Reverse Kármán Wake Formations",
                   "Ellington et al. (Nature 1996); Dickinson et al. (Science 1999); Triantafyllou (1993)")

cards6_data = [
    ("LEADING-EDGE VORTEX (LEV)", [
        "• Rapid dynamic pitch/plunge forms a bound LEV on the suction surface.",
        "• Low core pressure induces dynamic lift up to 2x higher than static C_L,max.",
        "• Axial flow along raptor-like sweep stabilizes the LEV against shedding."
    ]),
    ("WAKE VORTEX JET (REVERSE KÁRMÁN)", [
        "• Flapping wings shed alternating counter-rotating vortex pairs into wake.",
        "• Within optimal Strouhal domain (0.20 < St < 0.40), vortices form a jet.",
        "• Downstream momentum jet creates continuous forward propulsive reaction."
    ]),
    ("APPARENT (ADDED) MASS EFFECT", [
        "• Fluid acceleration reacts against oscillating wing: F_add = (pi/4)*rho*c²*(d²z/dt²).",
        "• Contributes 8-12% of instantaneous peak vertical force during stroke reversals.",
        "• Sized into Gazebo physics plugin to accurately predict gearbox inertial loads."
    ]),
    ("PASSIVE AEROELASTIC WASHOUT", [
        "• Ripstop nylon membrane behind carbon spar twists progressively to tip.",
        "• Root twist: 0° | Mid-span: -5° | Tip: -12°.",
        "• Passively matches spanwise local inflow angle beta(y), suppressing tip stall."
    ])
]

for i, (ctitle, clines) in enumerate(cards6_data):
    col = i % 2
    row = i // 2
    bx = 45 + col * 440
    by = 48 + (1 - row) * 205
    draw_card(bx, by, 420, 190)
    c.setFillColor(C_GOLD)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(bx + 15, by + 165, ctitle)
    c.setFillColor(C_WHITE)
    c.setFont("Helvetica", 8.5)
    for j, line in enumerate(clines):
        c.drawString(bx + 15, by + 140 - j * 16, line)

c.showPage()

# -------------------------------------------------------------
# SLIDE 7
# -------------------------------------------------------------
draw_header_footer(7, "Flapping Kinematics",
                   "Kinematic Equations, Angular Velocity, and Acceleration Profiles",
                   "Exact Mathematical Formulations Governing the 3.20 Hz Flapping Waveform",
                   "Taylor et al. (Nature 2003); Mechanistic Kinematics EO-MEC-2026-001")

draw_card(45, 48, 400, 395)
c.setFillColor(C_CYAN)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 415, "1. ANGULAR STROKE POSITION:")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p7_1 = [
    "theta(t) = Phi_0 * cos(omega * t)",
    "• Semi-amplitude: Phi_0 = 27.5° = 0.4800 rad",
    "• Flapping frequency: f = 3.20 Hz",
    "• Circular frequency: omega = 2*pi*f = 20.106 rad/s",
    "• Period: T = 1/f = 312.50 ms (Downstroke = Upstroke = 156.25 ms)"
]
for i, l in enumerate(p7_1):
    c.drawString(65, 398 - i*12, l)

c.setFillColor(C_GOLD)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 315, "2. INSTANTANEOUS ANGULAR VELOCITY:")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p7_2 = [
    "d(theta)/dt = -Phi_0 * omega * sin(omega * t)",
    "• Peak at mid-stroke (t = 78.1 ms and 234.4 ms):",
    "  omega_max = 0.4800 * 20.106 = 9.650 rad/s = 552.9°/s"
]
for i, l in enumerate(p7_2):
    c.drawString(65, 298 - i*12, l)

c.setFillColor(C_GREEN)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 235, "3. PEAK WINGTIP VELOCITY & ACCELERATION:")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p7_3 = [
    "For semi-span R = 0.70 m:",
    "• Peak tip plunge velocity: v_tip,max = R * omega_max = 6.76 m/s",
    "• Peak tip acceleration: a_tip,max = R * Phi_0 * omega² = 135.8 m/s² (13.8 g)",
    "• Wingtip total excursion: A = 2 * R * sin(Phi_0) = 0.646 m"
]
for i, l in enumerate(p7_3):
    c.drawString(65, 218 - i*12, l)

draw_card(465, 48, 450, 395)
img_wk = os.path.join(VIS_DIR, "Wing_Kinematics.png")
if os.path.exists(img_wk):
    c.drawImage(img_wk, 475, 55, width=430, height=380, preserveAspectRatio=True)

c.showPage()

# -------------------------------------------------------------
# SLIDE 8
# -------------------------------------------------------------
draw_header_footer(8, "Aerodynamic Sizing Calculations",
                   "Worked Engineering Calculations & Dimensionless Similitude",
                   "Step-by-Step Numerical Verification of Wing Loading, Re, St, and Power Budgets",
                   "Pennycuick (2008); Taylor et al. (Nature 2003); Rayner (1979)")

draw_card(45, 48, 420, 395)
c.setFillColor(C_CYAN)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 415, "1. WING LOADING SIZING (W/S):")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p8_1 = [
    "W/S = (M * g) / S = (0.950 * 9.807) / 0.360 = 25.88 N/m²",
    "• Biological Golden Eagle: 65 - 85 N/m².",
    "• Aquila operates at 35% of biological wing loading, enabling",
    "  safe hand launch and gentle stall characteristics at V_inf = 8.5 m/s."
]
for i, l in enumerate(p8_1):
    c.drawString(65, 398 - i*12, l)

c.setFillColor(C_GOLD)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 320, "2. REYNOLDS NUMBER CALCULATION (Re):")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p8_2 = [
    "Re = (rho * V_inf * c) / mu = (1.225 * 8.50 * 0.240) / (1.789 x 10^-5)",
    "Re = 139,642 ~ 1.4 x 10^5",
    "• Transitional low-Re regime dominated by Laminar Separation Bubbles.",
    "• Flexible membrane naturally cambers, suppressing catastrophic bubble burst."
]
for i, l in enumerate(p8_2):
    c.drawString(65, 303 - i*12, l)

c.setFillColor(C_GREEN)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 225, "3. STROUHAL NUMBER OPTIMIZATION (St):")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p8_3 = [
    "St = (f * A) / V_inf = (3.20 Hz * 0.646 m) / 8.50 m/s = 0.243",
    "• Taylor et al. (2003) proved 42 flying animals operate in 0.20 <= St <= 0.40.",
    "• St = 0.243 secures peak propulsive efficiency (eta_p ~ 78.5%)."
]
for i, l in enumerate(p8_3):
    c.drawString(65, 208 - i*12, l)

draw_card(485, 48, 430, 395)
img_st = os.path.join(VIS_DIR, "Strouhal_Explanation.png")
if os.path.exists(img_st):
    c.drawImage(img_st, 495, 80, width=410, height=330, preserveAspectRatio=True)

c.showPage()

# -------------------------------------------------------------
# SLIDE 9
# -------------------------------------------------------------
draw_header_footer(9, "Mechatronic Movement",
                   "Powertrain Architecture & 4-Bar Kinematic Linkage Sizing",
                   "Brushless Motor, 24:1 Gearbox Reduction, and Grashof Crank-Rocker Geometry",
                   "Norton (2012) 'Design of Machinery'; EO-MEC-2026-001 Mechanism Analysis")

draw_card(45, 48, 400, 395)
c.setFillColor(C_CYAN)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 415, "1. PLANAR 4-BAR LINKAGE SIZING:")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p9_1 = [
    "• Frame Link (L1): 76.3 mm (Fuselage structural bulkhead)",
    "• Crank Link (L2): 20.8 mm (Driven by final gear stage)",
    "• Coupler Link (L3): 65.0 mm (Titanium/CF connecting rod)",
    "• Rocker Link (L4): 45.0 mm (Wing hinge horn on spar)"
]
for i, l in enumerate(p9_1):
    c.drawString(65, 398 - i*12, l)

c.setFillColor(C_GOLD)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 320, "2. GRASHOF CONDITION VERIFICATION:")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p9_2 = [
    "Shortest s = L2 = 20.8 mm; Longest l = L1 = 76.3 mm",
    "Remaining p = 45.0 mm, q = 65.0 mm",
    "s + l = 20.8 + 76.3 = 97.1 mm",
    "p + q = 45.0 + 65.0 = 110.0 mm",
    "Since 97.1 < 110.0, the linkage is a strictly valid Class I Grashof",
    "Crank-Rocker, guaranteeing continuous 360° crank rotation."
]
for i, l in enumerate(p9_2):
    c.drawString(65, 303 - i*12, l)

c.setFillColor(C_GREEN)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 205, "3. TRANSMISSION ANGLE QUALITY (mu):")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p9_3 = [
    "Standard machine design mandates transmission angle mu >= 45°.",
    "• Aquila minimum transmission angle: mu_min = 57.19°",
    "• Far exceeds threshold, preventing toggle lockup or binding."
]
for i, l in enumerate(p9_3):
    c.drawString(65, 188 - i*12, l)

draw_card(465, 48, 450, 395)
img_fb = os.path.join(VIS_DIR, "Four_Bar_Mechanism.png")
if os.path.exists(img_fb):
    c.drawImage(img_fb, 475, 80, width=430, height=330, preserveAspectRatio=True)

c.showPage()

# -------------------------------------------------------------
# SLIDE 10
# -------------------------------------------------------------
draw_header_footer(10, "Center of Mass & Stability",
                   "Longitudinal Pitch Balance and Vertical Roll Pendulum Dynamics",
                   "Neutral Point Calculation, Static Margin (+18.3% MAC), and Restoring Pendulum Moment",
                   "Etkin & Reid (1996) 'Dynamics of Flight'; Nelson (1998) 'Flight Stability and Automatic Control'")

draw_card(45, 48, 400, 395)
c.setFillColor(C_CYAN)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 415, "1. LONGITUDINAL PITCH STABILITY (C_m_alpha < 0):")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p10_1 = [
    "• Wing Aerodynamic Center (X_AC): 25.0% MAC (60.0 mm)",
    "• Aircraft Neutral Point with Tail (X_NP): 48.3% MAC (116.0 mm)",
    "• Center of Mass Location (X_CoM): 30.0% MAC (72.0 mm aft of MAC LE)",
    "• Static Margin: SM = (X_NP - X_CoM) / c = +18.3% MAC (+44.0 mm)",
    "• Because CoM lies ahead of the neutral point, any pitch gust (+alpha)",
    "  generates an inherent aeromechanical restoring moment (-C_m)."
]
for i, l in enumerate(p10_1):
    c.drawString(65, 398 - i*12, l)

c.setFillColor(C_GOLD)
c.setFont("Helvetica-Bold", 10)
c.drawString(65, 280, "2. VERTICAL CoM ROLL STABILITY:")
c.setFillColor(C_WHITE)
c.setFont("Helvetica", 8)
p10_2 = [
    "• CoM is placed 11.5 mm BELOW the wing flapping hinge axis (z = -11.5 mm).",
    "• Underslung fuselage mass acts as a physical pendulum:",
    "  M_roll = -M * g * h * sin(phi)",
    "• Passively suppresses cycle-to-cycle wingtip roll perturbation",
    "  without demanding high-rate aileron deflections."
]
for i, l in enumerate(p10_2):
    c.drawString(65, 263 - i*12, l)

draw_card(465, 48, 450, 395)
img_cm = os.path.join(VIS_DIR, "Centre_of_Mass.png")
if os.path.exists(img_cm):
    c.drawImage(img_cm, 475, 55, width=430, height=380, preserveAspectRatio=True)

c.showPage()

# -------------------------------------------------------------
# SLIDE 11
# -------------------------------------------------------------
draw_header_footer(11, "Consolidated Design Decisions",
                   "Project Aquila Engineering Architecture & Component Specifications",
                   "Integrated Sizing, Material Selection, Mass Distribution, and Control Surfaces",
                   "Week 1 Final Specification Report EO-REP-2026-001")

cols_data = [
    ("AIRFRAME & AERODYNAMICS", [
        ("Wingspan", "1.50 m (Semi-span 0.70 m)"),
        ("Wing Area", "0.360 m² (AR = 6.25)"),
        ("Mean Chord", "c = 0.240 m (Cr = 0.280 m)"),
        ("Leading Spar", "Carbon Fiber Ø8x6 mm"),
        ("Membrane", "0.75 oz Ripstop Nylon"),
        ("Battens", "1.5 mm Carbon Rods"),
        ("Tail Fan", "Articulated Raptor (0.048 m²)"),
        ("Fuselage", "3K CF Plate (1.5 mm)")
    ]),
    ("POWERTRAIN & AVIONICS", [
        ("Flapping Motors", "Dual 2830 1000KV BLDC (52g)"),
        ("Shaft Power", "180 W peak per motor"),
        ("Gearbox", "2-stage spur 24:1 (POM/7075)"),
        ("Efficiency", "eta_gb = 90.2% (Ball bearings)"),
        ("Tail Servos", "Dual 9g metal-gear digital"),
        ("Battery Pack", "3S 1500 mAh LiPo 75C (165g)"),
        ("Flight Controller", "STM32G474 + ICM-42688-P"),
        ("Sensors", "AS5048A 14-bit magnetic enc")
    ]),
    ("MASS BUDGET & ENVELOPE", [
        ("Fuselage & Mechanics", "480 g (50.5% AUW)"),
        ("Wing Pair Assembly", "140 g (14.7% AUW)"),
        ("Battery Pack (3S)", "165 g (17.4% AUW)"),
        ("Tail & Servos", "75 g (7.9% AUW)"),
        ("Avionics & Harness", "90 g (9.5% AUW)"),
        ("Total All-Up Weight", "950 g (100.0% AUW / 9.32 N)"),
        ("Cruise Airspeed", "8.50 m/s (30.6 km/h)"),
        ("Flight Endurance", ">= 14.5 min (Cruise 26.3W)")
    ])
]

for col_idx, (col_title, items) in enumerate(cols_data):
    bx = 45 + col_idx * 295
    draw_card(bx, 48, 280, 395)
    c.setFillColor(C_GOLD)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(bx + 12, 415, col_title)
    for j, (l, v) in enumerate(items):
        y_pos = 385 - j * 42
        c.setFillColor(C_CYAN)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(bx + 12, y_pos, f"• {l}:")
        c.setFillColor(C_WHITE)
        c.setFont("Helvetica", 8.5)
        c.drawString(bx + 12, y_pos - 13, f"   {v}")

c.showPage()

# -------------------------------------------------------------
# SLIDE 12
# -------------------------------------------------------------
draw_header_footer(12, "Limitations & Next Steps",
                   "Academic Integrity Audit & Week 2 Multi-Body Simulation Roadmap",
                   "Delineation of Proven Physics vs. Engineering Assumptions vs. Gazebo / Fusion 360 Targets",
                   "Project Aquila Engineering Methodology & Validation Roadmap")

draw_card(45, 48, 420, 395, border=C_GOLD)
c.setFillColor(C_GOLD)
c.setFont("Helvetica-Bold", 11)
c.drawString(65, 415, "ACADEMIC INTEGRITY: HONEST AUDIT")

audit_p12 = [
    ("WHAT IS ANALYTICALLY PROVEN", "Class I Grashof kinematic rotation, transmission angle envelope (mu_min = 57.2° > 45°), geometric static margin (+18.3% MAC), and dimensionless Strouhal scaling (St = 0.243)."),
    ("WHAT IS ASSUMED (SIMPLIFIED)", "Quasi-steady strip aerodynamic theory (DeLaurier modified), linear downwash factor at the raptor tail (1 - deps/dalpha = 0.70), and constant gearbox mechanical efficiency (eta_gb = 90.2%)."),
    ("WHAT CANNOT BE PROVEN ON PAPER", "Dynamic stall vortex detachment under turbulence, peak gear tooth shock torque during high-acceleration stroke reversal, and aeroelastic membrane wrinkle flutter.")
]
for i, (t, d) in enumerate(audit_p12):
    c.setFillColor(C_CYAN)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(65, 385 - i * 105, f"•  {t}:")
    c.setFillColor(C_WHITE)
    c.setFont("Helvetica", 8)
    words = d.split()
    line = ""
    y_off = 370 - i * 105
    for w in words:
        if len(line + " " + w) > 65:
            c.drawString(75, y_off, line)
            line = w
            y_off -= 11
        else:
            line += " " + w if line else w
    if line:
        c.drawString(75, y_off, line)

draw_card(495, 48, 420, 395, border=C_CYAN)
c.setFillColor(C_CYAN)
c.setFont("Helvetica-Bold", 11)
c.drawString(515, 415, "WEEK 2 ENGINEERING ROADMAP")

roadmap_p12 = [
    ("Autodesk Fusion 360 Parametric CAD", "Model exact skeletal carbon spars, gearbox housings, crank linkages, and 2-DOF tail gimbal; extract accurate center of mass and 3x3 rotational inertia tensors."),
    ("Multi-Body Physics Simulation (Gazebo)", "Export rigid bodies and revolute joints into URDF/SDF format; simulate full dynamic equations of motion under gravity, joint friction, and motor torque limits."),
    ("Unsteady Aerodynamic Plugin Integration", "Implement custom Gazebo lift-drag plugins utilizing DeLaurier strip theory with dynamic LEV lift augmentation and wake downwash."),
    ("Central Pattern Generator (CPG) Controls", "Develop ROS/Python phase-locked sinusoidal position controllers for symmetric cruise, differential frequency rolling, and tail pitch stabilization.")
]
for i, (t, d) in enumerate(roadmap_p12):
    c.setFillColor(C_GREEN)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(515, 385 - i * 82, f"•  {t}:")
    c.setFillColor(C_WHITE)
    c.setFont("Helvetica", 8)
    words = d.split()
    line = ""
    y_off = 370 - i * 82
    for w in words:
        if len(line + " " + w) > 65:
            c.drawString(525, y_off, line)
            line = w
            y_off -= 11
        else:
            line += " " + w if line else w
    if line:
        c.drawString(525, y_off, line)

c.showPage()
c.save()
print(f"Successfully generated {pdf_path}")
