import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches
from matplotlib.path import Path
import os

# Create figure
fig, ax = plt.subplots(figsize=(18, 11), dpi=300)
fig.patch.set_facecolor('#0f172a') # Deep slate navy
ax.set_facecolor('#0f172a')

# Coordinate system:
# Y: -800 to +800 mm (lateral span)
# Z: -350 to +480 mm (height: +Z is UP)
# Origin (0,0) at Fuselage Centerline & Flapping Hinge Axis

ax.grid(True, which='both', color='#1e293b', linestyle='--', linewidth=0.7, alpha=0.8)

# Centerline (Y = 0)
ax.axvline(0, color='#38bdf8', linestyle='-.', linewidth=1.2, alpha=0.7, label='Fuselage Centerline')
# Neutral Hinge Horizon (Z = 0)
ax.axhline(0, color='#64748b', linestyle=':', linewidth=1.0, alpha=0.6)

# --- 1. BACKGROUND: TAIL EMPENNAGE (RETRIX FAN) SILHOUETTE ---
# Fan tail visible in background, slightly elevated/spread
tail_half_w = 190
tail_pts = [
    [-tail_half_w, 40],
    [-tail_half_w * 0.7, 55],
    [0, 65],
    [tail_half_w * 0.7, 55],
    [tail_half_w, 40],
    [tail_half_w * 0.5, 10],
    [-tail_half_w * 0.5, 10],
    [-tail_half_w, 40]
]
tail_poly = patches.Polygon(tail_pts, closed=True, facecolor='#1e293b', edgecolor='#475569', linewidth=1.2, alpha=0.7, zorder=2)
ax.add_patch(tail_poly)
ax.text(0, 72, '12-Retrix Fan Tail (Active ±25° Pitch / ±20° Yaw)', color='#94a3b8', fontsize=8.5, ha='center', zorder=3)

# --- 2. WING FLAPPING STROKE ENVELOPES ---
# Moving Wing Length: R = 700 mm
# Hinge points: Y = -45 mm and Y = +45 mm
R_wing = 700
hinge_l = -45
hinge_r = 45

# Upstroke (+35°)
theta_up = 35.0
y_up_r = hinge_r + R_wing * np.cos(np.radians(theta_up))
z_up_r = R_wing * np.sin(np.radians(theta_up))
y_up_l = hinge_l - R_wing * np.cos(np.radians(theta_up))
z_up_l = z_up_r

# Downstroke (-20°)
theta_dn = -20.0
y_dn_r = hinge_r + R_wing * np.cos(np.radians(theta_dn))
z_dn_r = R_wing * np.sin(np.radians(theta_dn))
y_dn_l = hinge_l - R_wing * np.cos(np.radians(theta_dn))
z_dn_l = z_dn_r

# Neutral Cruise Dihedral (+4°)
theta_cr = 4.0
y_cr_r = hinge_r + R_wing * np.cos(np.radians(theta_cr))
z_cr_r = R_wing * np.sin(np.radians(theta_cr))
y_cr_l = hinge_l - R_wing * np.cos(np.radians(theta_cr))
z_cr_l = z_cr_r

# Draw stroke envelopes (shaded wedge)
# Right wing arc
arc_thetas = np.linspace(theta_dn, theta_up, 40)
arc_y_r = hinge_r + R_wing * np.cos(np.radians(arc_thetas))
arc_z_r = R_wing * np.sin(np.radians(arc_thetas))

stroke_wedge_r = np.vstack([[hinge_r, 0], np.column_stack([arc_y_r, arc_z_r]), [hinge_r, 0]])
poly_wedge_r = patches.Polygon(stroke_wedge_r, closed=True, facecolor='#0284c7', edgecolor='none', alpha=0.12, zorder=2)
ax.add_patch(poly_wedge_r)

# Left wing arc
arc_y_l = hinge_l - R_wing * np.cos(np.radians(arc_thetas))
arc_z_l = R_wing * np.sin(np.radians(arc_thetas))
stroke_wedge_l = np.vstack([[hinge_l, 0], np.column_stack([arc_y_l, arc_z_l]), [hinge_l, 0]])
poly_wedge_l = patches.Polygon(stroke_wedge_l, closed=True, facecolor='#0284c7', edgecolor='none', alpha=0.12, zorder=2)
ax.add_patch(poly_wedge_l)

# Stroke arc lines & limit indicators
ax.plot(arc_y_r, arc_z_r, color='#38bdf8', linestyle='--', linewidth=1.5, alpha=0.6)
ax.plot(arc_y_l, arc_z_l, color='#38bdf8', linestyle='--', linewidth=1.5, alpha=0.6)

