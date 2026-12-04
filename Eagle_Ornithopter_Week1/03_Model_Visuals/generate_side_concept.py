import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches
from matplotlib.path import Path
import os

# Create figure
fig, ax = plt.subplots(figsize=(19, 11), dpi=300)
fig.patch.set_facecolor('#0b1120') # Deep slate navy
ax.set_facecolor('#0b1120')

# Coordinate system:
# X: -180 to 840 mm (longitudinal forward to aft)
# Z: -130 to +160 mm (height: +Z is UP)
# Origin (0,0) at Fuselage Centerline & Wing Root Leading Edge (RLE)

ax.grid(True, which='both', color='#1e293b', linestyle='--', linewidth=0.7, alpha=0.8)

# Fuselage Datum Line (Z = 0)
ax.axhline(0, color='#38bdf8', linestyle='-.', linewidth=1.2, alpha=0.6, label='Wing Root Chord Line (Z = 0)')

# --- 1. BIOMIMETIC EAGLE SIDE SILHOUETTE ---
head_top_x = [-145, -135, -120, -100, -70, -30, 0, 50, 100, 180, 260, 360, 460, 560]
head_top_z = [-15,   5,   22,   36,  42,  38, 30, 26,  22,  16,  12,   9,   7,   5]

ventral_x = [-145, -130, -115, -90, -50, -10, 30, 80, 140, 220, 320, 420, 520, 560]
ventral_z = [-15,  -25,  -18, -15, -30, -55, -68, -70, -60, -42, -28, -18, -12, -8]

profile_pts = []
for x, z in zip(head_top_x, head_top_z):
    profile_pts.append([x, z])
for x, z in zip(ventral_x[::-1], ventral_z[::-1]):
    profile_pts.append([x, z])

profile_poly = patches.Polygon(profile_pts, closed=True, facecolor='#1e293b', edgecolor='#64748b', linewidth=2.0, alpha=0.85, zorder=3)
ax.add_patch(profile_poly)

# Hooked Beak Detail
beak_poly_pts = [
    [-145, -15],
    [-138, -5],
    [-120, 22],
    [-100, 20],
    [-105, 5],
    [-125, -8],
    [-145, -15]
]
beak_poly = patches.Polygon(beak_poly_pts, closed=True, facecolor='#f59e0b', edgecolor='#d97706', linewidth=1.8, zorder=6)
ax.add_patch(beak_poly)

# Tomial tooth / hooked beak apex
ax.plot([-145, -143, -138], [-15, -18, -12], color='#b45309', linewidth=2.5, zorder=7)

# Cere & Nares (nostril / pitot tube port)
ax.scatter([-112], [14], color='#78350f', s=25, zorder=8)
ax.annotate('Pitot Port in Nares', xy=(-112, 14), xytext=(-140, 45),
            arrowprops=dict(arrowstyle='->', color='#fde68a', lw=1.2),
            color='#fde68a', fontsize=8.5, fontweight='bold')

# Fierce Eagle Eye & Supraorbital Ridge
ax.plot([-92, -65], [30, 32], color='#facc15', linewidth=4.0, zorder=8)
ax.scatter([-75], [22], color='#fbbf24', s=90, edgecolors='#451a03', linewidth=2.0, zorder=8)
ax.scatter([-75], [22], color='#000000', s=35, zorder=9)
ax.scatter([-77], [24], color='#ffffff', s=8, zorder=10)

# Golden / Tawny Nape Hackles
hackle_x = np.linspace(-40, 20, 8)
for hx in hackle_x:
    ax.plot([hx, hx + 12], [35, 24], color='#ca8a04', linewidth=1.5, alpha=0.7, zorder=4)

# --- 2. INTERNAL STRUCTURAL SKELETON ---
spine_rect = patches.Rectangle((0, -7.5), 570, 15, facecolor='#334155', edgecolor='#94a3b8', linewidth=1.8, zorder=4)
ax.add_patch(spine_rect)
ax.text(280, -2, '15x15mm Carbon Fiber Square Spine Boom', color='#f1f5f9', fontsize=9, fontweight='bold', ha='center', va='center', zorder=5)

