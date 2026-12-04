r"""
Generate high-fidelity engineering diagram of the Eagle Ornithopter Flapping Movement Stages.
Outputs: c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals\Movement_Stages.png
"""
import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch, Circle, Wedge, Polygon, Rectangle, Arc
import matplotlib.patheffects as pe

output_dir = r"c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals"
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, "Movement_Stages.png")

# Set up figure with high resolution
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'
fig = plt.figure(figsize=(24, 15), dpi=300, facecolor='#f8f9fa')

# Colors
c_chassis = '#2b2d42'
c_spar = '#1a1a24'
c_membrane = '#d8f3dc'
c_edge = '#2d6a4f'
c_vec_vinf = '#0077b6'
c_vec_vflap = '#e63946'
c_vec_veff = '#7209b7'
c_vec_lift = '#2a9d8f'
c_vec_thrust = '#f77f00'
c_dim = '#023e8a'

# ==============================================================================
# HEADER
# ==============================================================================
ax_head = fig.add_axes([0.02, 0.93, 0.96, 0.06])
ax_head.axis('off')
ax_head.add_patch(Rectangle((0, 0), 1, 1, facecolor='#1d3557', edgecolor='#0d1b2a', lw=1.5, zorder=1))
ax_head.text(0.02, 0.65, "EAGLE FLAPPING KINEMATICS — THREE MOVEMENT STAGES & FLIGHT DYNAMICS",
             color='white', fontsize=16, fontweight='bold', va='center', zorder=2)
ax_head.text(0.02, 0.25, "STROKE AMPLITUDE \u03a6 = 55.0\u00b0 (\u00b127.5\u00b0)  |  FREQUENCY f = 3.20 Hz (T = 312.5 ms)  |  SYMMETRIC DOWNSTROKE/UPSTROKE (Td = Tu = 156.25 ms)",
             color='#a8dadc', fontsize=10, fontweight='bold', va='center', zorder=2)
ax_head.text(0.98, 0.50, "KINEMATIC & AERODYNAMIC VECTOR ANALYSIS",
             color='#f1faee', fontsize=11, fontweight='bold', ha='right', va='center', zorder=2)

# ==============================================================================
# STAGE 1, 2, 3 DEFINITIONS
# ==============================================================================
# Left 3 Columns: Panels for Stage 1, Stage 2, Stage 3 (width 0.28 each)
# Panel 1: Upper Position (+27.5 deg) at t = 0 ms (Top Dead Center)
# Panel 2: Middle Position (0.0 deg) at t = 78.1 ms (Mid-Downstroke, Peak Velocity)
# Panel 3: Lower Position (-27.5 deg) at t = 156.3 ms (Bottom Dead Center)
# Bottom Panel: Kinematic Waveforms (Angle, Velocity, Acceleration, Torque) across the cycle

stages_info = [
    {
        "title": "STAGE 1: UPPER POSITION (+27.5\u00b0)",
        "subtitle": "Top Dead Center (TDC) | t = 0.0 ms (or 312.5 ms)\nStart of Downstroke / End of Upstroke",
        "angle": 27.5,
        "crank_ang": 90.0,
        "omega": 0.0,
        "alpha": -194.1,
        "v_tip": 0.0,
        "phase": "Stroke Reversal (Max Potential Energy)",
        "aero_desc": "Zero flapping velocity (V_flap = 0)\nV_eff = V_\u221e (Pure forward speed \u2248 11.5 m/s)\nWing decelerated to rest; initiates rapid\ndownward acceleration (\u03b1 = -194 rad/s\u00b2).\nFeathers primed for positive downstroke bite.",
        "color_theme": "#457b9d"
    },
    {
        "title": "STAGE 2: MIDDLE HORIZONTAL POSITION (0.0\u00b0)",
        "subtitle": "Mid-Downstroke (Peak Power) | t = 78.1 ms\nMaximum Flapping Velocity & Aerodynamic Thrust",
        "angle": 0.0,
        "crank_ang": 180.0,
        "omega": -9.65,
        "alpha": 0.0,
        "v_tip": 8.20,
        "phase": "Peak Kinetic Energy & Max Thrust Generation",
        "aero_desc": "Peak downward velocity (V_flap = 8.2 m/s at tip)\nV_eff tilted upward-rearward (\u03b3 \u2248 35.5\u00b0)\nEffective AoA \u03b1_eff produces forward-tilted\naerodynamic resultant: LIFT + THRUST.\nPrimary propulsive stroke of eagle flight.",
        "color_theme": "#e63946"
    },
    {
        "title": "STAGE 3: LOWER POSITION (-27.5\u00b0)",
        "subtitle": "Bottom Dead Center (BDC) | t = 156.3 ms\nEnd of Downstroke / Start of Upstroke",
        "angle": -27.5,
        "crank_ang": 270.0,
        "omega": 0.0,
        "alpha": 194.1,
        "v_tip": 0.0,
        "phase": "Stroke Reversal (Max Flexure & Washout)",
        "aero_desc": "Zero flapping velocity (V_flap = 0)\nPeak upward acceleration (\u03b1 = +194 rad/s\u00b2)\nPassive aeroelastic twist flexes trailing edge\nupward, shedding vortex & reducing AoA\nfor low-drag, low-resistance upstroke.",
        "color_theme": "#2a9d8f"
    }
]

