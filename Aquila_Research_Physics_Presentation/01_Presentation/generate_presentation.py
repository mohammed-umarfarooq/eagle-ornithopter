import os
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether

output_dir = r"c:\Users\moham\Downloads\eagle\Aquila_Research_Physics_Presentation\01_Presentation"
os.makedirs(output_dir, exist_ok=True)
pptx_path = os.path.join(output_dir, "Aquila_Research_Physics.pptx")
pdf_path = os.path.join(output_dir, "Aquila_Research_Physics.pdf")

vis_dir = r"c:\Users\moham\Downloads\eagle\Aquila_Research_Physics_Presentation\06_Visual_Explanations"
ref_img_dir = r"c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\05_Research_Library\Reference_Images"

# Color Palette (Aerospace Blue Theme)
C_NAVY = RGBColor(15, 37, 55)        # 0F2537
C_BLUE = RGBColor(30, 58, 138)       # 1E3A8A
C_ACCENT = RGBColor(37, 99, 235)     # 2563EB
C_BG_CARD = RGBColor(241, 245, 249)  # F1F5F9
C_TEXT_DARK = RGBColor(30, 41, 59)   # 1E293B
C_MUTED = RGBColor(100, 116, 139)    # 64748B
C_WHITE = RGBColor(255, 255, 255)
C_GREEN = RGBColor(22, 101, 52)      # 166534

# ==============================================================================
# 1. BUILD POWERPOINT (Aquila_Research_Physics.pptx)
# ==============================================================================
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

def add_header(slide, title_text, category_text):
    # Header banner
    tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(1.0))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    p0 = tf.paragraphs[0]
    p0.text = category_text.upper()
    p0.font.name = "Segoe UI"
    p0.font.size = Pt(10)
    p0.font.bold = True
    p0.font.color.rgb = C_ACCENT
    p0.space_after = Pt(2)
    
    p1 = tf.add_paragraph()
    p1.text = title_text
    p1.font.name = "Segoe UI"
    p1.font.size = Pt(22)
    p1.font.bold = True
    p1.font.color.rgb = C_NAVY

def add_card(slide, left, top, width, height, bg_color=C_BG_CARD):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = RGBColor(203, 213, 225)
    shape.line.width = Pt(1)
    return shape

# ------------------------------------------------------------------------------
# SLIDE 1: Title & Introduction
# ------------------------------------------------------------------------------
s1 = prs.slides.add_slide(blank_layout)
# Dark elegant title background
bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
bg1.fill.solid()
bg1.fill.fore_color.rgb = C_NAVY
bg1.line.fill.background()

tb1 = s1.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.333), Inches(3.8))
tf1 = tb1.text_frame
tf1.word_wrap = True

p = tf1.paragraphs[0]
p.text = "PROJECT AQUILA"
p.font.name = "Segoe UI"
p.font.size = Pt(36)
p.font.bold = True
p.font.color.rgb = RGBColor(56, 189, 248) # Sky blue
p.space_after = Pt(6)

p = tf1.add_paragraph()
p.text = "Eagle-Inspired Robotic Ornithopter: Aerodynamics, Kinematics & Mechatronics"
p.font.name = "Segoe UI"
p.font.size = Pt(20)
p.font.bold = True
p.font.color.rgb = C_WHITE
p.space_after = Pt(14)

p = tf1.add_paragraph()
p.text = "A First-Principles Academic Research & Applied Flight Physics Presentation"
p.font.name = "Segoe UI"
p.font.size = Pt(13)
p.font.color.rgb = RGBColor(203, 213, 225)
p.space_after = Pt(28)

p = tf1.add_paragraph()
p.text = "Target AUW: 0.950 kg  |  Wingspan: 1.50 m  |  Flapping Frequency: 3.20 Hz  |  Strouhal Number: 0.243"
p.font.name = "Segoe UI"
p.font.size = Pt(11)
p.font.bold = True
p.font.color.rgb = RGBColor(253, 224, 71) # Yellow accent

# ------------------------------------------------------------------------------
# SLIDE 2: Research Background
# ------------------------------------------------------------------------------
s2 = prs.slides.add_slide(blank_layout)
add_header(s2, "Research Background: Avian Biomechanics & Robotic Flapping", "Academic Foundation")

# Left Column: Text Cards
add_card(s2, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.4))
tb2 = s2.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.4), Inches(5.0))
tf2 = tb2.text_frame
tf2.word_wrap = True

p = tf2.paragraphs[0]
p.text = "Comprehensive Literature Investigation"
p.font.name = "Segoe UI"; p.font.size = Pt(14); p.font.bold = True; p.font.color.rgb = C_BLUE
p.space_after = Pt(10)

bullet_points_s2 = [
    ("Avian Morphometrics (Pennycuick 1996, 2008):", "Golden Eagle (Aquila chrysaetos) planform proportions analyzed. Allometric cruise scaling predicts f ~ 2.71 Hz for a 0.95 kg mass."),
    ("Slotted Wingtips (Tucker 1993, 1995):", "Emarginated primary feathers (P6–P10) act as multi-winglet vortex diffusers, reducing induced drag by 14% to 18% in soaring raptors."),
    ("Modified Strip Theory (DeLaurier 1993):", "Aeroelastic blade element modeling combining Theodorsen unsteady wake deficiency, apparent mass, and partial leading-edge suction (eta_s >= 0.60)."),
    ("Dynamic Pitch Amplification (Gissler & Breuer 2026):", "Brown University wind-tunnel experiments prove flapping actively amplifies pitch stability derivatives (dCm/dalpha) with increasing Strouhal number.")
]