# Upstroke limit line (+35°)
ax.plot([hinge_r, y_up_r], [0, z_up_r], color='#38bdf8', linestyle=':', linewidth=2.0, alpha=0.8)
ax.plot([hinge_l, y_up_l], [0, z_up_l], color='#38bdf8', linestyle=':', linewidth=2.0, alpha=0.8)
ax.text(y_up_r + 15, z_up_r + 10, 'Peak Upstroke (+35°)\nTip Z = +401 mm', color='#38bdf8', fontsize=9, fontweight='bold')

# Downstroke limit line (-20°)
ax.plot([hinge_r, y_dn_r], [0, z_dn_r], color='#f43f5e', linestyle=':', linewidth=2.0, alpha=0.8)
ax.plot([hinge_l, y_dn_l], [0, z_dn_l], color='#f43f5e', linestyle=':', linewidth=2.0, alpha=0.8)
ax.text(y_dn_r + 15, z_dn_r - 15, 'Peak Downstroke (-20°)\nTip Z = -239 mm', color='#fb7185', fontsize=9, fontweight='bold')

# --- 3. NEUTRAL CRUISE WING (MAIN WING ILLUSTRATION) ---
# Main Carbon Spar (8mm stepped to 6mm)
# Curve with natural aeroelastic deflection
span_steps = np.linspace(0, R_wing, 60)
spar_y_r = hinge_r + span_steps * np.cos(np.radians(theta_cr))
spar_z_r = 0 + span_steps * np.sin(np.radians(theta_cr)) + 8 * (span_steps / R_wing)**2

spar_y_l = hinge_l - span_steps * np.cos(np.radians(theta_cr))
spar_z_l = spar_z_r

# Draw spars
ax.plot(spar_y_r[:40], spar_z_r[:40], color='#ef4444', linewidth=6.0, solid_capstyle='round', zorder=5, label='Main Carbon Spar (8mm OD)')
ax.plot(spar_y_r[39:], spar_z_r[39:], color='#f87171', linewidth=4.0, solid_capstyle='round', zorder=5, label='Tapered Spar (6mm OD)')

ax.plot(spar_y_l[:40], spar_z_l[:40], color='#ef4444', linewidth=6.0, solid_capstyle='round', zorder=5)
ax.plot(spar_y_l[39:], spar_z_l[39:], color='#f87171', linewidth=4.0, solid_capstyle='round', zorder=5)

# Wing membrane profile (subtle camber and chord thickness)
ax.fill_between(spar_y_r, spar_z_r - 12, spar_z_r + 2, color='#0369a1', alpha=0.35, zorder=4)
ax.fill_between(spar_y_l, spar_z_l - 12, spar_z_l + 2, color='#0369a1', alpha=0.35, zorder=4)

# Slotted Primary Feathers at Tips (P6 to P10 multi-tier vertical spread)
tip_r_y = spar_y_r[-1]
tip_r_z = spar_z_r[-1]
feather_offsets_z = [0, 18, 34, 48, 60]
feather_offsets_y = [0, -8, -15, -20, -24]

for idx, (dy, dz) in enumerate(zip(feather_offsets_y, feather_offsets_z)):
    # Right wing primary finger
    ax.plot([tip_r_y - 40, tip_r_y + dy + 15], [tip_r_z, tip_r_z + dz], color='#c084fc', linewidth=2.5, zorder=6)
    ax.scatter([tip_r_y + dy + 15], [tip_r_z + dz], color='#d8b4fe', s=25, zorder=7)
    
    # Left wing primary finger
    ax.plot([spar_y_l[-1] + 40, spar_y_l[-1] - dy - 15], [tip_r_z, tip_r_z + dz], color='#c084fc', linewidth=2.5, zorder=6)
    ax.scatter([spar_y_l[-1] - dy - 15], [tip_r_z + dz], color='#d8b4fe', s=25, zorder=7)

ax.text(tip_r_y - 20, tip_r_z + 80, 'Slotted Primary Tips (P6-P10)\nVertical Stagger & Vortex Diffusion', color='#c084fc', fontsize=8.5, fontweight='bold', ha='center')

# --- 4. FUSELAGE CHASSIS & BIOMIMETIC HEAD FRONT PROFILE ---
# Muscular Pectoral Keel / Nacelle (Width = 100 mm: -50 to +50 mm)
nacelle_pts = [
    [-50, 25],
    [-52, -10],
    [-45, -45],
    [-25, -68],
    [0, -75], # Lowest ventral keel point
    [25, -68],
    [45, -45],
    [52, -10],
    [50, 25],
    [35, 45],
    [-35, 45],
    [-50, 25]
]
nacelle_poly = patches.Polygon(nacelle_pts, closed=True, facecolor='#1e293b', edgecolor='#38bdf8', linewidth=2.2, zorder=7)
ax.add_patch(nacelle_poly)