# Draw the 3 Stage Panels
for i, stage in enumerate(stages_info):
    ax_x = 0.02 + i * 0.32
    ax = fig.add_axes([ax_x, 0.28, 0.30, 0.63], facecolor='#ffffff')
    ax.set_aspect('equal')
    ax.set_xlim(-95, 95)
    ax.set_ylim(-65, 65)
    ax.grid(True, linestyle='--', color='#e2e8f0', alpha=0.6, zorder=0)

    # Sub-panel Header
    ax.add_patch(Rectangle((-95, 52), 190, 13, facecolor=stage["color_theme"], edgecolor='none', zorder=1))
    ax.text(0, 58.5, stage["title"], color='white', fontsize=11, fontweight='bold', ha='center', va='center', zorder=2)
    ax.text(0, 46, stage["subtitle"], color='#1e293b', fontsize=7.5, fontweight='bold', ha='center', va='center', zorder=2)

    # Central Fuselage Silhouette
    fuse_x = [-12, -15, -15, -10, 0, 10, 15, 15, 12]
    fuse_y = [20, 10, -15, -25, -30, -25, -15, 10, 20]
    ax.fill(fuse_x, fuse_y, facecolor='#334155', edgecolor='#0f172a', lw=1.5, zorder=3)
    ax.plot([0, 0], [-35, 25], color='#e63946', linestyle='-.', lw=1.0, zorder=4)
    ax.text(0, -20, "FUSELAGE", color='white', fontsize=6, fontweight='bold', ha='center')

    # Reference Horizontal Line
    ax.plot([-85, 85], [0, 0], color='#94a3b8', linestyle=':', lw=1.2, zorder=2)

    # Wing Hinge Points O4 (Left and Right)
    hinge_offset = 15.0
    ax.scatter([-hinge_offset, hinge_offset], [0, 0], s=60, facecolor='#2a9d8f', edgecolor='black', lw=1.5, zorder=6)

    # Wing Geometry
    wing_span = 70.0
    wing_ang = stage["angle"]
    rad = np.radians(wing_ang)

    for side, sign in [('Left', -1), ('Right', 1)]:
        # Hinge root
        hx = sign * hinge_offset
        hy = 0.0

        # Wing tip
        tx = hx + sign * wing_span * np.cos(rad)
        ty = hy + wing_span * np.sin(rad)

        # Draw Wing Membrane (Aerodynamic surface with eagle camber)
        # Trailing edge offset
        chord_root = 18.0
        chord_tip = 8.0
        te_root_x = hx
        te_root_y = hy - chord_root * 0.4
        te_tip_x = tx - sign * 4.0
        te_tip_y = ty - chord_tip * 0.5

        membrane_x = [hx, tx, te_tip_x, te_root_x]
        membrane_y = [hy, ty, te_tip_y, te_root_y]
        ax.fill(membrane_x, membrane_y, facecolor='#bbf7d0', edgecolor='#16a34a', lw=1.2, alpha=0.6, zorder=4)

        # Draw Main Spar (Carbon Fiber Tube)
        ax.plot([hx, tx], [hy, ty], color='#0f172a', lw=5.0, zorder=5)
        # Spar cap
        ax.scatter([tx], [ty], s=35, facecolor='#dc2626', edgecolor='black', zorder=6)

        # Draw Ghosted Stroke Range (Arcs)
        if sign > 0:
            arc = Arc((hx, hy), wing_span*2, wing_span*2, angle=0, theta1=-27.5, theta2=27.5,
                      color='#94a3b8', linestyle='--', lw=1.2, zorder=2)
            ax.add_patch(arc)

    # Angle Indicator Arc
    if abs(wing_ang) > 0.1:
        arc_ang = Arc((hinge_offset, 0), 45, 45, angle=0,
                      theta1=0 if wing_ang > 0 else wing_ang,
                      theta2=wing_ang if wing_ang > 0 else 0,
                      color='#dc2626', lw=2.0, zorder=7)
        ax.add_patch(arc_ang)
        ax.text(hinge_offset + 26, wing_ang * 0.5, f"{'+' if wing_ang > 0 else ''}{wing_ang}\u00b0",
                color='#dc2626', fontsize=9.5, fontweight='bold', va='center')
    else:
        ax.text(hinge_offset + 26, 3, "0.0\u00b0 (Horizontal)", color='#dc2626', fontsize=8.5, fontweight='bold')

    # Kinematic Movement Vector (Arrow at Right Wing Tip)
    r_tx = hinge_offset + wing_span * np.cos(rad)
    r_ty = wing_span * np.sin(rad)

    if stage["omega"] < -0.1: # Downward movement
        ax.annotate('', xy=(r_tx, r_ty - 16), xytext=(r_tx, r_ty),
                    arrowprops=dict(facecolor='#dc2626', edgecolor='#991b1b', width=3, headwidth=8, headlength=8), zorder=8)
        ax.text(r_tx + 3, r_ty - 8, f"V_flap\n{stage['v_tip']:.1f} m/s", color='#dc2626', fontsize=7.5, fontweight='bold', va='center')
    elif stage["omega"] > 0.1:
        ax.annotate('', xy=(r_tx, r_ty + 16), xytext=(r_tx, r_ty),
                    arrowprops=dict(facecolor='#0284c7', edgecolor='#0369a1', width=3, headwidth=8, headlength=8), zorder=8)
        ax.text(r_tx + 3, r_ty + 8, f"V_flap\n{stage['v_tip']:.1f} m/s", color='#0284c7', fontsize=7.5, fontweight='bold', va='center')
    else: # Reversal points
        ax.text(r_tx + 2, r_ty, "V_flap = 0\n(Reversal)", color='#64748b', fontsize=7, fontweight='bold', va='center')

    # Crank-Rocker Inset Mechanism (Miniature schematic at bottom of panel)
    crank_y = -42
    # Crank wheel
    ax.add_patch(Circle((0, crank_y), 9, facecolor='#f1f5f9', edgecolor='#64748b', lw=1.2, linestyle=':', zorder=3))
    # Crank pin at crank_ang
    c_rad = np.radians(stage["crank_ang"])
    cpx = 9 * np.cos(c_rad)
    cpy = crank_y + 9 * np.sin(c_rad)
    ax.plot([0, cpx], [crank_y, cpy], color='#e63946', lw=2.5, zorder=4)
    ax.scatter([cpx], [cpy], s=25, facecolor='#e63946', zorder=5)
    ax.scatter([0], [crank_y], s=20, facecolor='#1e293b', zorder=5)
    ax.text(0, -56, f"Crank Angle: \u03b8_c = {stage['crank_ang']:.0f}\u00b0",
            color='#1e293b', fontsize=7, fontweight='bold', ha='center')

    # Aerodynamic Airfoil Velocity Triangle & Forces (Enlarged Detail in top right corner of panel)
    inset_ax = ax.inset_axes([0.48, 0.60, 0.48, 0.34], facecolor='#ffffff')
    inset_ax.set_xlim(-15, 25)
    inset_ax.set_ylim(-15, 22)
    inset_ax.axis('off')
    inset_ax.add_patch(Rectangle((-15, -15), 40, 37, facecolor='#f8fafc', edgecolor='#cbd5e1', lw=0.8, zorder=1))

    # Airfoil profile (Cambered thin eagle profile)
    af_x = np.linspace(-10, 10, 40)
    af_camber = 2.0 * (1 - (af_x / 10)**2) * (af_x > -10)
    inset_ax.plot(af_x, af_camber, color='#1e293b', lw=2.2, zorder=3)
    inset_ax.text(-12, 18, "Airfoil Velocity & Forces", fontsize=6.5, fontweight='bold', color='#1d3557')

    # Freestream velocity V_inf (pointing into airfoil from left)
    inset_ax.annotate('', xy=(-3, 0), xytext=(-13, 0),
                      arrowprops=dict(facecolor=c_vec_vinf, edgecolor=c_vec_vinf, width=1.5, headwidth=5, headlength=5), zorder=4)
    inset_ax.text(-11, 2.5, "V_\u221e (11.5 m/s)", fontsize=5.8, color=c_vec_vinf, fontweight='bold')

    if stage["omega"] < -0.1: # Mid-downstroke
        # Downward flapping velocity V_flap
        inset_ax.annotate('', xy=(-3, -10), xytext=(-3, 0),
                          arrowprops=dict(facecolor=c_vec_vflap, edgecolor=c_vec_vflap, width=1.5, headwidth=5, headlength=5), zorder=4)
        inset_ax.text(1, -6, "V_flap", fontsize=5.8, color=c_vec_vflap, fontweight='bold')
        # Effective velocity V_eff (relative wind from below-front)
        inset_ax.annotate('', xy=(4, 0), xytext=(-8, -9),
                          arrowprops=dict(facecolor=c_vec_veff, edgecolor=c_vec_veff, width=1.8, headwidth=5, headlength=5), zorder=4)
        inset_ax.text(-8, -12, "V_eff", fontsize=6, color=c_vec_veff, fontweight='bold')
        # Resultant Lift & Thrust
        inset_ax.annotate('', xy=(0, 14), xytext=(0, 2),
                          arrowprops=dict(facecolor=c_vec_lift, edgecolor=c_vec_lift, width=2.0, headwidth=6, headlength=6), zorder=5)
        inset_ax.text(2, 10, "LIFT (L)", fontsize=6, color=c_vec_lift, fontweight='bold')
        inset_ax.annotate('', xy=(-10, 2), xytext=(0, 2),
                          arrowprops=dict(facecolor=c_vec_thrust, edgecolor=c_vec_thrust, width=2.0, headwidth=6, headlength=6), zorder=5)
        inset_ax.text(-9, 4, "THRUST (T)", fontsize=6, color=c_vec_thrust, fontweight='bold')
    else: # Reversal points
        inset_ax.annotate('', xy=(0, 10), xytext=(0, 2),
                          arrowprops=dict(facecolor=c_vec_lift, edgecolor=c_vec_lift, width=1.5, headwidth=5, headlength=5), zorder=4)
        inset_ax.text(2, 6, "Lift (Glide)", fontsize=5.8, color=c_vec_lift, fontweight='bold')

    # Aerodynamic Description Box (bottom left of panel)
    ax.text(-90, -48, stage["aero_desc"], fontsize=6.8, color='#1e293b', va='bottom',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#f8fafc', edgecolor='#cbd5e1', lw=0.8), zorder=9)

    # State Variables Table inside panel
    state_txt = (
        f"Kinematic State:\n"
        f"\u2022 \u03b8 = {stage['angle']:+.1f}\u00b0\n"
        f"\u2022 \u03c9 = {stage['omega']:+.2f} rad/s\n"
        f"\u2022 \u03b1 = {stage['alpha']:+.1f} rad/s\u00b2\n"
        f"\u2022 V_tip = {stage['v_tip']:.1f} m/s"
    )
    ax.text(-90, 32, state_txt, fontsize=6.8, color='#0f172a', fontweight='semibold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#ffffff', edgecolor='#cbd5e1', lw=0.8), zorder=9)