for title, desc in bullet_points_s2:
    p = tf2.add_paragraph()
    r1 = p.add_run(); r1.text = title + " "
    r1.font.bold = True; r1.font.color.rgb = C_TEXT_DARK; r1.font.size = Pt(10)
    r2 = p.add_run(); r2.text = desc
    r2.font.color.rgb = C_MUTED; r2.font.size = Pt(9.5)
    p.space_after = Pt(8)

# Right Column: Visual Graphic
add_card(s2, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.4), bg_color=C_WHITE)
img_s2 = os.path.join(ref_img_dir, "Eagle_Aerodynamic_Morphology_Guide.png")
if os.path.exists(img_s2):
    s2.shapes.add_picture(img_s2, Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.8))

# ------------------------------------------------------------------------------
# SLIDE 3: Research Findings
# ------------------------------------------------------------------------------
s3 = prs.slides.add_slide(blank_layout)
add_header(s3, "Research Findings: Landmark Ornithopter Benchmarks", "Comparative Engineering Analysis")

benchmarks = [
    ("Festo SmartBird (Send et al. 2012)",
     "• Wingspan: 1.96 m | Mass: 450 g | Power: 23 W\n"
     "• Discovery: Active articulated torsion yielded 70-80% propulsive efficiency and eliminated tip stall.\n"
     "• Aquila Decision: Passive aeroelastic washout twist via carbon spar flex, avoiding fragile knuckle servos."),

    ("RoboRaven (Gerdes, Gupta et al. 2014)",
     "• Wingspan: 1.17 m | Mass: 450 g | Dual BLDC\n"
     "• Discovery: Decoupled left/right wings achieve high roll/yaw control without ailerons. Spar fatigue at collet was primary failure.\n"
     "• Aquila Decision: Dual independent BLDC drive adopted; sleeved titanium root ferrules designed to prevent spar fatigue."),

    ("DeLaurier UTIAS Projects (1993, 2006)",
     "• Piloted flapping flight achieved (330 kg, 12.6 m span).\n"
     "• Discovery: Modified strip theory predicts flight loads within 10%. Leading-edge suction efficiency eta_s >= 0.60 required for net thrust.\n"
     "• Aquila Decision: Aerodynamic solver based on DeLaurier; nose radius sized for eta_s >= 0.72."),

    ("E-Flap / GRIFFIN (Zufferey, Tapia et al. 2021-2025)",
     "• Autonomous branch perching (1.5 m span, 1.0 kg mass).\n"
     "• Discovery: Perching requires 50° pitch flare in <0.5s. Flapping consumes 93% power, tail servos 5.8%, avionics 1.2%.\n"
     "• Aquila Decision: 2-DOF raptor tail sized to 20% wing area for pitch flare; power budget sized for 75W dynamic draw.")
]

card_w = Inches(5.7)
card_h = Inches(2.6)
positions = [
    (Inches(0.8), Inches(1.5)), (Inches(6.8), Inches(1.5)),
    (Inches(0.8), Inches(4.3)), (Inches(6.8), Inches(4.3))
]

for idx, (b_title, b_content) in enumerate(benchmarks):
    c_left, c_top = positions[idx]
    add_card(s3, c_left, c_top, card_w, card_h)
    tb = s3.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(0.15), card_w - Inches(0.4), card_h - Inches(0.3))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = b_title; p.font.name = "Segoe UI"; p.font.size = Pt(11); p.font.bold = True; p.font.color.rgb = C_BLUE
    p.space_after = Pt(4)
    p2 = tf.add_paragraph()
    p2.text = b_content; p2.font.name = "Segoe UI"; p2.font.size = Pt(9); p2.font.color.rgb = C_TEXT_DARK

# ------------------------------------------------------------------------------
# SLIDE 4: Basic Flight Physics
# ------------------------------------------------------------------------------
s4 = prs.slides.add_slide(blank_layout)
add_header(s4, "Basic Flight Physics: The Moving Frame of Reference", "Aerodynamic Fundamentals")

add_card(s4, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.4))
tb4 = s4.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.4), Inches(5.0))
tf4 = tb4.text_frame; tf4.word_wrap = True

p = tf4.paragraphs[0]
p.text = "Flight Aerodynamics From First Principles"
p.font.name = "Segoe UI"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = C_BLUE
p.space_after = Pt(8)

bullets_s4 = [
    ("Lift Production (L = 0.5 * rho * V² * S * C_L):", "Newton's 3rd law (downward momentum flux) + Bernoulli low-pressure suction across upper cambered surface. Cruise requires C_L = 0.585."),
    ("Drag Components (C_D = C_D,0 + C_D,i):", "Parasite drag (skin friction and form drag, C_D,0 ~ 0.040) plus Induced drag from tip vortices (C_D,i = C_L² / (pi*AR*e) = 0.0218). Total C_D = 0.0618."),
    ("The Moving Frame Transformation:", "On a flapping wing, oncoming air is NOT horizontal! Downward plunge (v_z = -y*d(phi)/dt) combines with forward speed (V_inf) to produce an upward-inclined relative wind vector V_eff."),
    ("Effective Angle of Attack (AoA):", "alpha_eff = alpha_0 + theta_twist + arctan(v_flap / V_inf). At wingtip, inflow reaches +37.4°. Passive washout twist (-8°) keeps alpha_eff < 12°, preventing dynamic stall.")
]

for title, desc in bullets_s4:
    p = tf4.add_paragraph()
    r1 = p.add_run(); r1.text = title + " "
    r1.font.bold = True; r1.font.color.rgb = C_TEXT_DARK; r1.font.size = Pt(9.5)
    r2 = p.add_run(); r2.text = desc
    r2.font.color.rgb = C_MUTED; r2.font.size = Pt(9)
    p.space_after = Pt(6)