# Battery Tray
bat_box = patches.Rectangle((-5, -62), 48, 30, facecolor='#065f46', edgecolor='#34d399', linewidth=1.8, zorder=5)
ax.add_patch(bat_box)
ax.text(19, -47, '3S 1300mAh LiPo\n(Low Ventral Keel)', color='#6ee7b7', fontsize=8, fontweight='bold', ha='center', va='center', zorder=6)

# Dual 2830 Motors
motor_circle = patches.Circle((35, -12), 15, facecolor='#1d4ed8', edgecolor='#60a5fa', linewidth=2.0, zorder=6)
ax.add_patch(motor_circle)
ax.text(35, -12, '2830 Motor\n(1000KV)', color='#ffffff', fontsize=7.5, fontweight='bold', ha='center', va='center', zorder=7)

# 24:1 Gearbox
gear_box = patches.Rectangle((25, -2), 35, 22, facecolor='#4338ca', edgecolor='#818cf8', linewidth=1.5, zorder=6)
ax.add_patch(gear_box)
ax.text(42, 9, '24:1 Gearbox\n& Crankpin', color='#e0e7ff', fontsize=7.5, fontweight='bold', ha='center', va='center', zorder=7)

# Flapping Hinge Cleat
ax.scatter([45], [0], color='#fbbf24', s=140, marker='o', edgecolors='#000', linewidth=2, zorder=10)
ax.text(45, 22, 'Flapping Hinge (X = 45 mm)', color='#fbbf24', fontsize=8, fontweight='bold', ha='center')

# Pushrod
ax.plot([40, 52], [6, 28], color='#f43f5e', linewidth=3.5, zorder=9)
ax.scatter([52], [28], color='#f43f5e', s=50, edgecolors='#fff', zorder=10)

# Flight Controller
fc_box = patches.Rectangle((65, -15), 35, 12, facecolor='#b45309', edgecolor='#fcd34d', linewidth=1.5, zorder=5)
ax.add_patch(fc_box)
ax.text(82, -9, 'STM32H7 FC', color='#fef3c7', fontsize=7, fontweight='bold', ha='center', va='center', zorder=6)

# Tail Servos
servo_box = patches.Rectangle((515, -4), 22, 14, facecolor='#b91c1c', edgecolor='#f87171', linewidth=1.5, zorder=5)
ax.add_patch(servo_box)
ax.text(526, 3, 'Dual 9g\nServos', color='#fee2e2', fontsize=7, fontweight='bold', ha='center', va='center', zorder=6)

ax.plot([535, 575], [5, 0], color='#fca5a5', linewidth=2.0, linestyle='--', zorder=6)
ax.scatter([580], [0], color='#10b981', s=100, marker='D', edgecolors='#fff', linewidth=1.5, zorder=8)

# --- 3. RAPTOR FAN TAIL ARTICULATION ---
tail_x_pts = [580, 750, 770, 760, 580]
tail_z_pts = [0, 18, 5, -8, 0]
tail_poly = patches.Polygon(np.column_stack([tail_x_pts, tail_z_pts]), closed=True, facecolor='#334155', edgecolor='#94a3b8', linewidth=1.5, zorder=4)
ax.add_patch(tail_poly)
ax.plot([580, 765], [0, 10], color='#cbd5e1', linewidth=2.0, zorder=5)

tail_up_x = 580 + (np.array([0, 170, 190, 180, 0])) * np.cos(np.radians(22)) - np.array([0, 15, 5, -5, 0]) * np.sin(np.radians(22))
tail_up_z = 0   + (np.array([0, 170, 190, 180, 0])) * np.sin(np.radians(22)) + np.array([0, 15, 5, -5, 0]) * np.cos(np.radians(22))
ax.plot(tail_up_x, tail_up_z, color='#34d399', linestyle=':', linewidth=1.8, label='Pitch Up (+25° Elevator)')