# ==============================================================================
# BOTTOM PANEL: KINEMATIC WAVEFORMS ACROSS FULL CYCLE (0 to 312.5 ms)
# ==============================================================================
ax_wave = fig.add_axes([0.02, 0.04, 0.96, 0.20], facecolor='#ffffff')
ax_wave.grid(True, linestyle='--', color='#e2e8f0', alpha=0.7)

# Time axis: 0 to 312.5 ms
t = np.linspace(0, 312.5, 1000)
f_nom = 3.20 # Hz
omega_f = 2 * np.pi * f_nom
t_sec = t / 1000.0

# Kinematics equations
# theta(t) = Phi_0 * cos(omega_f * t)
Phi_0_deg = 27.5
Phi_0_rad = np.radians(Phi_0_deg)
theta_deg = Phi_0_deg * np.cos(omega_f * t_sec)

# omega(t) = -Phi_0 * omega_f * sin(omega_f * t)
omega_rad_s = -Phi_0_rad * omega_f * np.sin(omega_f * t_sec)

# alpha(t) = -Phi_0 * omega_f^2 * cos(omega_f * t)
alpha_rad_s2 = -Phi_0_rad * (omega_f**2) * np.cos(omega_f * t_sec)

# Aerodynamic power / torque profile (approximate aerodynamic load ~ omega^2 * sgn)
P_aero = np.maximum(0, -omega_rad_s) * 6.5 # Peak power ~ 65 W on downstroke