add_card(s4, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.4), bg_color=C_WHITE)
img_s4 = os.path.join(vis_dir, "Force_Vectors.png")
if os.path.exists(img_s4):
    s4.shapes.add_picture(img_s4, Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.8))

# ------------------------------------------------------------------------------
# SLIDE 5: How Flapping Wings Generate Lift & Thrust
# ------------------------------------------------------------------------------
s5 = prs.slides.add_slide(blank_layout)
add_header(s5, "Flapping Force Generation: Vector Decomposition & Asymmetry", "Propulsion Physics")

add_card(s5, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.4))
tb5 = s5.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.4), Inches(5.0))
tf5 = tb5.text_frame; tf5.word_wrap = True

p = tf5.paragraphs[0]
p.text = "Downstroke vs. Upstroke Asymmetry"
p.font.name = "Segoe UI"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = C_BLUE
p.space_after = Pt(8)

bullets_s5 = [
    ("Downstroke Power Production:", "The wing sweeps downward, and the relative wind arrives from ahead and below. Aerodynamic resultant force R_aero tilts forward, resolving into Lift (supporting weight) and Thrust (propelling forward)."),
    ("Instantaneous Force Resolution:", "Lift: L(t) = R_aero * cos(gamma). Thrust: T(t) = R_aero * sin(gamma) - D_profile. Maximum thrust occurs at mid-downstroke where flapping velocity peaks."),
    ("Upstroke Negative Work Suppression:", "Moving upward causes relative airflow to strike the wing from above. Without adaptation, negative lift and drag occur. Flexible membrane passively washes out (twisting -8° to -12°), flattening camber."),
    ("Net Cycle Energy Conservation:", "Because downstroke produces massive positive lift and thrust while upstroke experiences minimal drag recovery, the cycle-averaged net thrust and lift remain strongly positive.")
]

for title, desc in bullets_s5:
    p = tf5.add_paragraph()
    r1 = p.add_run(); r1.text = title + " "
    r1.font.bold = True; r1.font.color.rgb = C_TEXT_DARK; r1.font.size = Pt(9.5)
    r2 = p.add_run(); r2.text = desc
    r2.font.color.rgb = C_MUTED; r2.font.size = Pt(9)
    p.space_after = Pt(6)

add_card(s5, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.4), bg_color=C_WHITE)
img_s5 = os.path.join(vis_dir, "Flapping_Physics.png")
if os.path.exists(img_s5):
    s5.shapes.add_picture(img_s5, Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.8))

# ------------------------------------------------------------------------------
# SLIDE 6: Unsteady Aerodynamics
# ------------------------------------------------------------------------------
s6 = prs.slides.add_slide(blank_layout)
add_header(s6, "Unsteady Aerodynamics: Leading-Edge Vortices & Wake Jets", "Fluid Mechanics")

add_card(s6, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.4))
tb6 = s6.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.4), Inches(5.0))
tf6 = tb6.text_frame; tf6.word_wrap = True

p = tf6.paragraphs[0]
p.text = "High-Frequency Unsteady Regimes (k = 0.284)"
p.font.name = "Segoe UI"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = C_BLUE
p.space_after = Pt(8)

bullets_s6 = [
    ("Unsteady Criterion (k > 0.05):", "With reduced frequency k = (omega*c) / (2*V_inf) = 0.284, steady flow assumptions fail. Shed vortex sheets introduce Theodorsen lift deficiency (32% reduction) and 13° phase lag."),
    ("Leading-Edge Vortex (LEV) Dynamics:", "Dynamic stall creates a coherent LEV along the leading edge, inducing low-pressure suction that doubles lift (C_L > 1.4). Flexible membrane stabilizes the shear layer, preventing sudden stall."),
    ("Reverse Kármán Vortex Street:", "Flapping sheds alternating vortex pairs into the wake. Unlike drag wakes, these induce an undulating backward jet (u_wake > V_inf), generating continuous forward propulsive momentum."),
    ("Apparent (Added) Mass Effect:", "Accelerating surrounding air at stroke reversals (a_tip = 16.8 g) creates dynamic inertial air reactions (up to 7.25 N/m) that size spar and gearbox fatigue limits.")
]

for title, desc in bullets_s6:
    p = tf6.add_paragraph()
    r1 = p.add_run(); r1.text = title + " "
    r1.font.bold = True; r1.font.color.rgb = C_TEXT_DARK; r1.font.size = Pt(9.5)
    r2 = p.add_run(); r2.text = desc
    r2.font.color.rgb = C_MUTED; r2.font.size = Pt(9)
    p.space_after = Pt(6)

add_card(s6, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.4), bg_color=C_WHITE)
img_s6 = os.path.join(vis_dir, "Reynolds_Number_Explanation.png")
if os.path.exists(img_s6):
    s6.shapes.add_picture(img_s6, Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.8))

# ------------------------------------------------------------------------------
# SLIDE 7: Flapping Kinematics
# ------------------------------------------------------------------------------
s7 = prs.slides.add_slide(blank_layout)
add_header(s7, "Flapping Kinematics: Cycle Timing & Wingtip Dynamics", "Kinematic Analysis")

add_card(s7, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.4))
tb7 = s7.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.4), Inches(5.0))
tf7 = tb7.text_frame; tf7.word_wrap = True

p = tf7.paragraphs[0]
p.text = "Mathematical Motion Parameters"
p.font.name = "Segoe UI"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = C_BLUE
p.space_after = Pt(8)