tail_dn_x = 580 + (np.array([0, 170, 190, 180, 0])) * np.cos(np.radians(-22)) - np.array([0, 15, 5, -5, 0]) * np.sin(np.radians(-22))
tail_dn_z = 0   + (np.array([0, 170, 190, 180, 0])) * np.sin(np.radians(-22)) + np.array([0, 15, 5, -5, 0]) * np.cos(np.radians(-22))
ax.plot(tail_dn_x, tail_dn_z, color='#f87171', linestyle=':', linewidth=1.8, label='Pitch Down (-25° Elevator)')

ax.annotate('±25° Pitch Authority\n(Active Trim & Control)', xy=(740, 45), xytext=(650, 95),
            arrowprops=dict(arrowstyle='->', color='#34d399', lw=1.5),
            color='#34d399', fontsize=9, fontweight='bold')

# --- 4. WING ROOT AIRFOIL SECTION ---
chord_x = np.linspace(0, 300, 100)
camber_z = 18 * np.sin(np.pi * (chord_x / 300) ** 0.65)
ax.plot(chord_x, camber_z + 12, color='#38bdf8', linewidth=2.5, linestyle='-', zorder=5)
ax.fill_between(chord_x, camber_z + 10, camber_z + 14, color='#0284c7', alpha=0.35, zorder=4)

le_spar_circle = patches.Circle((4, 15), 4, facecolor='#ef4444', edgecolor='#fff', linewidth=1.5, zorder=8)
ax.add_patch(le_spar_circle)
ax.text(4, 25, '8mm CFRP Spar', color='#fca5a5', fontsize=8, ha='center')

arc_angles = np.linspace(-20, 35, 40)
arc_r = 75
arc_x = 45 + arc_r * np.cos(np.radians(arc_angles))
arc_z = arc_r * np.sin(np.radians(arc_angles))
ax.plot(arc_x, arc_z, color='#f59e0b', linestyle='--', linewidth=1.8, zorder=7)
ax.text(125, 48, 'Total Flapping Stroke\nΦ = 55° (+35° / -20°)', color='#fcd34d', fontsize=9, fontweight='bold')

# --- 5. CRITICAL DATUM STATIONS & CENTER OF MASS ---
ax.axvline(0, color='#e2e8f0', linestyle=':', linewidth=1.4, alpha=0.8)
ax.text(0, -95, 'Datum X = 0 mm\n(Root Leading Edge)', color='#e2e8f0', fontsize=8.5, ha='center')

# Spaced out aerodynamic center and neutral point labels
ax.axvline(60, color='#38bdf8', linestyle=':', linewidth=1.4, alpha=0.8)
ax.text(50, 120, 'X_ac,w = 60 mm\n(Wing AC 25% MAC)', color='#38bdf8', fontsize=8.5, ha='right')

ax.axvline(114.6, color='#4ade80', linestyle=':', linewidth=1.4, alpha=0.8)
ax.text(125, 120, 'X_np = 114.6 mm\n(Neutral Point 47.8%)', color='#4ade80', fontsize=8.5, ha='left')

ax.axvline(87, color='#facc15', linestyle='--', linewidth=1.8, alpha=0.9)
ax.scatter([87], [-11.5], color='#facc15', s=240, marker='o', edgecolors='#000', linewidth=2.5, zorder=12)
ax.scatter([87], [-11.5], color='#000', s=240, marker='+', linewidth=2.5, zorder=13)