# Twin axes for plotting multiple variables
ax_w1 = ax_wave
ax_w2 = ax_wave.twinx()
ax_w3 = ax_wave.twinx()
# Offset the third axis
ax_w3.spines['right'].set_position(('outward', 55))

# Plot Curves
l1, = ax_w1.plot(t, theta_deg, color='#1d3557', lw=2.5, label='Flapping Angle \u03b8(t) [\u00b0]')
l2, = ax_w2.plot(t, omega_rad_s, color='#e63946', lw=2.0, linestyle='--', label='Angular Velocity \u03c9(t) [rad/s]')
l3, = ax_w3.plot(t, alpha_rad_s2, color='#2a9d8f', lw=1.8, linestyle=':', label='Angular Acceleration \u03b1(t) [rad/s\u00b2]')

# Mark the 3 Stages
# Stage 1: t = 0 and 312.5 ms
ax_w1.axvline(0, color='#457b9d', linestyle='-', lw=2.0, alpha=0.7)
ax_w1.axvline(312.5, color='#457b9d', linestyle='-', lw=2.0, alpha=0.7)
ax_w1.text(2, 22, "Stage 1 (TDC)\nt = 0 ms", color='#457b9d', fontsize=8, fontweight='bold')

# Stage 2: t = 78.125 ms
ax_w1.axvline(78.125, color='#e63946', linestyle='-', lw=2.0, alpha=0.7)
ax_w1.text(80, 15, "Stage 2 (Mid-Downstroke)\nt = 78.1 ms (Peak \u03c9)", color='#e63946', fontsize=8, fontweight='bold')

