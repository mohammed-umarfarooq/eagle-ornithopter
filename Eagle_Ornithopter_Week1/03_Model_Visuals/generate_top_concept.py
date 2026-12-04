import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches
from matplotlib.path import Path
import os

# Create figure
fig, ax = plt.subplots(figsize=(19, 12), dpi=300)
fig.patch.set_facecolor('#0b1120') # Deep technical slate navy
ax.set_facecolor('#0b1120')

# Drawing coordinate system in millimeters:
# X: -220 (ahead of beak) to 840 (tail tip)
# Y: -840 (port wingtip) to +840 (starboard wingtip)
# Origin (0,0) at Fuselage Centerline & Wing Root Leading Edge (RLE)

# Add subtle grid lines
ax.grid(True, which='both', color='#1e293b', linestyle='--', linewidth=0.7, alpha=0.8)

# Centerline
ax.axhline(0, color='#38bdf8', linestyle='-.', linewidth=1.2, alpha=0.7, label='Fuselage Centerline')

# --- 1. FUSELAGE & HEAD ANATOMY (Symmetric) ---
head_x = np.array([-135, -120, -100, -65, -25, 0, 50, 100, 160, 240, 320, 420, 520, 580])
body_half_w = np.array([0, 14, 25, 32, 44, 50, 52, 49, 41, 31, 23, 17, 13, 9])

upper_contour = np.column_stack([head_x, body_half_w])
lower_contour = np.column_stack([head_x[::-1], -body_half_w[::-1]])
fuselage_pts = np.vstack([upper_contour, lower_contour])

fuselage_poly = patches.Polygon(fuselage_pts, closed=True, facecolor='#1e293b', edgecolor='#38bdf8', linewidth=2.0, zorder=5)
ax.add_patch(fuselage_poly)

# Hooked Beak Detail (Gold/Yellow Raptor Beak)
beak_x = np.array([-150, -135, -120, -120, -140, -150])
beak_y = np.array([0, 10, 14, -14, -10, 0])
beak_poly = patches.Polygon(np.column_stack([beak_x, beak_y]), closed=True, facecolor='#f59e0b', edgecolor='#d97706', linewidth=1.5, zorder=6)
ax.add_patch(beak_poly)

# Supraorbital eye brow ridge & eyes
ax.plot([-90, -75], [21, 25], color='#facc15', linewidth=3, zorder=7)
ax.plot([-90, -75], [-21, -25], color='#facc15', linewidth=3, zorder=7)
ax.scatter([-80, -80], [19, -19], color='#fbbf24', s=40, edgecolors='#000', linewidth=1.5, zorder=8)
ax.scatter([-80, -80], [19, -19], color='#000', s=12, zorder=9)

# --- 2. TAIL FAN (RETRIX FAN, 12 FEATHERS) ---
tail_root_x = 560
n_feathers = 12
tail_angles = np.linspace(-32, 32, n_feathers)
for i, ang in enumerate(tail_angles):
    rad = np.radians(ang)
    length = 200 - 15 * np.abs(ang)/32.0
    tip_x = tail_root_x + length * np.cos(rad)
    tip_y = length * 1.05 * np.sin(rad)
    
    w_feat = 18
    orth_x = -np.sin(rad) * w_feat * 0.5
    orth_y = np.cos(rad) * w_feat * 0.5
    
    feat_poly = np.array([
        [tail_root_x, 0],
        [tip_x - orth_x*0.4 - 20*np.cos(rad), tip_y - orth_y*0.4 - 20*np.sin(rad)],
        [tip_x - orth_x, tip_y - orth_y],
        [tip_x + 8*np.cos(rad), tip_y + 8*np.sin(rad)],
        [tip_x + orth_x, tip_y + orth_y],
        [tip_x + orth_x*0.4 - 20*np.cos(rad), tip_y + orth_y*0.4 - 20*np.sin(rad)],
        [tail_root_x, 0]
    ])
    
    color_tail = '#334155' if i % 2 == 0 else '#475569'
    edge_tail = '#94a3b8'
    ax.add_patch(patches.Polygon(feat_poly, closed=True, facecolor=color_tail, edgecolor=edge_tail, linewidth=1.0, alpha=0.9, zorder=3))
    ax.plot([tail_root_x, tip_x], [0, tip_y], color='#cbd5e1', linewidth=1.2, alpha=0.8, zorder=4)