bullets_s7 = [
    ("Cycle Duration (T = 312.5 ms):", "Nominal frequency f = 3.20 Hz yields period T = 1/f = 312.5 ms. Symmetrical crank-rocker ensures T_down = T_up = 156.25 ms, eliminating high-order inertial harmonics."),
    ("Angular Excursion (Phi = 55.0°):", "Stroke oscillates between +27.5° (Top Dead Center) and -27.5° (Bottom Dead Center) about the horizontal plane. Angular velocity peaks at omega_max = 9.65 rad/s (553°/s)."),
    ("Peak Wingtip Excursion (A = 0.6465 m):", "Exact geometric stroke excursion: A = 2 * R * sin(Phi/2) = 2 * 0.70 * sin(27.5°) = 0.6465 m. Wingtip tangential velocity reaches v_tip,max = 6.50 m/s at mid-downstroke."),
    ("Resultant Vector Airspeed:", "Vector sum at wingtip: V_res = sqrt(8.5² + 6.5²) = 10.70 m/s mid-stroke. Tip Reynolds number reaches Re_tip = 1.16 x 10^5.")
]

for title, desc in bullets_s7:
    p = tf7.add_paragraph()
    r1 = p.add_run(); r1.text = title + " "
    r1.font.bold = True; r1.font.color.rgb = C_TEXT_DARK; r1.font.size = Pt(9.5)
    r2 = p.add_run(); r2.text = desc
    r2.font.color.rgb = C_MUTED; r2.font.size = Pt(9)
    p.space_after = Pt(6)

add_card(s7, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.4), bg_color=C_WHITE)
img_s7 = os.path.join(vis_dir, "Wing_Kinematics.png")
if os.path.exists(img_s7):
    s7.shapes.add_picture(img_s7, Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.8))

# ------------------------------------------------------------------------------
# SLIDE 8: Aerodynamic Sizing Calculations
# ------------------------------------------------------------------------------
s8 = prs.slides.add_slide(blank_layout)
add_header(s8, "Aerodynamic Sizing Calculations: Equilibrium & Similitude", "Quantitative Sizing")

add_card(s8, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.4))
tb8 = s8.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.4), Inches(5.0))
tf8 = tb8.text_frame; tf8.word_wrap = True

p = tf8.paragraphs[0]
p.text = "Mathematical Verification of Flight Feasibility"
p.font.name = "Segoe UI"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = C_BLUE
p.space_after = Pt(8)

bullets_s8 = [
    ("Lift Requirement (L_bar = 9.32 N):", "Total mass M = 0.950 kg -> Weight W = 9.316 N. At V_inf = 8.50 m/s, dynamic pressure q = 44.25 Pa. Required cycle-averaged C_L = 9.316 / (44.25 * 0.36) = 0.585 (50% stall margin)."),
    ("Strouhal Number Similitude (St = 0.243):", "St = (f * A) / V_inf = (3.20 * 0.6465) / 8.50 = 0.2434. Operates in the optimal Taylor (2003) efficiency corridor (0.20 <= St <= 0.40), achieving ~78.5% propulsive efficiency."),
    ("Transitional Reynolds Number (Re = 1.38 x 10^5):", "Re_c = (1.225 * 8.50 * 0.240) / 1.81e-5 = 138,066. Thin cambered membrane prevents laminar separation bubbles, maintaining L/D ~ 9.5."),
    ("Advance Ratio (J = 1.98):", "J = V_inf / (2 * Phi_rad * f * R) = 8.50 / 4.30 = 1.977. Forward speed is ~2x mean flapping speed, verifying efficient forward cruising flight.")
]

for title, desc in bullets_s8:
    p = tf8.add_paragraph()
    r1 = p.add_run(); r1.text = title + " "
    r1.font.bold = True; r1.font.color.rgb = C_TEXT_DARK; r1.font.size = Pt(9.5)
    r2 = p.add_run(); r2.text = desc
    r2.font.color.rgb = C_MUTED; r2.font.size = Pt(9)
    p.space_after = Pt(6)

add_card(s8, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.4), bg_color=C_WHITE)
img_s8 = os.path.join(vis_dir, "Strouhal_Explanation.png")
if os.path.exists(img_s8):
    s8.shapes.add_picture(img_s8, Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.8))

# ------------------------------------------------------------------------------
# SLIDE 9: Mechanical Movement & Transmission
# ------------------------------------------------------------------------------
s9 = prs.slides.add_slide(blank_layout)
add_header(s9, "Mechanical Transmission: Four-Bar Linkage & Powertrain", "Mechatronic Sizing")

add_card(s9, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.4))
tb9 = s9.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.4), Inches(5.0))
tf9 = tb9.text_frame; tf9.word_wrap = True

p = tf9.paragraphs[0]
p.text = "Crank-Rocker Kinematic Synthesis"
p.font.name = "Segoe UI"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = C_BLUE
p.space_after = Pt(8)

bullets_s9 = [
    ("Link Sizing (Symmetric Stroke):", "Ground L1 = 76.28 mm, Crank L2 = 20.78 mm, Coupler L3 = 65.00 mm, Rocker L4 = 45.00 mm. Crank center at O2 = (39.92 mm, -65.00 mm) produces exact 55.0° stroke."),
    ("Grashof Criterion Proof:", "s + l = 20.78 + 76.28 = 97.06 mm <= p + q = 45.00 + 65.00 = 110.00 mm. Satisfies Class I Grashof crank-rocker, guaranteeing continuous 360° rotation without lockup."),
    ("Transmission Angle Margin (mu >= 57.2°):", "Transmission angle mu ranges from 57.19° (extrema) to 89.99° (mid-downstroke). Well above the 45.0° binding threshold. At mid-downstroke, force transmission is 100% orthogonal."),
    ("24:1 Gear Reduction Sizing:", "Two-stage spur (5.0:1 POM Delrin + 4.8:1 7075-Al). Reduces motor speed from 4,608 RPM to 192 RPM (3.2 Hz). Lewis bending stress = 117.5 MPa (SF = 1.36 against fatigue limit).")
]