ax.annotate('CENTER OF MASS (CoM)\nX_CoM = 87.0 mm (36.3% MAC)\nZ_CoM = +11.5 mm (Nadir)\nPendulum Restoring Arm',
            xy=(87, -11.5), xytext=(120, -35),
            arrowprops=dict(arrowstyle='->', color='#fde047', lw=1.5),
            color='#fde047', fontsize=9, fontweight='bold', zorder=15,
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#1e293b', edgecolor='#facc15', alpha=0.9))

# Static Margin Bracket
ax.annotate('', xy=(114.6, 80), xytext=(87, 80),
            arrowprops=dict(arrowstyle='<->', color='#4ade80', lw=2.0))
ax.text(100.8, 88, 'Static Margin = +11.5% MAC\n(Stable Pitch Trim: Cm_alpha < 0)', color='#4ade80', fontsize=8.5, ha='center')

# Vertical Center of Gravity Dimension
ax.annotate('', xy=(87, 0), xytext=(87, -11.5),
            arrowprops=dict(arrowstyle='<->', color='#facc15', lw=1.8))
ax.text(65, -8, 'Z_CoM = 11.5mm', color='#facc15', fontsize=8, ha='right')

# Overall Length Dimension
ax.annotate('', xy=(-145, -110), xytext=(770, -110),
            arrowprops=dict(arrowstyle='<->', color='#f8fafc', lw=2.0))
ax.text(312, -122, 'Overall Body Length L = 915 mm (Beak Tip to Tail Retrices Tip)',
        color='#f8fafc', fontsize=11, fontweight='bold', ha='center')

# --- 6. INDUSTRIAL DESIGN CALLOUTS FOR STUDENTS ---
ax.text(-165, 75,
        "RAPTORIAL HEAD & CANOPY\n"
        "• Vacuum-formed PETG or 3D Printed LW-PLA\n"
        "• Supraorbital brow ridge acts as canopy lock\n"
        "• Houses front-mounted FPV/Pitot sensor\n"
        "• Slender neck fairing eliminates drag vortices",
        color='#fde68a', fontsize=8.5, family='monospace',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#1e293b', edgecolor='#f59e0b', alpha=0.9))

ax.text(180, -90,
        "MUSCULAR CHEST / KEEL SHELL\n"
        "• Houses high-power dual 2830 brushless motors\n"
        "• Heavy 3S battery slung low to guarantee Z_CoM < 0\n"
        "• Generates natural pendulum self-righting stability\n"
        "• Magnetic belly hatch enables rapid field battery swaps",
        color='#93c5fd', fontsize=8.5, family='monospace',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#0f172a', edgecolor='#38bdf8', alpha=0.9))

ax.text(500, -95,
        "ARTICULATED RETRIX TAIL\n"
        "• 12-feather biological fan silhouette\n"
        "• Ultralight carbon frame covered in Mylar/Icarex\n"
        "• Dual metal-gear 9g servos for Pitch & Yaw\n"
        "• Low tail loading for rapid recovery from gusts",
        color='#cbd5e1', fontsize=8.5, family='monospace',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#1e293b', edgecolor='#94a3b8', alpha=0.9))

# Title Block
ax.text(320, 148, "EAGLE-INSPIRED ROBOTIC ORNITHOPTER — SIDE ELEVATION PROFILE",
        color='#ffffff', fontsize=15, fontweight='bold', ha='center', va='top', family='sans-serif',
        bbox=dict(boxstyle='square,pad=0.5', facecolor='#0369a1', edgecolor='#38bdf8', alpha=0.95))
ax.text(320, 134, "Longitudinal Balance, Powertrain Layout, Static Margin (+11.5%) & Aerodynamic Articulation",
        color='#bae6fd', fontsize=9.5, ha='center', va='top', family='sans-serif')

# Set limits
ax.set_xlim(-175, 840)
ax.set_ylim(-135, 165)
ax.set_xlabel('Fuselage Longitudinal Station X (mm)', color='#94a3b8', fontsize=11, fontweight='bold')
ax.set_ylabel('Vertical Elevation Z (mm)', color='#94a3b8', fontsize=11, fontweight='bold')
ax.tick_params(colors='#94a3b8', labelsize=9)

# Save figure
plt.tight_layout()
output_path = r'c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals\Side_Concept.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
plt.close()

print(f"Successfully generated updated: {output_path}")
