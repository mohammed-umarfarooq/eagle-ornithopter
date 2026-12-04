"""
Generate high-fidelity engineering diagram of the Eagle Ornithopter Mechanical Assembly.
Outputs: c:/Users/moham/Downloads/eagle/Eagle_Ornithopter_Week1/03_Model_Visuals/Mechanical_Assembly.png
"""
import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch, Circle, Wedge, Polygon, Rectangle
import matplotlib.patheffects as pe

output_dir = r"c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals"
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, "Mechanical_Assembly.png")

# Set up figure with high resolution
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'
fig = plt.figure(figsize=(22, 14), dpi=300, facecolor='#f8f9fa')

# Create grid layout:
# Top header
# Main layout:
# Left side (span 0 to 0.58 width): Top View (Plan View) of Full Fuselage Mechatronic Chassis
# Right Top (0.60 to 1.0 width, 0.52 to 0.92 height): Front Transverse Kinematic Section (Crank-Rocker Mechanism)
# Right Bottom Left (0.60 to 0.79 width, 0.08 to 0.48 height): Gearbox 24:1 Internal Gear Train Detail
# Right Bottom Right (0.81 to 1.0 width, 0.08 to 0.48 height): 2-DOF Raptor Fan Tail Universal Gimbal Detail

# Define colors
c_chassis = '#2b2d42'
c_plate = '#8d99ae'
c_motor = '#d90429'
c_gear1 = '#f4a261'
c_gear2 = '#e76f51'
c_link = '#0077b6'
c_spar = '#1a1a24'
c_hinge = '#2a9d8f'
c_servo = '#343a40'
c_tail = '#9d0208'
c_dim = '#023e8a'
c_bg_sub = '#ffffff'

# ==============================================================================
# HEADER
# ==============================================================================
ax_head = fig.add_axes([0.02, 0.93, 0.96, 0.06])
ax_head.axis('off')
ax_head.add_patch(Rectangle((0, 0), 1, 1, facecolor='#1d3557', edgecolor='#0d1b2a', lw=1.5, zorder=1))
ax_head.text(0.02, 0.65, "EAGLE-INSPIRED ROBOTIC ORNITHOPTER — MECHATRONIC DRIVE & MECHANICAL ASSEMBLY",
             color='white', fontsize=16, fontweight='bold', va='center', zorder=2)
ax_head.text(0.02, 0.25, "DWG NO: EO-MEC-2026-001  |  SCALE: NOT TO SCALE (DIMENSIONED IN MM)  |  DUAL INDEPENDENT BLDC DRIVE + 2-DOF GIMBAL TAIL",
             color='#a8dadc', fontsize=10, fontweight='semibold', va='center', zorder=2)
ax_head.text(0.98, 0.50, "REV 1.0 — WEEK 1 SPECIFICATION",
             color='#f1faee', fontsize=11, fontweight='bold', ha='right', va='center', zorder=2)

# ==============================================================================
# PANEL 1: PLAN VIEW (TOP VIEW OF COMPLETE CHASSIS)
# ==============================================================================
ax1 = fig.add_axes([0.02, 0.05, 0.54, 0.86], facecolor=c_bg_sub)
ax1.set_aspect('equal')
ax1.set_xlim(-160, 160)
ax1.set_ylim(-260, 180)
ax1.grid(True, linestyle='--', color='#e2e8f0', alpha=0.7, zorder=0)

# Fuselage Skeleton Outline (Carbon fiber plates & spacers)
fuselage_x = [-35, -45, -50, -42, -30, -18, -12, 12, 18, 30, 42, 50, 45, 35]
fuselage_y = [140, 80, 0, -80, -140, -190, -220, -220, -190, -140, -80, 0, 80, 140]
fuselage_poly = Polygon(list(zip(fuselage_x, fuselage_y)), closed=True,
                        facecolor='#f1f5f9', edgecolor=c_chassis, lw=2.0, zorder=1)
ax1.add_patch(fuselage_poly)

# Fuselage Centerline
ax1.plot([0, 0], [-240, 160], color='#e63946', linestyle='-.', lw=1.2, zorder=2)

# Transverse bulkheads
bulkheads_y = [110, 50, -20, -90, -160, -215]
for by in bulkheads_y:
    bw = 36 if abs(by) > 150 else 46
    ax1.plot([-bw, bw], [by, by], color=c_chassis, lw=2.5, zorder=2)
    # bulkhead mounting tabs
    ax1.scatter([-bw, bw], [by, by], s=25, facecolor='white', edgecolor=c_chassis, lw=1.5, zorder=3)