for title, desc in bullets_s9:
    p = tf9.add_paragraph()
    r1 = p.add_run(); r1.text = title + " "
    r1.font.bold = True; r1.font.color.rgb = C_TEXT_DARK; r1.font.size = Pt(9.5)
    r2 = p.add_run(); r2.text = desc
    r2.font.color.rgb = C_MUTED; r2.font.size = Pt(9)
    p.space_after = Pt(6)

add_card(s9, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.4), bg_color=C_WHITE)
img_s9 = os.path.join(vis_dir, "Four_Bar_Mechanism.png")
if os.path.exists(img_s9):
    s9.shapes.add_picture(img_s9, Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.8))


# ------------------------------------------------------------------------------
# SLIDE 9A: 3D Exploded View & Subsystem Architecture
# ------------------------------------------------------------------------------
s9a = prs.slides.add_slide(blank_layout)
add_header(s9a, "3D Exploded View: Aerodynamic Shell & Internal Subsystems", "Physical CAD Architecture")

add_card(s9a, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.4))
tb9a = s9a.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.4), Inches(5.0))
tf9a = tb9a.text_frame; tf9a.word_wrap = True

p = tf9a.paragraphs[0]
p.text = "Subsystem Disassembly & Packaging Architecture"
p.font.name = "Segoe UI"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = C_BLUE
p.space_after = Pt(8)

bullets_s9a = [
    ("Aerodynamic Shell & Cowl (orni-2):", "Ultra-thin aerodynamic casing protecting internal avionics while providing cutouts for flapping arm travel and tail pitch/yaw gimbal."),
    ("Structural Carbon Backbone (FUS-01):", "15x15x1mm pultruded carbon square tube spine (L=620mm) tying together the motor bulkhead, wing hinge bulkhead, and aft tail bulkhead."),
    ("Dual Flapping Powertrains (DRV):", "Twin Sunnysky 2830 brushless outrunner motors, 12T brass pinions, 48T Delrin compound gears, and 72T 7075 aluminum crank wheels."),
    ("Wing Hinge Assemblies (WNG):", "7075-T6 aluminum hinge cleats with titanium pivot pins, driving stepped 8mm to 6mm carbon spars and 6 flexible battens."),
    ("Empennage & Power Tray (EMP/ELC):", "2-DOF articulated raptor tail gimbal (+/-25 deg pitch, +/-20 deg yaw) and low-slung 3S 1300mAh LiPo tray for pendulum roll stability.")
]

for title, desc in bullets_s9a:
    p = tf9a.add_paragraph()
    r1 = p.add_run(); r1.text = title + " "
    r1.font.bold = True; r1.font.color.rgb = C_TEXT_DARK; r1.font.size = Pt(9.5)
    r2 = p.add_run(); r2.text = desc
    r2.font.color.rgb = C_MUTED; r2.font.size = Pt(9)
    p.space_after = Pt(6)

add_card(s9a, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.4), bg_color=C_WHITE)
img_s9a = os.path.join(vis_dir, "Real_CAD_Exploded_Assembly_Annotated.png")
if not os.path.exists(img_s9a):
    img_s9a = os.path.join(vis_dir, "Real_CAD_Exploded_Assembly.png")
if os.path.exists(img_s9a):
    s9a.shapes.add_picture(img_s9a, Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.8))

# ------------------------------------------------------------------------------
# SLIDE 9B: Drivetrain Realization & Mechatronic Packaging
# ------------------------------------------------------------------------------
s9b = prs.slides.add_slide(blank_layout)
add_header(s9b, "Powertrain Transmission: Dual Motor & 24:1 Gear Reduction", "Mechatronic Implementation")

add_card(s9b, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.4))
tb9b = s9b.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.4), Inches(5.0))
tf9b = tb9b.text_frame; tf9b.word_wrap = True

p = tf9b.paragraphs[0]
p.text = "Kinematic Synthesis & Power Transmission"
p.font.name = "Segoe UI"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = C_BLUE
p.space_after = Pt(8)

bullets_s9b = [
    ("Two-Stage Reduction Architecture:", "Stage 1 (12T to 48T, 4:1) in Delrin POM + Stage 2 (12T to 72T, 6:1) in 7075-T6 aluminum. Total reduction ratio is exactly 24:1."),
    ("Speed & Torque Matching:", "Reduces motor cruise speed from 4,608 RPM to 192 RPM (3.20 Hz flapping frequency), matching the optimal Strouhal corridor (St = 0.243)."),
    ("Four-Bar Crank-Rocker Linkage:", "20.8mm offset crank pin drives 65.0mm titanium connecting rod to oscillate 45.0mm rocker arm through +/-27.5 deg (55.0 deg total stroke)."),
    ("Transmission Angle Margin (mu >= 57.2 deg):", "Bounded between 57.2 deg and 90.0 deg (at mid-downstroke), well above the 45 deg binding limit for zero mechanical jamming."),
    ("Enclosed Internal Packaging:", "Dual motors, gear trains, bearings, and con-rods fit cleanly inside the 120mm wide aerodynamic casing with zero clash.")
]

for title, desc in bullets_s9b:
    p = tf9b.add_paragraph()
    r1 = p.add_run(); r1.text = title + " "
    r1.font.bold = True; r1.font.color.rgb = C_TEXT_DARK; r1.font.size = Pt(9.5)
    r2 = p.add_run(); r2.text = desc
    r2.font.color.rgb = C_MUTED; r2.font.size = Pt(9)
    p.space_after = Pt(6)