# Tail trim servos and 2-DOF gimbal indicator
ax.scatter([530, 530], [-18, 18], color='#ef4444', s=55, marker='s', edgecolors='#fff', linewidth=1.2, zorder=7)
ax.plot([530, 560], [-18, -10], color='#f87171', linewidth=2, zorder=7)
ax.plot([530, 560], [18, 10], color='#f87171', linewidth=2, zorder=7)
ax.scatter([560], [0], color='#10b981', s=70, marker='D', edgecolors='#fff', zorder=8)
ax.text(545, 30, '2-DOF Tail Gimbal & 9g Servos', color='#6ee7b7', fontsize=8, ha='center', zorder=9)

# --- 3. WINGS ---
y_span = np.linspace(50, 750, 100)
le_x_starboard = 15 * np.sin(np.pi * (y_span - 50) / 700) ** 1.5 + 40 * ((y_span - 50)/700)**2
te_x_starboard = 300 - 140 * ((y_span - 50) / 700) ** 0.85

# STARBOARD WING (Y > 0): STRUCTURAL & AERO BLUEPRINT
wing_poly_pts = np.vstack([
    np.column_stack([le_x_starboard, y_span]),
    np.column_stack([te_x_starboard[::-1], y_span[::-1]])
])
wing_membrane = patches.Polygon(wing_poly_pts, closed=True, facecolor='#1e293b', edgecolor='#38bdf8', linewidth=1.5, alpha=0.6, zorder=2)
ax.add_patch(wing_membrane)

# Main Spar (8mm stepped to 6mm carbon tube)
ax.plot(le_x_starboard[:65], y_span[:65], color='#f43f5e', linewidth=5.5, zorder=6, solid_capstyle='round')
ax.plot(le_x_starboard[64:], y_span[64:], color='#fb7185', linewidth=3.8, zorder=6, solid_capstyle='round')

# Root Hinge Cleat & Crank Linkage
ax.scatter([45], [45], color='#fbbf24', s=120, marker='o', edgecolors='#000', linewidth=2, zorder=9)
ax.plot([45, 65], [45, 80], color='#f59e0b', linewidth=4, zorder=8)

# 6 Diagonal Battens (1.5mm CFRP rods at 35°-45°)
batten_roots_y = np.array([120, 200, 290, 390, 490, 590])
for idx, by in enumerate(batten_roots_y):
    bx_le = np.interp(by, y_span, le_x_starboard)
    te_y_target = by + 65
    bx_te = np.interp(min(te_y_target, 740), y_span, te_x_starboard)
    ax.plot([bx_le, bx_te], [by, min(te_y_target, 740)], color='#38bdf8', linestyle='-', linewidth=2.2, zorder=5)
    ax.text(bx_le + 40, by + 12, f'Batten #{idx+1}', color='#93c5fd', fontsize=7.5, rotation=25, alpha=0.9)

# Emarginated Primary Feathers (P6 to P10 slotted tips)
primary_fingers = [
    {"name": "P6", "root_y": 570, "tip_x": 230, "tip_y": 660},
    {"name": "P7", "root_y": 615, "tip_x": 200, "tip_y": 695},
    {"name": "P8", "root_y": 660, "tip_x": 165, "tip_y": 725},
    {"name": "P9", "root_y": 705, "tip_x": 120, "tip_y": 745},
    {"name": "P10", "root_y": 745, "tip_x": 65, "tip_y": 755},
]