# --- Dual BLDC Motors (2830 1000KV) ---
# Mounted symmetrically at Y = 20, X = +-28 mm
for side, sign in [('Left', -1), ('Right', 1)]:
    mx = sign * 28
    my = 20
    # Motor body (diameter 28mm, length 30mm)
    motor_rect = Rectangle((mx - 14, my - 15), 28, 30, facecolor='#e63946', edgecolor='#1d3557', lw=1.8, zorder=4)
    ax1.add_patch(motor_rect)
    # Motor rotor bell texture
    for offset_y in [-10, -5, 0, 5, 10]:
        ax1.plot([mx - 13, mx + 13], [my + offset_y, my + offset_y], color='#ffccd5', lw=0.8, zorder=5)
    # Motor shaft & pinion (12T, m=0.5, pitch dia = 6mm)
    pinion_rect = Rectangle((mx - 3, my + 15), 6, 8, facecolor='#f4a261', edgecolor='#b05020', lw=1.2, zorder=5)
    ax1.add_patch(pinion_rect)
    # Motor label
    ax1.text(mx, my, f"2830\n1000KV\n({side})", color='white', fontsize=7.5, fontweight='bold', ha='center', va='center', zorder=6)

# --- Gearbox & Crank Sub-assemblies ---
# Intermediate cluster gear at X = +-35, Y = 40 (60T gear + 10T pinion)
for sign in [-1, 1]:
    gx = sign * 35
    gy = 40
    # Stage 1 gear (60T, dia=30mm)
    g1 = Circle((gx, gy), 15, facecolor='#ffe8d6', edgecolor='#ddbea9', lw=1.2, linestyle=':', zorder=3)
    ax1.add_patch(g1)
    # Stage 2 pinion (10T, dia=8mm)
    g2 = Circle((gx, gy), 4, facecolor='#f4a261', edgecolor='#b05020', lw=1.2, zorder=4)
    ax1.add_patch(g2)

# Final Output Gear / Crank Wheel (48T, m=0.8, pitch dia = 38.4mm) at X = +-42, Y = 60
crank_centers = {}
for side, sign in [('Left', -1), ('Right', 1)]:
    cx = sign * 42
    cy = 60
    crank_centers[side] = (cx, cy)
    # Output gear / crank wheel
    c_wheel = Circle((cx, cy), 19.2, facecolor='#ddbea9', edgecolor='#6b705c', lw=1.5, zorder=5)
    ax1.add_patch(c_wheel)
    # Crank pin at radius r = 20.78 mm
    # Angle theta = 45 deg for visualization
    th = np.radians(65) if sign < 0 else np.radians(115)
    pin_x = cx + 20.78 * np.cos(th)
    pin_y = cy + 20.78 * np.sin(th)
    # Crank disc center pivot
    ax1.scatter([cx], [cy], s=40, facecolor='#1d3557', edgecolor='black', zorder=7)
    # Crank arm line
    ax1.plot([cx, pin_x], [cy, pin_y], color='#1d3557', lw=3.0, zorder=6)
    # Crank pin
    ax1.scatter([pin_x], [pin_y], s=50, facecolor='#e63946', edgecolor='black', lw=1.5, zorder=7)

    # --- Wing Root Hinge O4 (Glenohumeral joint) at X = +-65, Y = 110 ---
    hx = sign * 65
    hy = 110
    # Dual flanged ball bearing block (MF104ZZ)
    ax1.add_patch(Rectangle((hx - 8, hy - 8), 16, 16, facecolor='#2a9d8f', edgecolor='#264653', lw=1.5, zorder=6))
    ax1.scatter([hx], [hy], s=60, facecolor='white', edgecolor='#264653', lw=2.0, zorder=7)

    # Rocker Horn Attach Pin B (Horn length R = 45mm)
    # In top view, horn extends inwards/rearwards towards crank pin
    bx = hx - sign * 25
    by = hy - 37.4
    # Rocker horn arm
    ax1.plot([hx, bx], [hy, by], color='#457b9d', lw=4.0, zorder=6)
    ax1.scatter([bx], [by], s=45, facecolor='#457b9d', edgecolor='black', zorder=7)

    # Coupler Link (Connecting Rod, length c = 65mm) from pin_x,pin_y to bx,by
    ax1.plot([pin_x, bx], [pin_y, by], color='#0077b6', lw=3.5, zorder=6)
    # Ball joints at ends
    ax1.scatter([pin_x, bx], [pin_y, by], s=30, facecolor='#90e0ef', edgecolor='#0077b6', zorder=8)

    # Wing Spar (Carbon fiber tube OD 10mm) extending laterally from hinge
    spar_end_x = sign * 155
    spar_end_y = hy - 10
    ax1.plot([hx, spar_end_x], [hy, spar_end_y], color='#1a1a24', lw=6.0, zorder=5)
    # Spar cap & aerodynamic leading edge contour preview
    ax1.text(sign * 125, hy + 8, f"{side.upper()} WING SPAR\nCF Tube \u00d810x8mm",
             color='#1a1a24', fontsize=7.5, fontweight='bold', ha='center', va='bottom')