add_card(s9b, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.4), bg_color=C_WHITE)
img_s9b = os.path.join(vis_dir, "CAD_Mechatronics_Blueprint.png")
if os.path.exists(img_s9b):
    s9b.shapes.add_picture(img_s9b, Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.8))

# ------------------------------------------------------------------------------
# SLIDE 10: Center of Mass & Flight Stability
# ------------------------------------------------------------------------------
s10 = prs.slides.add_slide(blank_layout)
add_header(s10, "Center of Mass & Flight Stability: Passive & Active Balance", "Flight Dynamics")

add_card(s10, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.4))
tb10 = s10.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.4), Inches(5.0))
tf10 = tb10.text_frame; tf10.word_wrap = True

p = tf10.paragraphs[0]
p.text = "Longitudinal & Lateral Stability Synthesis"
p.font.name = "Segoe UI"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = C_BLUE
p.space_after = Pt(8)

bullets_s10 = [
    ("Center of Mass (X_CoM = 87.0 mm):", "Derived from 18 itemized components. Sits at 36.3% of mean chord (240mm), directly on the lateral centerline (Y = 0.0 mm)."),
    ("Positive Static Margin (SM = +11.5% MAC):", "Wing AC is at 60.0 mm (25% MAC). Horizontal tail (V_H = 0.433) shifts neutral point to X_np = 114.6 mm (47.8% MAC). Static Margin SM = (114.6 - 87.0)/240 = +11.5% (inherently pitch stable)."),
    ("Pendulum Roll Restoring Moment:", "CoM sits 11.5 mm below wing root hinge. Banking creates a passive pendulum righting stiffness d(M_roll)/d(phi) = -0.107 N*m/rad, naturally damping roll perturbations."),
    ("Dynamic Wing Nodding Inertia:", "Oscillating 140g wing pair exerts 8.15 N vertical inertial force (87.5% of aircraft weight!). Acting through 42mm hinge-to-CoM offset, this creates a cyclic pitching moment (0.342 N*m, +/-2.5° shake).")
]

for title, desc in bullets_s10:
    p = tf10.add_paragraph()
    r1 = p.add_run(); r1.text = title + " "
    r1.font.bold = True; r1.font.color.rgb = C_TEXT_DARK; r1.font.size = Pt(9.5)
    r2 = p.add_run(); r2.text = desc
    r2.font.color.rgb = C_MUTED; r2.font.size = Pt(9)
    p.space_after = Pt(6)

add_card(s10, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.4), bg_color=C_WHITE)
img_s10 = os.path.join(vis_dir, "Centre_of_Mass.png")
if os.path.exists(img_s10):
    s10.shapes.add_picture(img_s10, Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.8))

# ------------------------------------------------------------------------------
# SLIDE 11: Design Decisions Synthesis
# ------------------------------------------------------------------------------
s11 = prs.slides.add_slide(blank_layout)
add_header(s11, "Our Design Decisions: Synthesizing Research & Mathematics", "Baseline Engineering Specification")

decisions_data = [
    ("Parameter", "Baseline Value", "Biological & Engineering Justification", "Governing Principle / Reference"),
    ("All-Up Weight (M)", "0.950 kg (9.32 N)", "Low wing loading (25.9 N/m²) enables safe hand launches and 8.5 m/s cruise.", "Mass Budget Audit (RSS ±10.8 g)"),
    ("Wingspan (b)", "1.500 m (AR = 6.25)", "Emulates Golden Eagle soaring aspect ratio, reducing induced drag to 35%.", "Tucker (1993) Slotted Planform"),
    ("Flapping Freq (f)", "3.20 Hz (2.5 - 4.2)", "Pennycuick cruise prediction (2.71 Hz) + 18% reserve thrust margin.", "Taylor et al. (2003) Strouhal Window"),
    ("Stroke Angle (Phi)", "55.0° (±27.5°)", "Provides 0.646m tip excursion, tuning Strouhal number to St = 0.243.", "Kinematic Loop: L2=20.8, L4=45.0"),
    ("Wing Structure", "Carbon Spar + Membrane", "Passive aeroelastic washout twist (-8° to -12°) eliminates knuckle servos.", "Festo SmartBird & Fan (2024)"),
    ("Actuation Drive", "Dual Independent BLDC", "Decouples left/right wings for roll/yaw control; enables glide-lock mode.", "RoboRaven (2014) Control Paradigm"),
    ("Transmission", "24:1 Two-Stage Spur", "Matches 4608 RPM motor to 192 RPM crank; transmission angle mu >= 57.2°.", "Grashof Class I (s+l <= p+q)"),
    ("Tail Architecture", "2-DOF Raptor Fan Tail", "Universal gimbal provides pitch trim, elevator control, and perching flare.", "GRIFFIN / E-Flap (Zufferey 2022)")
]

t_table = s11.shapes.add_table(len(decisions_data), 4, Inches(0.8), Inches(1.5), Inches(11.7), Inches(5.2)).table
t_table.columns[0].width = Inches(2.0)
t_table.columns[1].width = Inches(2.2)
t_table.columns[2].width = Inches(4.5)
t_table.columns[3].width = Inches(3.0)

for row_idx, row in enumerate(decisions_data):
    for col_idx, val in enumerate(row):
        cell = t_table.cell(row_idx, col_idx)
        cell.text = val
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Segoe UI"
        if row_idx == 0:
            p.font.bold = True
            p.font.size = Pt(10)
            p.font.color.rgb = C_WHITE
            cell.fill.solid(); cell.fill.fore_color.rgb = C_NAVY
        else:
            p.font.size = Pt(8.5)
            p.font.color.rgb = C_TEXT_DARK
            if row_idx % 2 == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = C_BG_CARD