# Biomimetic Raptor Head Silhouette (Foreground)
head_pts = [
    [-30, 25],
    [-32, 50],
    [-26, 75],
    [-18, 92],
    [0, 98], # Crown of head
    [18, 92],
    [26, 75],
    [32, 50],
    [30, 25],
    [-30, 25]
]
head_poly = patches.Polygon(head_pts, closed=True, facecolor='#0f172a', edgecolor='#64748b', linewidth=1.8, zorder=8)
ax.add_patch(head_poly)

# Hooked Beak (Anterior View)
beak_front_pts = [
    [-10, 42],
    [-12, 18],
    [-6, 0],
    [0, -8], # Beak tip hook
    [6, 0],
    [12, 18],
    [10, 42],
    [-10, 42]
]
beak_poly = patches.Polygon(beak_front_pts, closed=True, facecolor='#f59e0b', edgecolor='#d97706', linewidth=2.0, zorder=10)
ax.add_patch(beak_poly)

# Raptor Nares (nostril ports)
ax.scatter([-4, 4], [25, 25], color='#78350f', s=18, zorder=11)

# Fierce Brow Ridges & Eyes (Direct Forward Binocular Focus)
# Supraorbital brows
ax.plot([-26, -12], [68, 62], color='#facc15', linewidth=3.5, zorder=11)
ax.plot([12, 26], [62, 68], color='#facc15', linewidth=3.5, zorder=11)
# Eyes
ax.scatter([-18, 18], [56, 56], color='#fbbf24', s=70, edgecolors='#451a03', linewidth=1.5, zorder=11)
ax.scatter([-18, 18], [56, 56], color='#000000', s=25, zorder=12)
ax.scatter([-19, 17], [58, 58], color='#ffffff', s=6, zorder=13)

# Biomimetic Talon Landing Perch Skids (Underbelly)
ax.plot([-30, -35, -20], [-68, -100, -105], color='#ca8a04', linewidth=2.5, zorder=7)
ax.plot([30, 35, 20], [-68, -100, -105], color='#ca8a04', linewidth=2.5, zorder=7)
ax.text(0, -118, 'Lightweight Carbon Landing Skids / Talons', color='#fde047', fontsize=8, ha='center')

# --- 5. INTERNAL POWERTRAIN HIGHLIGHTS (Frontal Cutaway) ---
# Left & Right Brushless Motors (2830 Outrunners at Y = ±30 mm)
motor_l = patches.Circle((-30, -12), 14, facecolor='#1d4ed8', edgecolor='#60a5fa', linewidth=1.5, zorder=9)
motor_r = patches.Circle((30, -12), 14, facecolor='#1d4ed8', edgecolor='#60a5fa', linewidth=1.5, zorder=9)
ax.add_patch(motor_l)
ax.add_patch(motor_r)

# Flapping Hinge Cleats & Bearings (Y = ±45 mm, Z = 0)
ax.scatter([-45, 45], [0, 0], color='#fbbf24', s=130, marker='o', edgecolors='#000', linewidth=2.0, zorder=11)
ax.text(-45, -15, 'Port Hinge\n(Y=-45)', color='#fbbf24', fontsize=7.5, ha='center', zorder=12)
ax.text(45, -15, 'Stbd Hinge\n(Y=+45)', color='#fbbf24', fontsize=7.5, ha='center', zorder=12)

# Flapping Connecting Rods (Cranks to Horns)
ax.plot([-30, -45], [-12, 16], color='#f43f5e', linewidth=3.0, zorder=10)
ax.plot([30, 45], [-12, 16], color='#f43f5e', linewidth=3.0, zorder=10)
ax.scatter([-45, 45], [16, 16], color='#f43f5e', s=40, edgecolors='#fff', zorder=11)

# Battery in Ventral Keel (Z = -45 to -65)
bat_front = patches.Rectangle((-20, -62), 40, 20, facecolor='#065f46', edgecolor='#34d399', linewidth=1.5, zorder=8)
ax.add_patch(bat_front)
ax.text(0, -52, '3S LiPo\n(CG Balast)', color='#a7f3d0', fontsize=7.5, fontweight='bold', ha='center', va='center', zorder=9)