# --- Electronics & Power Bay (Center Fuselage) ---
# Battery: 3S 2200mAh LiPo (105 x 34 x 24 mm)
ax1.add_patch(Rectangle((-17, -80), 34, 55, facecolor='#4a5568', edgecolor='#2d3748', lw=1.5, zorder=4))
ax1.text(0, -52.5, "3S LiPo BATTERY\n2200mAh 11.1V 45C\n(175g)", color='white', fontsize=7.5, fontweight='bold', ha='center', va='center', zorder=5)

# Dual BLHeli_32 ESCs (20A / 30A)
ax1.add_patch(Rectangle((-32, -18), 13, 28, facecolor='#2b6cb0', edgecolor='#1a365d', lw=1.2, zorder=4))
ax1.text(-25.5, -4, "ESC L\n30A", color='white', fontsize=6.5, fontweight='bold', ha='center', va='center', zorder=5)
ax1.add_patch(Rectangle((19, -18), 13, 28, facecolor='#2b6cb0', edgecolor='#1a365d', lw=1.2, zorder=4))
ax1.text(25.5, -4, "ESC R\n30A", color='white', fontsize=6.5, fontweight='bold', ha='center', va='center', zorder=5)

# Flight Controller (STM32G4 / ESP32-S3 + Dual AS5048A Encoders)
ax1.add_patch(Rectangle((-22, -135), 44, 40, facecolor='#2f855a', edgecolor='#1c4532', lw=1.5, zorder=4))
ax1.text(0, -115, "AVIONICS & FC\nSTM32G474 170MHz\nDual AS5048A Encoders\nPhase-Locked Loop",
         color='white', fontsize=7, fontweight='bold', ha='center', va='center', zorder=5)

# --- Tail Actuation Bay (2-DOF Gimbal + Dual 9g Servos) ---
# Tail Servos at Y = -180, X = +-18
for side, sign in [('Pitch', -1), ('Yaw', 1)]:
    sx = sign * 18
    sy = -180
    ax1.add_patch(Rectangle((sx - 6, sy - 11), 12, 22, facecolor='#1a202c', edgecolor='#4a5568', lw=1.2, zorder=4))
    ax1.scatter([sx], [sy + 7], s=20, facecolor='silver', zorder=5)
    # Servo pushrod
    ax1.plot([sx, sign * 5], [sy + 7, -215], color='#718096', lw=1.5, linestyle='-', zorder=5)
    ax1.text(sx, sy - 15, f"9g Servo\n({side})", color='#2b2d42', fontsize=6.5, fontweight='bold', ha='center', va='top')

# Tail Gimbal Universal Joint at (0, -220)
ax1.scatter([0], [-220], s=80, facecolor='#e63946', edgecolor='black', lw=1.5, zorder=6)
# Fan Tail Outline (Raptor shape)
tail_pts_x = [0, -35, -55, -65, -45, -25, 0, 25, 45, 65, 55, 35]
tail_pts_y = [-220, -240, -260, -295, -290, -285, -282, -285, -290, -295, -260, -240]
# Scale and shift to fit visible plot
tail_pts_x = [x * 1.2 for x in tail_pts_x]
tail_pts_y = [-220 + (y + 220) * 0.7 for y in tail_pts_y]
ax1.fill(tail_pts_x, tail_pts_y, facecolor='#ffe5d9', edgecolor='#9d0208', lw=2.0, linestyle='--', zorder=2)
# Tail CF Spine
ax1.plot([0, 0], [-220, -258], color='#343a40', lw=3.0, zorder=3)
# Fan feather ribs
for angle in [-24, -14, -5, 5, 14, 24]:
    rad = np.radians(angle)
    tx = -np.sin(rad) * 45
    ty = -220 - np.cos(rad) * 45
    ax1.plot([0, tx], [-220, ty], color='#9d0208', lw=1.0, alpha=0.7, zorder=3)