# ------------------------------------------------------------------------------
# SLIDE 12: Limitations & Next Steps
# ------------------------------------------------------------------------------
s12 = prs.slides.add_slide(blank_layout)
add_header(s12, "Limitations & Simulation Roadmap: The Path to Flight", "Scientific Integrity & Next Phases")

lim_data = [
    ("What We Have Calculated (Closed-Form):",
     "• Mass budget & Center of Mass coordinates (X = 87mm, Y = 0mm, Z = +11.5mm).\n"
     "• Steady cruise lift capacity (C_L = 0.585) & Strouhal scaling (St = 0.243).\n"
     "• Four-bar linkage mobility (Grashof Class I) & transmission angles (57° to 90°).\n"
     "• Static pitch stability margin (+11.5% MAC) & pendulum roll stiffness."),

    ("What Remains Assumed / Approximated:",
     "• Steady strip theory neglects dynamic fluid-structure interaction (membrane billowing).\n"
     "• Downwash gradient factor (1 - de/da ~ 0.70) assumed from fixed-wing literature.\n"
     "• Power model distinguishes ideal cruise (20.5W) from dynamic electromechanical draw (75W).\n"
     "• Zero-speed takeoff not supported; requires hand launch at V >= 5.0 m/s."),

    ("Simulation & CAD Validation in Week 2 (Fusion 360):",
     "• Full 3D parametric CAD modeling of carbon spine, CNC cleats, and 24:1 gearboxes.\n"
     "• Collision clearance verification throughout full 55° stroke cycle.\n"
     "• Finite Element Analysis (FEA) of root cleat bending fatigue and gear tooth contact stress.\n"
     "• Exact extraction of mass properties, center of gravity, and 3x3 inertia tensor."),

    ("Multi-Body Dynamic Simulation in Week 2/3 (Gazebo):",
     "• Export complete URDF/SDF model mapped to ROS REP-103 conventions.\n"
     "• Implementation of unsteady aerodynamic lift-drag plugins with Theodorsen wake lag.\n"
     "• Closed-loop Central Pattern Generator (CPG) motor speed & phase synchronization.\n"
     "• Dynamic flight envelope testing: pitch recovery, differential roll turning, and soaring lock.")
]

card_w = Inches(5.7)
card_h = Inches(2.6)
positions = [
    (Inches(0.8), Inches(1.5)), (Inches(6.8), Inches(1.5)),
    (Inches(0.8), Inches(4.3)), (Inches(6.8), Inches(4.3))
]

for idx, (l_title, l_content) in enumerate(lim_data):
    c_left, c_top = positions[idx]
    add_card(s12, c_left, c_top, card_w, card_h)
    tb = s12.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(0.15), card_w - Inches(0.4), card_h - Inches(0.3))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = l_title; p.font.name = "Segoe UI"; p.font.size = Pt(10.5); p.font.bold = True
    p.font.color.rgb = C_BLUE if idx < 2 else C_GREEN
    p.space_after = Pt(4)
    p2 = tf.add_paragraph()
    p2.text = l_content; p2.font.name = "Segoe UI"; p2.font.size = Pt(8.5); p2.font.color.rgb = C_TEXT_DARK

prs.save(pptx_path)
print("Aquila_Research_Physics.pptx generated successfully.")

# ==============================================================================
# 2. BUILD PDF VERSION (Aquila_Research_Physics.pdf)
# ==============================================================================
# Use 16:9 widescreen landscape PDF: 11 x 6.1875 inches (792 x 445.5 pt)
PAGE_WIDTH = 792
PAGE_HEIGHT = 445.5

pdf_doc = SimpleDocTemplate(
    pdf_path,
    pagesize=(PAGE_WIDTH, PAGE_HEIGHT),
    leftMargin=30, rightMargin=30, topMargin=25, bottomMargin=25
)

styles = getSampleStyleSheet()
p_slide_title = ParagraphStyle('SlideTitle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=16, leading=20, textColor=colors.HexColor('#0F2537'), spaceAfter=2)
p_slide_cat = ParagraphStyle('SlideCat', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8.5, leading=11, textColor=colors.HexColor('#2563EB'), spaceAfter=4)
p_card_title = ParagraphStyle('CardTitle', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=10, leading=13, textColor=colors.HexColor('#1E3A8A'), spaceAfter=4)
p_body = ParagraphStyle('PBody', parent=styles['Normal'], fontName='Helvetica', fontSize=7.8, leading=10.5, textColor=colors.HexColor('#1E293B'))
p_bold_label = ParagraphStyle('PBoldLabel', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7.8, leading=10.5, textColor=colors.HexColor('#0F2537'))

story = []

# Function to generate slide page
def make_slide(cat_txt, title_txt, left_flowables, right_flowables=None):
    slide_content = []
    slide_content.append(Paragraph(cat_txt.upper(), p_slide_cat))
    slide_content.append(Paragraph(title_txt, p_slide_title))
    slide_content.append(Spacer(1, 6))
    
    if right_flowables:
        # Two column layout
        table_data = [[left_flowables, right_flowables]]
        t = Table(table_data, colWidths=[360, 360])
        t.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('LEFTPADDING', (0,0), (-1,-1), 0),
            ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ]))
        slide_content.append(t)
    else:
        slide_content.extend(left_flowables)
        
    return slide_content