for p in primary_fingers:
    le_px = np.interp(p["root_y"], y_span, le_x_starboard)
    ax.plot([le_px, p["tip_x"]], [p["root_y"], p["tip_y"]], color='#a855f7', linewidth=2.5, zorder=6)
    p_poly = np.array([
        [le_px, p["root_y"]],
        [p["tip_x"] - 12, p["tip_y"] - 15],
        [p["tip_x"] + 8, p["tip_y"]],
        [p["tip_x"] - 5, p["tip_y"] + 8],
        [le_px + 20, p["root_y"] + 15],
    ])
    ax.add_patch(patches.Polygon(p_poly, closed=True, facecolor='#2e1065', edgecolor='#c084fc', linewidth=1.2, alpha=0.85, zorder=4))
    ax.text(p["tip_x"] + 12, p["tip_y"], p["name"], color='#d8b4fe', fontsize=8.5, fontweight='bold', va='center')

# PORT WING (Y < 0): BIOMIMETIC PLUMAGE & ANATOMICAL ZONES
y_span_p = -y_span
wing_poly_pts_port = np.vstack([
    np.column_stack([le_x_starboard, y_span_p]),
    np.column_stack([te_x_starboard[::-1], y_span_p[::-1]])
])
wing_membrane_port = patches.Polygon(wing_poly_pts_port, closed=True, facecolor='#1c1917', edgecolor='#78716c', linewidth=1.5, alpha=0.9, zorder=2)
ax.add_patch(wing_membrane_port)

for p in primary_fingers:
    le_px = np.interp(p["root_y"], y_span, le_x_starboard)
    tip_y_p = -p["tip_y"]
    root_y_p = -p["root_y"]
    ax.plot([le_px, p["tip_x"]], [root_y_p, tip_y_p], color='#e2e8f0', linewidth=1.5, zorder=5)
    p_poly_p = np.array([
        [le_px, root_y_p],
        [p["tip_x"] - 12, tip_y_p + 15],
        [p["tip_x"] + 8, tip_y_p],
        [p["tip_x"] - 5, tip_y_p - 8],
        [le_px + 20, root_y_p - 15],
    ])
    ax.add_patch(patches.Polygon(p_poly_p, closed=True, facecolor='#292524', edgecolor='#a8a29e', linewidth=1.2, alpha=0.95, zorder=4))
    ax.text(p["tip_x"] + 12, tip_y_p, p["name"], color='#e2e8f0', fontsize=8.5, fontweight='bold', va='center')

# Alula (Bastard wing)
alula_poly = np.array([
    [10, -420],
    [-15, -460],
    [5, -485],
    [30, -450]
])
ax.add_patch(patches.Polygon(alula_poly, closed=True, facecolor='#ca8a04', edgecolor='#fef08a', linewidth=1.2, zorder=7))
ax.text(10, -505, 'Alula\n(Vortex Tripper)', color='#fef08a', fontsize=7.5, fontweight='bold', ha='center')

# Greater Secondary Coverts zone
cov_y = np.linspace(-70, -520, 12)
for cy in cov_y:
    cx_le = np.interp(-cy, y_span, le_x_starboard)
    cx_te = np.interp(-cy, y_span, te_x_starboard)
    mid_x = cx_le + 0.45 * (cx_te - cx_le)
    ax.plot([cx_le + 25, mid_x], [cy, cy - 12], color='#78716c', linewidth=1.0, alpha=0.7, zorder=3)
    ax.plot([mid_x, cx_te], [cy - 12, cy - 25], color='#57534e', linewidth=1.0, alpha=0.7, zorder=3)

ax.text(250, -320, 'Secondaries (S1-S12)\nHigh-Lift Camber Zone', color='#a8a29e', fontsize=8.5, ha='center', style='italic')

# --- 4. INTERNAL POWERTRAIN & MECHANICAL HIGHLIGHTS ---
rect_m_l = patches.Rectangle((20, -42), 30, 24, facecolor='#3b82f6', edgecolor='#93c5fd', linewidth=1.5, zorder=8)
rect_m_r = patches.Rectangle((20, 18), 30, 24, facecolor='#3b82f6', edgecolor='#93c5fd', linewidth=1.5, zorder=8)
ax.add_patch(rect_m_l)
ax.add_patch(rect_m_r)