ax1.text(0, -245, "RAPTOR FAN TAIL\n2-DOF Universal Gimbal\n(\u00b125\u00b0 Pitch, \u00b120\u00b0 Yaw)",
         color='#9d0208', fontsize=7.5, fontweight='bold', ha='center', va='center', zorder=5)

# --- Panel 1 Annotations & Callouts ---
def callout(ax, text, xy, xytext, align='left'):
    ax.annotate(text, xy=xy, xytext=xytext,
                arrowprops=dict(facecolor='#1d3557', edgecolor='#1d3557', arrowstyle='->', lw=1.2),
                fontsize=7.5, fontweight='semibold', color='#1d3557',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='#cbd5e1', lw=0.8),
                ha=align, va='center', zorder=10)

callout(ax1, "Glenohumeral Pivot\nDual MF104ZZ Bearings\nTi 4mm Pin", (-65, 110), (-145, 135), 'center')
callout(ax1, "Dual 2830 1000KV\nOutrunner Motors\n(52g each, 180W max)", (-28, 20), (-125, 20), 'right')
callout(ax1, "24:1 Spur Gearbox\nStage 1: 12T\u219260T (5:1)\nStage 2: 10T\u219248T (4.8:1)", (-42, 60), (-135, 75), 'right')
callout(ax1, "4-Bar Coupler Link\nc = 65.0 mm\nSpherical Rod Ends", (-30, 75), (-110, 100), 'right')
callout(ax1, "2-DOF Universal Gimbal\nPitch: \u00b125\u00b0 | Yaw: \u00b120\u00b0\nDual 9g Metal-Gear Servos", (0, -220), (55, -205), 'left')

ax1.set_title("PLAN VIEW — COMPLETE CHASSIS & MECHATRONIC INTEGRATION", fontsize=11, fontweight='bold', color='#1d3557', pad=10)
ax1.set_xlabel("Lateral Offset [mm]", fontsize=9, fontweight='semibold')
ax1.set_ylabel("Longitudinal Station [mm]", fontsize=9, fontweight='semibold')

# ==============================================================================
# PANEL 2: FRONT TRANSVERSE KINEMATIC SECTION (4-BAR CRANK-ROCKER)
# ==============================================================================
ax2 = fig.add_axes([0.60, 0.52, 0.38, 0.39], facecolor=c_bg_sub)
ax2.set_aspect('equal')
ax2.set_xlim(-85, 85)
ax2.set_ylim(-75, 45)
ax2.grid(True, linestyle='--', color='#e2e8f0', alpha=0.7, zorder=0)