# Stage 3: t = 156.25 ms
ax_w1.axvline(156.25, color='#2a9d8f', linestyle='-', lw=2.0, alpha=0.7)
ax_w1.text(158, -25, "Stage 3 (BDC)\nt = 156.3 ms", color='#2a9d8f', fontsize=8, fontweight='bold')

# Stroke Regions Shading
ax_w1.axvspan(0, 156.25, facecolor='#fee2e2', alpha=0.25, label='Downstroke Period (Td = 156.25 ms)')
ax_w1.axvspan(156.25, 312.5, facecolor='#e0f2fe', alpha=0.25, label='Upstroke Period (Tu = 156.25 ms)')
ax_w1.text(78.125, -24, "DOWNSTROKE (POWER PHASE: LIFT + THRUST)", color='#991b1b', fontsize=8.5, fontweight='bold', ha='center')
ax_w1.text(234.375, -24, "UPSTROKE (RECOVERY PHASE: LOW DRAG PASSIVE PITCH)", color='#0369a1', fontsize=8.5, fontweight='bold', ha='center')

# Axis labels & formatting
ax_w1.set_xlim(0, 312.5)
ax_w1.set_xlabel("Time t [milliseconds]  |  Flapping Period T = 312.5 ms (f = 3.20 Hz)", fontsize=9.5, fontweight='bold')
ax_w1.set_ylabel("Flapping Angle \u03b8 [\u00b0]", color='#1d3557', fontsize=9.5, fontweight='bold')
ax_w2.set_ylabel("Angular Velocity \u03c9 [rad/s]", color='#e63946', fontsize=9.5, fontweight='bold')
ax_w3.set_ylabel("Angular Accel. \u03b1 [rad/s\u00b2]", color='#2a9d8f', fontsize=9.5, fontweight='bold')

ax_w1.set_ylim(-35, 35)
ax_w2.set_ylim(-13, 13)
ax_w3.set_ylim(-260, 260)

# Combine legends
lines = [l1, l2, l3]
labels = [l.get_label() for l in lines]
ax_w1.legend(lines, labels, loc='upper right', fontsize=8, framealpha=0.9)

plt.savefig(output_path, dpi=300)
plt.close()
print("Successfully generated Movement_Stages.png at:", output_path)