rect_g_l = patches.Rectangle((35, -45), 22, 20, facecolor='#6366f1', edgecolor='#a5b4fc', linewidth=1.5, zorder=9)
rect_g_r = patches.Rectangle((35, 25), 22, 20, facecolor='#6366f1', edgecolor='#a5b4fc', linewidth=1.5, zorder=9)
ax.add_patch(rect_g_l)
ax.add_patch(rect_g_r)

rect_bat = patches.Rectangle((-10, -18), 45, 36, facecolor='#059669', edgecolor='#6ee7b7', linewidth=1.5, zorder=7)
rect_fc = patches.Rectangle((55, -16), 38, 32, facecolor='#d97706', edgecolor='#fde68a', linewidth=1.5, zorder=7)
ax.add_patch(rect_bat)
ax.add_patch(rect_fc)

ax.plot([0, 580], [0, 0], color='#e2e8f0', linewidth=3.5, zorder=6)

# --- 5. CRITICAL DATUM LINES & CG MARKINGS ---
ax.axvline(0, color='#e2e8f0', linestyle=':', linewidth=1.2, alpha=0.6)
ax.text(0, 785, 'Datum X = 0 (RLE)', color='#e2e8f0', fontsize=8, ha='center', rotation=90)

ax.axvline(60, color='#38bdf8', linestyle=':', linewidth=1.2, alpha=0.6)
ax.text(60, 785, 'X_ac,w = 60 mm (25% MAC)', color='#38bdf8', fontsize=8, ha='center', rotation=90)

ax.axvline(87, color='#facc15', linestyle='--', linewidth=1.5, alpha=0.85)
ax.scatter([87], [0], color='#facc15', s=160, marker='o', edgecolors='#000', linewidth=2, zorder=12)
ax.scatter([87], [0], color='#000', s=160, marker='+', linewidth=2, zorder=13)