# Ground bulkheads & pivots
# Symmetrical front view: Left Wing & Right Wing linkages
for side, s_sign in [('Left', -1), ('Right', 1)]:
    O4 = np.array([s_sign * 35.0, 15.0]) # Wing hinge
    # Crank center O2
    # In our mathematical synthesis:
    # x_offset = 39.92 mm, y_offset = -65.0 mm relative to O4
    # For compact front section visualization, we plot the exact linkage geometry:
    R_horn = 45.0
    r_crank = 20.78
    c_coupler = 65.0
    
    # Let's show the mechanism at horizontal 0 deg (solid) and extremes +-27.5 deg (ghosted)
    # Wing hinge O4
    ax2.scatter([O4[0]], [O4[1]], s=70, facecolor='#2a9d8f', edgecolor='black', lw=1.5, zorder=7)
    
    # Flapping arc of wing spar
    spar_len = 45.0
    for deg, style, alpha in [(27.5, '--', 0.4), (0.0, '-', 1.0), (-27.5, '--', 0.4)]:
        rad = np.radians(deg)
        tip_x = O4[0] + s_sign * spar_len * np.cos(rad)
        tip_y = O4[1] + spar_len * np.sin(rad)
        ax2.plot([O4[0], tip_x], [O4[1], tip_y], color='#1a1a24', lw=4.5 if deg == 0 else 2.5,
                 linestyle=style, alpha=alpha, zorder=4)
        if deg != 0 and s_sign > 0:
            ax2.text(tip_x + 3, tip_y, f"{'+' if deg > 0 else ''}{deg}\u00b0",
                     fontsize=8, fontweight='bold', color='#1d3557', va='center')

    # Crank gearbox center O2
    O2 = O4 + np.array([s_sign * 15.0, -50.0])
    ax2.scatter([O2[0]], [O2[1]], s=60, facecolor='#f4a261', edgecolor='black', lw=1.5, zorder=7)
    # Crank circle trajectory
    crank_cir = Circle((O2[0], O2[1]), r_crank, facecolor='none', edgecolor='#e76f51', linestyle=':', lw=1.2, zorder=3)
    ax2.add_patch(crank_cir)
    
    # Active state: Mid-downstroke (0 deg wing angle)
    # Rocker attach pin B (45 mm horn)
    B_mid = O4 + np.array([s_sign * R_horn * np.cos(0), R_horn * np.sin(0)]) * 0.4
    # Crank pin A
    crank_ang = np.radians(180) if s_sign < 0 else np.radians(0)
    A_mid = O2 + np.array([r_crank * np.cos(crank_ang), r_crank * np.sin(crank_ang)])
    
    # Draw Crank arm
    ax2.plot([O2[0], A_mid[0]], [O2[1], A_mid[1]], color='#e63946', lw=3.0, zorder=6)
    ax2.scatter([A_mid[0]], [A_mid[1]], s=40, facecolor='#e63946', edgecolor='black', zorder=8)
    
    # Draw Coupler link
    ax2.plot([A_mid[0], B_mid[0]], [A_mid[1], B_mid[1]], color='#0077b6', lw=3.0, zorder=6)
    ax2.scatter([B_mid[0]], [B_mid[1]], s=40, facecolor='#0077b6', edgecolor='black', zorder=8)
    
    # Draw Rocker horn
    ax2.plot([O4[0], B_mid[0]], [O4[1], B_mid[1]], color='#2a9d8f', lw=3.5, zorder=6)

# Fuselage main bulkhead box
ax2.add_patch(Rectangle((-30, -58), 60, 68, facecolor='#f1f5f9', edgecolor=c_chassis, lw=1.8, linestyle='--', zorder=1))
ax2.plot([0, 0], [-65, 30], color='#e63946', linestyle='-.', lw=1.0, zorder=2)

# Flapping stroke angular dimension arc on right wing
wedge_arc = patches.Arc((35, 15), 55, 55, angle=0, theta1=-27.5, theta2=27.5, color='#e63946', lw=2.0, zorder=8)
ax2.add_patch(wedge_arc)
ax2.text(68, 15, "STROKE \u03a6 = 55.0\u00b0\n(\u00b127.5\u00b0)", color='#e63946', fontsize=8.5, fontweight='bold', va='center')

# Kinematic dimension callouts
ax2.text(0, -68, "CHASSIS BULKHEAD (7075-T6 + CF PLATES)", color='#64748b', fontsize=8, fontweight='semibold', ha='center')
ax2.text(-35, 23, "Hinge $O_4$ (Left)", fontsize=8, fontweight='bold', color='#2a9d8f', ha='center')
ax2.text(35, 23, "Hinge $O_4$ (Right)", fontsize=8, fontweight='bold', color='#2a9d8f', ha='center')
ax2.text(-20, -53, "Crank $O_2$ (Left)", fontsize=7.5, fontweight='bold', color='#e76f51', ha='center')
ax2.text(20, -53, "Crank $O_2$ (Right)", fontsize=7.5, fontweight='bold', color='#e76f51', ha='center')