# --- 6. DIMENSION LINES & ANNOTATIONS ---
# Total Wingspan: b = 1500 mm
ax.annotate('', xy=(-750, 440), xytext=(750, 440),
            arrowprops=dict(arrowstyle='<->', color='#f8fafc', lw=2.0))
ax.text(0, 455, 'Total Wingspan b = 1500 mm (1.50 m)', color='#f8fafc', fontsize=12, fontweight='bold', ha='center')

# Fuselage Width: wf = 100 mm
ax.annotate('', xy=(-50, -85), xytext=(50, -85),
            arrowprops=dict(arrowstyle='<->', color='#38bdf8', lw=1.8))
ax.text(0, -96, 'Fuselage Width w_f = 100 mm', color='#38bdf8', fontsize=9, ha='center')

# Motor Spacing Dimension
ax.annotate('', xy=(-30, -32), xytext=(30, -32),
            arrowprops=dict(arrowstyle='<->', color='#60a5fa', lw=1.2))
ax.text(0, -28, 'Motor Spacing = 60 mm', color='#93c5fd', fontsize=8, ha='center')

# Dihedral Angle Arc (+4°)
dih_angles = np.linspace(0, 4, 20)
dih_r = 250
ax.plot(hinge_r + dih_r * np.cos(np.radians(dih_angles)), dih_r * np.sin(np.radians(dih_angles)), color='#fbbf24', linestyle='-', linewidth=1.5)
ax.text(hinge_r + dih_r + 15, 10, 'Dihedral Γ = +4°', color='#fde047', fontsize=8.5, fontweight='bold')

# Total Stroke Amplitude Arc (Φ = 55°)
stroke_arc_r = 180
stroke_angles = np.linspace(-20, 35, 30)
ax.plot(hinge_r + stroke_arc_r * np.cos(np.radians(stroke_angles)), stroke_arc_r * np.sin(np.radians(stroke_angles)), color='#38bdf8', linestyle='--', linewidth=2.0)
ax.text(hinge_r + stroke_arc_r + 20, 30, 'Total Stroke Amplitude\nΦ = 55° (+35° / -20°)\nFrequency f = 3.2 Hz', color='#38bdf8', fontsize=9, fontweight='bold')

# --- 7. INDUSTRIAL DESIGN CALLOUTS FOR STUDENTS ---
# Left side box: Independent Drive System
ax.text(-780, 200,
        "DUAL INDEPENDENT FLAPPING DRIVE\n"
        "• Decoupled left/right brushless outrunners\n"
        "• Differential frequency control Δf = ±0.5 Hz\n"
        "• Differential amplitude control ΔΦ = ±10°\n"
        "• Eliminates complex wing-mounted ailerons\n"
        "• Generates crisp, bio-inspired roll moments",
        color='#93c5fd', fontsize=8.5, family='monospace',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#0f172a', edgecolor='#38bdf8', alpha=0.9))

# Right side box: Head & Brow Ridge
ax.text(480, -180,
        "AERODYNAMIC HEAD & CANOPY\n"
        "• Supraorbital ridge deflects turbulent air\n"
        "• Tapered neck channels laminar boundary flow\n"
        "• Hooked beak acts as forward impact bumper\n"
        "• Quick-release magnetic canopy latch\n"
        "• Printed in lightweight foamed LW-PLA",
        color='#fde68a', fontsize=8.5, family='monospace',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#1e293b', edgecolor='#f59e0b', alpha=0.9))

# Title Block
ax.text(0, 380, "EAGLE-INSPIRED ROBOTIC ORNITHOPTER — FRONTAL ELEVATION VIEW",
        color='#ffffff', fontsize=15, fontweight='bold', ha='center', va='top', family='sans-serif',
        bbox=dict(boxstyle='square,pad=0.5', facecolor='#0369a1', edgecolor='#38bdf8', alpha=0.95))
ax.text(0, 350, "Flapping Stroke Envelope (Φ = 55°), Dihedral (+4°), Motor Symmetry & Frontal Aerodynamics",
        color='#bae6fd', fontsize=9.5, ha='center', va='top', family='sans-serif')

# Set limits
ax.set_xlim(-820, 820)
ax.set_ylim(-140, 480)
ax.set_xlabel('Lateral Spanwise Station Y (mm)', color='#94a3b8', fontsize=11, fontweight='bold')
ax.set_ylabel('Vertical Elevation Z (mm)', color='#94a3b8', fontsize=11, fontweight='bold')
ax.tick_params(colors='#94a3b8', labelsize=9)

# Save figure
plt.tight_layout()
output_path = r'c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals\Front_Concept.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
plt.close()

print(f"Successfully generated: {output_path}")