# Place Center of Mass callout cleanly above the wing root
ax.annotate('Center of Mass (X_CoM = 87.0 mm)\nTarget Balance Station (30-36% MAC)',
            xy=(87, 0), xytext=(120, 150),
            arrowprops=dict(arrowstyle='->', color='#facc15', lw=1.5),
            color='#facc15', fontsize=9, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#1e293b', edgecolor='#facc15', alpha=0.9))

ax.axvline(114.6, color='#4ade80', linestyle=':', linewidth=1.2, alpha=0.6)
ax.text(114.6, 785, 'X_np = 114.6 mm (Neutral Pt)', color='#4ade80', fontsize=8, ha='center', rotation=90)

# Static Margin Bracket
ax.annotate('', xy=(114.6, 50), xytext=(87, 50),
            arrowprops=dict(arrowstyle='<->', color='#4ade80', lw=1.5))
ax.text(100.8, 58, 'SM = +11.5% MAC', color='#4ade80', fontsize=7.5, ha='center')

# --- 6. DIMENSION LINES ---
# Total Wingspan: b = 1500 mm placed at X = -180 (well ahead of beak)
ax.annotate('', xy=(-180, -750), xytext=(-180, 750),
            arrowprops=dict(arrowstyle='<->', color='#f8fafc', lw=2.0))
ax.text(-195, 0, 'Total Wingspan b = 1500 mm (1.50 m)', color='#f8fafc', fontsize=11, fontweight='bold', ha='center', va='bottom', rotation=90)

# Fuselage Width: wf = 100 mm placed at X = -75
ax.annotate('', xy=(-75, -50), xytext=(-75, 50),
            arrowprops=dict(arrowstyle='<->', color='#38bdf8', lw=1.5))
ax.text(-80, -70, 'w_f = 100 mm', color='#38bdf8', fontsize=8, ha='center')

# Root Chord: c_root = 300 mm placed along root rib at Y = -60
ax.annotate('', xy=(0, -60), xytext=(300, -60),
            arrowprops=dict(arrowstyle='<->', color='#e2e8f0', lw=1.2))
ax.text(150, -75, 'Root Chord c_root = 300 mm', color='#e2e8f0', fontsize=8, ha='center')

# Tip Chord: c_tip = 160 mm placed at Y = 765
ax.annotate('', xy=(50, 765), xytext=(210, 765),
            arrowprops=dict(arrowstyle='<->', color='#e2e8f0', lw=1.2))
ax.text(130, 775, 'Tip Chord c_tip = 160 mm', color='#e2e8f0', fontsize=8, ha='center')

# Tail Span: b_t = 380 mm placed at X = 785
ax.annotate('', xy=(785, -190), xytext=(785, 190),
            arrowprops=dict(arrowstyle='<->', color='#94a3b8', lw=1.5))
ax.text(795, 0, 'Tail Span = 380 mm\nArea S_t = 0.072 m²', color='#94a3b8', fontsize=8.5, ha='left', va='center')

# --- 7. CALLOUT BOXES & TITLE BLOCK ---
# Placed cleanly behind the wings where they never overlap anatomy!
# 1. Title Block (X = 350, Y = 620)
ax.text(350, 620,
        "EAGLE-INSPIRED ROBOTIC ORNITHOPTER\n"
        "TOP DORSAL PLANFORM & BIOMIMETIC LAYOUT\n"
        "Aspect Ratio AR = 6.25  |  Wingspan b = 1.50 m\n"
        "Mean Chord c = 0.24 m   |  Target AUW = 0.950 kg",
        color='#ffffff', fontsize=10, family='sans-serif', fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#0369a1', edgecolor='#38bdf8', alpha=0.95))

# 2. Starboard Wing Structural Callout (X = 350, Y = 360)
ax.text(350, 360,
        "STARBOARD WING: STRUCTURAL BLUEPRINT\n"
        "• Leading Spar: 8mm -> 6mm Tapered CFRP Tube\n"
        "• 6x Diagonal Battens (1.5mm CFRP at 35°-45°)\n"
        "• Membrane Skin: High-tenacity Icarex 31g/m²\n"
        "• Passive aeroelastic twist for high efficiency\n"
        "• CNC Aluminum Root Hinge Cleat with MR684ZZ",
        color='#93c5fd', fontsize=8.5, family='monospace',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#0f172a', edgecolor='#38bdf8', alpha=0.9))

# 3. Port Wing Plumage Callout (X = 350, Y = -360)
ax.text(350, -360,
        "PORT WING: BIOMIMETIC PLUMAGE TOPOLOGY\n"
        "• Golden Eagle (Aquila chrysaetos) Contour\n"
        "• Slotted Primaries P6-P10 reduce tip vortex drag\n"
        "• Alula acts as high-AoA boundary layer trip\n"
        "• Secondary flight feathers yield high camber lift\n"
        "• Realistic feather coloration & scale texture",
        color='#e2e8f0', fontsize=8.5, family='monospace',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#1e293b', edgecolor='#64748b', alpha=0.9))

# 4. Powertrain Box (X = 350, Y = -620)
ax.text(350, -620,
        "INTERNAL POWERTRAIN & AVIONICS\n"
        "• Dual Brushless Outrunners: 2830 1000KV (180W x2)\n"
        "• Dual 24:1 Multi-Stage Spur Reduction Gearboxes\n"
        "• Decoupled Independent Wing Flapping Architecture\n"
        "• LiPo Battery: 3S 1300mAh 45C (Low Belly Mount)\n"
        "• Flight Controller: STM32H7 with Dual IMU + Baro\n"
        "• Empennage: 2-DOF Raptor Tail with Dual 9g Servos",
        color='#fde68a', fontsize=8.5, family='monospace',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#1e293b', edgecolor='#f59e0b', alpha=0.9))

# Axis limits and labels
ax.set_xlim(-220, 850)
ax.set_ylim(-830, 830)
ax.set_xlabel('Fuselage Longitudinal Station X (mm)', color='#94a3b8', fontsize=11, fontweight='bold')
ax.set_ylabel('Lateral Spanwise Station Y (mm)', color='#94a3b8', fontsize=11, fontweight='bold')
ax.tick_params(colors='#94a3b8', labelsize=9)

# Adjust layout and save
plt.tight_layout()
output_path = r'c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals\Top_Concept.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
plt.close()

print(f"Successfully generated updated: {output_path}")