# 4-bar Linkage parameters box
box_text = (
    "4-BAR CRANK-ROCKER KINEMATICS:\n"
    "\u2022 Ground Link $L_1 = 76.28$ mm\n"
    "\u2022 Crank Radius $L_2 = 20.78$ mm ($r$)\n"
    "\u2022 Coupler Rod $L_3 = 65.00$ mm ($c$)\n"
    "\u2022 Rocker Horn $L_4 = 45.00$ mm ($R$)\n"
    "\u2022 Stroke Amplitude $\\Phi = 55.0^\circ$ ($\pm 27.5^\circ$)\n"
    "\u2022 Timing Ratio $Q = 1.00$ ($T_d = T_u = 156.25$ ms)\n"
    "\u2022 Transmission Angle $\\mu_{min} = 57.2^\circ > 45^\circ$"
)
ax2.text(-80, -25, box_text, fontsize=7.5, color='#1e293b',
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#ffffff', edgecolor='#cbd5e1', lw=1.2), zorder=10)

ax2.set_title("FRONT TRANSVERSE SECTION — CRANK-ROCKER KINEMATICS", fontsize=11, fontweight='bold', color='#1d3557', pad=8)
ax2.set_xlabel("Transverse Station [mm]", fontsize=9, fontweight='semibold')
ax2.set_ylabel("Vertical Station [mm]", fontsize=9, fontweight='semibold')

# ==============================================================================
# PANEL 3: 24:1 GEARBOX DETAILED SCHEMATIC
# ==============================================================================
ax3 = fig.add_axes([0.60, 0.05, 0.18, 0.41], facecolor=c_bg_sub)
ax3.axis('off')
ax3.set_xlim(-10, 110)
ax3.set_ylim(-15, 125)

# Gearbox casing outline
ax3.add_patch(Rectangle((0, 0), 100, 115, facecolor='#f8fafc', edgecolor=c_chassis, lw=1.8, zorder=1))
ax3.text(50, 120, "24:1 SPUR GEARBOX ARCHITECTURE", color='#1d3557', fontsize=9.5, fontweight='bold', ha='center')

# Shaft 1: Motor Shaft & Pinion (12T, m=0.5, d=6.0 mm)
ax3.add_patch(Rectangle((10, 85), 20, 20, facecolor='#e63946', edgecolor='#9d0208', lw=1.2, zorder=3))
ax3.text(20, 95, "2830\nMotor\n1000KV", color='white', fontsize=7, fontweight='bold', ha='center', va='center', zorder=4)
# Pinion 1
ax3.add_patch(Rectangle((30, 91), 10, 8, facecolor='#f4a261', edgecolor='#b05020', lw=1.0, zorder=4))
ax3.text(35, 84, "Pinion 1\n12T m0.5", fontsize=6.5, ha='center', color='#b05020', fontweight='bold')

# Shaft 2: Cluster Gear (Stage 1 Gear 60T m0.5 + Stage 2 Pinion 10T m0.8)
# Gear 1 (60T, dia = 30mm) meshes with Pinion 1
ax3.add_patch(Circle((55, 65), 18, facecolor='#ffe8d6', edgecolor='#ddbea9', lw=1.5, zorder=3))
ax3.text(55, 72, "Gear 1: 60T\n(i\u2081 = 5.0:1)", fontsize=6.5, ha='center', color='#9c6644', fontweight='bold')
# Pinion 2 (10T, dia = 8mm, m=0.8) on same shaft
ax3.add_patch(Circle((55, 65), 7, facecolor='#f4a261', edgecolor='#b05020', lw=1.5, zorder=5))
ax3.text(55, 59, "Pinion 2\n10T m0.8", fontsize=6, ha='center', color='#7f260f', fontweight='bold', zorder=6)

# Shaft 3: Output Gear / Crank Disc (48T, m=0.8, d=38.4 mm)
# Meshes with Pinion 2
ax3.add_patch(Circle((55, 22), 24, facecolor='#ddbea9', edgecolor='#6b705c', lw=1.8, zorder=3))
ax3.text(55, 26, "Output Gear: 48T\n(i\u2082 = 4.8:1)", fontsize=7, ha='center', color='#343a40', fontweight='bold')
ax3.text(55, 12, "Total Ratio: 24:1\n\u03b7 \u2248 90.2%", fontsize=7.5, ha='center', color='#e63946', fontweight='bold')

# Crank pin on output gear
ax3.scatter([70], [22], s=45, facecolor='#e63946', edgecolor='black', zorder=7)
ax3.text(85, 22, "Crank Pin\n$r=20.8$mm", fontsize=6.5, color='#9d0208', fontweight='bold', va='center')

# Bearings Callout
ax3.text(50, -8, "Dual Bearings: MF84ZZ, MF105ZZ, MF128ZZ\nCasing: CNC 7075-T6 Alum + Carbon Sideplates",
         fontsize=6.5, ha='center', color='#475569', fontweight='semibold')

# ==============================================================================
# PANEL 4: 2-DOF RAPTOR FAN TAIL GIMBAL DETAIL
# ==============================================================================
ax4 = fig.add_axes([0.80, 0.05, 0.18, 0.41], facecolor=c_bg_sub)
ax4.axis('off')
ax4.set_xlim(-50, 50)
ax4.set_ylim(-50, 70)

ax4.add_patch(Rectangle((-48, -48), 96, 115, facecolor='#f8fafc', edgecolor=c_chassis, lw=1.8, zorder=1))
ax4.text(0, 62, "2-DOF UNIVERSAL GIMBAL TAIL", color='#1d3557', fontsize=9.5, fontweight='bold', ha='center')

# Universal Joint Gimbal Ring
gimbal_ring = Circle((0, 25), 14, facecolor='#e2e8f0', edgecolor='#1e293b', lw=2.0, zorder=3)
ax4.add_patch(gimbal_ring)
# Inner cross pivot
ax4.plot([-14, 14], [25, 25], color='#e63946', lw=2.5, zorder=4) # Pitch axis (+-25 deg)
ax4.plot([0, 0], [11, 39], color='#0077b6', lw=2.5, zorder=4)   # Yaw axis (+-20 deg)
ax4.scatter([0], [25], s=40, facecolor='white', edgecolor='black', zorder=5)

# Dual Servos (9g Metal Gear)
# Pitch Servo (Left)
ax4.add_patch(Rectangle((-38, 30), 12, 22, facecolor='#334155', edgecolor='#0f172a', lw=1.2, zorder=3))
ax4.text(-32, 41, "Pitch\nServo", color='white', fontsize=6, fontweight='bold', ha='center', va='center', zorder=4)
# Yaw Servo (Right)
ax4.add_patch(Rectangle((26, 30), 12, 22, facecolor='#334155', edgecolor='#0f172a', lw=1.2, zorder=3))
ax4.text(32, 41, "Yaw\nServo", color='white', fontsize=6, fontweight='bold', ha='center', va='center', zorder=4)

# Pushrods with M2 ball links
ax4.plot([-26, -10], [35, 25], color='#64748b', lw=2.0, zorder=5)
ax4.scatter([-10], [25], s=25, facecolor='#e63946', zorder=6)
ax4.plot([26, 0], [35, 39], color='#64748b', lw=2.0, zorder=5)
ax4.scatter([0], [39], s=25, facecolor='#0077b6', zorder=6)

# Tail Fan Spar & Feather Array
ax4.plot([0, 0], [25, -25], color='#1e293b', lw=3.5, zorder=4)
tail_pts_x_mini = [0, -28, -40, -45, -30, -15, 0, 15, 30, 45, 40, 28]
tail_pts_y_mini = [25, 10, -5, -30, -26, -23, -20, -23, -26, -30, -5, 10]
ax4.fill(tail_pts_x_mini, tail_pts_y_mini, facecolor='#ffe5d9', edgecolor='#9d0208', lw=1.5, linestyle='--', zorder=2)

ax4.text(0, -38, "Degrees of Freedom:\n\u2022 Pitch Elevation/Depression: \u00b125\u00b0\n\u2022 Yaw / Skew Control: \u00b120\u00b0\n\u2022 Actuators: 2x 9g Digital MG (2.0 kg\u00b7cm)\n\u2022 Dynamic Glide Trim & Flare Braking",
         fontsize=6.8, ha='center', color='#1e293b', fontweight='semibold')

# ==============================================================================
# SPECIFICATIONS TABLE (Bottom Footer)
# ==============================================================================
table_text = (
    "KEY MECHATRONIC SPECIFICATIONS:\n"
    "Motors: 2x 2830 1000KV BLDC (52g, 180W pk) | Gearbox: 24:1 Spur (2-Stage POM/7075-T6) | Kinematics: Symmetrical Crank-Rocker (\u03a6 = 55.0\u00b0, Td=Tu=156.3ms)\n"
    "Nominal Frequency: 3.20 Hz (2.5 - 4.2 Hz range) | Wing Pivot: Dual Flanged MF104ZZ Bearings | Tail: 2-DOF Raptor Gimbal (\u00b125\u00b0 Pitch, \u00b120\u00b0 Yaw, 2x 9g Servos)"
)
fig.text(0.50, 0.015, table_text, fontsize=8, fontweight='bold', color='#1d3557', ha='center', va='center',
         bbox=dict(boxstyle='round,pad=0.3', facecolor='#e2e8f0', edgecolor='#94a3b8', lw=1.0))

plt.savefig(output_path, dpi=300)
plt.close()
print("Successfully generated Mechanical_Assembly.png at:", output_path)