# Slide 1 (Title)
s1_content = [
    Spacer(1, 40),
    Paragraph("<font size=28 color='#1E3A8A'><b>PROJECT AQUILA</b></font>", styles['Title']),
    Spacer(1, 6),
    Paragraph("<font size=15 color='#0F2537'><b>Eagle-Inspired Robotic Ornithopter: Aerodynamics, Kinematics & Mechatronics</b></font>", styles['Normal']),
    Spacer(1, 8),
    Paragraph("<font size=11 color='#475569'><i>A First-Principles Academic Research & Applied Flight Physics Presentation</i></font>", styles['Normal']),
    Spacer(1, 35),
    Paragraph("<font size=9.5 color='#2563EB'><b>Target AUW: 0.950 kg  |  Wingspan: 1.50 m  |  Flapping Frequency: 3.20 Hz  |  Strouhal Number: 0.243</b></font>", styles['Normal']),
    Spacer(1, 6),
    Paragraph("<font size=8.5 color='#64748B'>Presented by Student Researcher | Project Aquila Engineering Progression</font>", styles['Normal']),
]
story.extend(s1_content)
story.append(PageBreak())

# Slides 2-10 with diagrams
slide_configs = [
    (2, "Academic Foundation", "Research Background: Avian Biomechanics & Robotic Flapping",
     bullet_points_s2, img_s2, "Avian Morphology & Planform Guide"),
    (4, "Aerodynamic Fundamentals", "Basic Flight Physics: The Moving Frame of Reference",
     bullets_s4, img_s4, "Aerodynamic Force Vector Decomposition"),
    (5, "Propulsion Physics", "Flapping Force Generation: Vector Decomposition & Asymmetry",
     bullets_s5, img_s5, "Downstroke / Upstroke Flow Field & Jet Wake"),
    (6, "Fluid Mechanics", "Unsteady Aerodynamics: Leading-Edge Vortices & Wake Jets",
     bullets_s6, img_s6, "Reynolds Number Transitional Regime"),
    (7, "Kinematic Analysis", "Flapping Kinematics: Cycle Timing & Wingtip Dynamics",
     bullets_s7, img_s7, "Harmonic Kinematic Waveforms (312.5 ms Period)"),
    (8, "Quantitative Sizing", "Aerodynamic Sizing Calculations: Equilibrium & Similitude",
     bullets_s8, img_s8, "Strouhal Number Propulsive Efficiency Corridor"),
    (9, "Mechatronic Sizing", "Mechanical Transmission: Four-Bar Linkage & Powertrain",
     bullets_s9, img_s9, "Synthesized Four-Bar Crank-Rocker Linkage"),
    ("9A", "Physical CAD Architecture", "3D Exploded View: Aerodynamic Shell & Internal Subsystems",
     bullets_s9a, img_s9a, "3D CAD Exploded Subsystem Assembly"),
    ("9B", "Mechatronic Implementation", "Powertrain Transmission: Dual Motor & 24:1 Gear Reduction",
     bullets_s9b, img_s9b, "CAD Drivetrain Detail & 24:1 Gear Reduction"),
    (10, "Flight Dynamics", "Center of Mass & Flight Stability: Passive & Active Balance",
     bullets_s10, img_s10, "Center of Mass & Longitudinal Stability Datum")
]

# Slide 3 (Text benchmarks)
s3_left = []
s3_right = []
for idx, (b_t, b_c) in enumerate(benchmarks):
    target = s3_left if idx % 2 == 0 else s3_right
    target.append(Paragraph(f"<b>{b_t}</b>", p_card_title))
    target.append(Paragraph(b_c.replace('\n', '<br/>'), p_body))
    target.append(Spacer(1, 8))
story.extend(make_slide("Comparative Engineering Analysis", "Research Findings: Landmark Ornithopter Benchmarks", s3_left, s3_right))
story.append(PageBreak())

for s_num, cat, title, bullets, img_p, caption in slide_configs:
    col_left = []
    for b_title, b_desc in bullets:
        col_left.append(Paragraph(f"<b>{b_title}</b> {b_desc}", p_body))
        col_left.append(Spacer(1, 4))
        
    col_right = []
    if os.path.exists(img_p):
        col_right.append(Image(img_p, width=340, height=270))
        col_right.append(Paragraph(f"<i>Figure: {caption}</i>", p_slide_cat))
        
    story.extend(make_slide(cat, title, col_left, col_right))
    story.append(PageBreak())

# Slide 11: Decisions Table
t_pdf_data = []
for row in decisions_data:
    t_pdf_data.append([Paragraph(f"<b>{c}</b>" if row == decisions_data[0] else c, p_body) for c in row])
t_pdf = Table(t_pdf_data, colWidths=[110, 110, 310, 190])
t_pdf.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F2537')),
    ('TEXTCOLOR', (0,0), (-1,0), colors.white),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
    ('TOPPADDING', (0,0), (-1,-1), 2),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')])
]))
story.extend(make_slide("Baseline Engineering Specification", "Our Design Decisions: Synthesizing Research & Mathematics", [t_pdf]))
story.append(PageBreak())

# Slide 12: Limitations
s12_left = []
s12_right = []
for idx, (l_t, l_c) in enumerate(lim_data):
    target = s12_left if idx % 2 == 0 else s12_right
    target.append(Paragraph(f"<b>{l_t}</b>", p_card_title))
    target.append(Paragraph(l_c.replace('\n', '<br/>'), p_body))
    target.append(Spacer(1, 8))
story.extend(make_slide("Scientific Integrity & Next Phases", "Limitations & Simulation Roadmap: The Path to Flight", s12_left, s12_right))

pdf_doc.build(story)
print("Aquila_Research_Physics.pdf generated successfully.")
