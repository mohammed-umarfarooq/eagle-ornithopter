import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches
from matplotlib.path import Path
import matplotlib.gridspec as gridspec
import os

# Create master presentation figure (20 x 13 inches at 300 DPI)
fig = plt.figure(figsize=(20, 13), dpi=300)
fig.patch.set_facecolor('#0b1120') # Ultra-deep studio navy-slate

# Define GridSpec layout
gs = gridspec.GridSpec(3, 2, width_ratios=[1.35, 1.0], height_ratios=[1.15, 0.95, 0.9],
                       left=0.04, right=0.96, bottom=0.04, top=0.92, wspace=0.12, hspace=0.22)

# ==========================================
# HEADER: Master Title Block
# ==========================================
fig.text(0.04, 0.965, "EAGLE-INSPIRED ROBOTIC ORNITHOPTER — BIOMIMETIC INDUSTRIAL DESIGN CONCEPT",
         color='#ffffff', fontsize=17, fontweight='bold', family='sans-serif')
fig.text(0.04, 0.938, "Undergraduate Model-Making Specification  |  Golden Eagle (Aquila chrysaetos) & Bald Eagle (Haliaeetus leucocephalus) Synthesis  |  AR = 6.25",
         color='#38bdf8', fontsize=11, family='sans-serif')
fig.text(0.96, 0.950, "WEEK 1 DESIGN RELEASE\nAUW: 950g  |  Span: 1.50m",
         color='#94a3b8', fontsize=10, fontweight='bold', ha='right', family='monospace')

# ==========================================
# PANEL 1: 3/4 PERSPECTIVE HERO CONCEPT (Left Span)
# ==========================================
ax_hero = fig.add_subplot(gs[:, 0])
ax_hero.set_facecolor('#0f172a')
ax_hero.set_xticks([])
ax_hero.set_yticks([])
for spine in ax_hero.spines.values():
    spine.set_color('#1e293b')
    spine.set_linewidth(1.5)

ax_hero.grid(True, color='#1e293b', linestyle=':', linewidth=0.8, alpha=0.6)
ax_hero.set_xlim(-150, 850)
ax_hero.set_ylim(-500, 650)

# Panel Header
ax_hero.text(-130, 610, "HERO 3/4 PERSPECTIVE VISUALIZATION & MECHANICAL INTEGRATION",
             color='#f8fafc', fontsize=12, fontweight='bold',
             bbox=dict(boxstyle='square,pad=0.4', facecolor='#0369a1', edgecolor='#38bdf8', alpha=0.9))

# Axonometric projection function
def proj(x, y, z):
    px = x * 0.72 + y * 0.65
    py = -x * 0.32 + y * 0.28 + z * 1.05
    return px, py

# 1. Fuselage Ghost Contour
x_stations = [-140, -100, -50, 0, 50, 100, 180, 280, 400, 520, 580]
w_stations = [   2,   24,  36, 50, 53,  48,  38,  28,  20,  14,  10]
z_top =      [  -5,   25,  35, 30, 26,  22,  16,  12,   8,   6,   4]
z_bot =      [ -15,  -20, -45,-68,-68, -58, -42, -28, -18, -12,  -6]

pts_upper_r = [proj(x, w, zt) for x, w, zt in zip(x_stations, w_stations, z_top)]
pts_lower_r = [proj(x, w, zb) for x, w, zb in zip(x_stations[::-1], w_stations[::-1], z_bot[::-1])]
fuselage_poly_r = patches.Polygon(pts_upper_r + pts_lower_r, closed=True,
                                  facecolor='#1e293b', edgecolor='#38bdf8', linewidth=1.5, alpha=0.55, zorder=5)
ax_hero.add_patch(fuselage_poly_r)

pts_upper_l = [proj(x, -w, zt) for x, w, zt in zip(x_stations, w_stations, z_top)]
pts_lower_l = [proj(x, -w, zb) for x, w, zb in zip(x_stations[::-1], w_stations[::-1], z_bot[::-1])]
fuselage_poly_l = patches.Polygon(pts_upper_l + pts_lower_l, closed=True,
                                  facecolor='#0f172a', edgecolor='#64748b', linewidth=1.2, alpha=0.45, zorder=4)
ax_hero.add_patch(fuselage_poly_l)

# 2. Hooked Raptor Beak
beak_apex = proj(-145, 0, -15)
beak_top = proj(-110, 0, 20)
beak_lat_r = proj(-110, 14, 0)
beak_poly_hero = patches.Polygon([beak_apex, beak_top, beak_lat_r], closed=True,
                                 facecolor='#f59e0b', edgecolor='#d97706', linewidth=1.5, zorder=9)
ax_hero.add_patch(beak_poly_hero)

# Raptor Brow Ridge & Eye
brow_pt1 = proj(-90, 22, 28)
brow_pt2 = proj(-65, 26, 24)
ax_hero.plot([brow_pt1[0], brow_pt2[0]], [brow_pt1[1], brow_pt2[1]], color='#facc15', linewidth=3.5, zorder=10)
eye_pt = proj(-75, 24, 20)
ax_hero.scatter([eye_pt[0]], [eye_pt[1]], color='#fbbf24', s=80, edgecolors='#000', linewidth=1.5, zorder=11)
ax_hero.scatter([eye_pt[0]], [eye_pt[1]], color='#000000', s=30, zorder=12)

# 3. Central Spine (15x15mm CFRP square boom)
sp_pt1 = proj(0, 0, 0)
sp_pt2 = proj(580, 0, 0)
ax_hero.plot([sp_pt1[0], sp_pt2[0]], [sp_pt1[1], sp_pt2[1]], color='#e2e8f0', linewidth=5.0, alpha=0.9, zorder=6)

# 4. Internal Dual Motors & Gearboxes
m_l = proj(35, -30, -12)
m_r = proj(35, 30, -12)
ax_hero.scatter([m_l[0], m_r[0]], [m_l[1], m_r[1]], color='#2563eb', s=160, edgecolors='#60a5fa', linewidth=2, zorder=7)

# Motor Leader Callout (Placed cleanly towards top-left)
ax_hero.annotate('Twin 2830 Outrunners\n(Decoupled Flapping Drives)',
                 xy=(m_r[0], m_r[1]), xytext=(m_r[0] + 45, m_r[1] + 90),
                 arrowprops=dict(arrowstyle='->', color='#60a5fa', lw=1.5),
                 color='#93c5fd', fontsize=8.5, fontweight='bold', zorder=15,
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#0f172a', edgecolor='#60a5fa', alpha=0.9))

# Flapping Hinge Cleats
h_l = proj(45, -45, 0)
h_r = proj(45, 45, 0)
ax_hero.scatter([h_l[0], h_r[0]], [h_l[1], h_r[1]], color='#fbbf24', s=120, edgecolors='#000', linewidth=1.8, zorder=8)

# Battery in Ventral Keel
bat_pt = proj(15, 0, -50)
ax_hero.scatter([bat_pt[0]], [bat_pt[1]], color='#059669', s=180, marker='s', edgecolors='#34d399', linewidth=2, zorder=7)
ax_hero.annotate('3S 1300mAh LiPo Battery\n(Low Ventral Keel Mount)',
                 xy=(bat_pt[0], bat_pt[1]), xytext=(bat_pt[0] - 130, bat_pt[1] - 35),
                 arrowprops=dict(arrowstyle='->', color='#34d399', lw=1.2),
                 color='#6ee7b7', fontsize=8, fontweight='bold', zorder=15,
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#064e3b', edgecolor='#34d399', alpha=0.9))

# Center of Mass (CoM) Target Marker (Cleanly placed towards lower-left)
com_pt = proj(87, 0, -11.5)
ax_hero.scatter([com_pt[0]], [com_pt[1]], color='#facc15', s=260, marker='o', edgecolors='#000', linewidth=2.5, zorder=13)
ax_hero.scatter([com_pt[0]], [com_pt[1]], color='#000', s=260, marker='+', linewidth=2.5, zorder=14)

ax_hero.annotate('Target Center of Mass (CoM)\nX = 87.0 mm (36.3% MAC)\nZ = +11.5 mm (Nadir Pendulum Arm)',
                 xy=(com_pt[0], com_pt[1]), xytext=(com_pt[0] - 80, com_pt[1] - 90),
                 arrowprops=dict(arrowstyle='->', color='#facc15', lw=1.5),
                 color='#fde047', fontsize=8.5, fontweight='bold', zorder=15,
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#1e293b', edgecolor='#facc15', alpha=0.9))

# 5. Wings in Dynamic High-Lift Flapping Flight
span_pts_s = np.linspace(45, 750, 35)
le_x_s = 15 * np.sin(np.pi * (span_pts_s - 45)/705)**1.5 + 40 * ((span_pts_s - 45)/705)**2
spar_z_s = (span_pts_s - 45) * np.tan(np.radians(8.0)) + 15 * ((span_pts_s - 45)/705)**2
te_x_s = 300 - 140 * ((span_pts_s - 45)/705)**0.85
te_z_s = spar_z_s - 20

spar_pts_hero = [proj(x, y, z) for x, y, z in zip(le_x_s, span_pts_s, spar_z_s)]
te_pts_hero = [proj(x, y, z) for x, y, z in zip(te_x_s, span_pts_s, te_z_s)]

wing_poly_hero = patches.Polygon(spar_pts_hero + te_pts_hero[::-1], closed=True,
                                 facecolor='#0284c7', edgecolor='#38bdf8', linewidth=1.5, alpha=0.32, zorder=3)
ax_hero.add_patch(wing_poly_hero)

spar_x_h, spar_y_h = zip(*spar_pts_hero)
ax_hero.plot(spar_x_h[:20], spar_y_h[:20], color='#ef4444', linewidth=5.5, zorder=6, solid_capstyle='round')
ax_hero.plot(spar_x_h[19:], spar_y_h[19:], color='#f87171', linewidth=3.8, zorder=6, solid_capstyle='round')

battens_hero = [130, 230, 340, 460, 580, 680]
for by in battens_hero:
    bx_le = np.interp(by, span_pts_s, le_x_s)
    bz_le = np.interp(by, span_pts_s, spar_z_s)
    bx_te = np.interp(min(by + 65, 740), span_pts_s, te_x_s)
    bz_te = np.interp(min(by + 65, 740), span_pts_s, te_z_s)
    
    b_le_p = proj(bx_le, by, bz_le)
    b_te_p = proj(bx_te, min(by + 65, 740), bz_te)
    ax_hero.plot([b_le_p[0], b_te_p[0]], [b_le_p[1], b_te_p[1]], color='#38bdf8', linewidth=2.0, zorder=5)

# Emarginated Primary Feathers (P6-P10)
prim_s = [
    {"name": "P6",  "rx": 150, "ry": 580, "tx": 230, "ty": 660, "tz": 40},
    {"name": "P7",  "rx": 130, "ry": 625, "tx": 200, "ty": 695, "tz": 55},
    {"name": "P8",  "rx": 105, "ry": 670, "tx": 165, "ty": 725, "tz": 72},
    {"name": "P9",  "rx": 75,  "ry": 710, "tx": 120, "ty": 745, "tz": 90},
    {"name": "P10", "rx": 40,  "ry": 745, "tx": 65,  "ty": 755, "tz": 108},
]
for p in prim_s:
    p_r = proj(p["rx"], p["ry"], 25)
    p_t = proj(p["tx"], p["ty"], p["tz"])
    ax_hero.plot([p_r[0], p_t[0]], [p_r[1], p_t[1]], color='#c084fc', linewidth=2.5, zorder=6)
    ax_hero.scatter([p_t[0]], [p_t[1]], color='#e9d5ff', s=25, zorder=7)

ax_hero.text(p_t[0] + 15, p_t[1] + 10, 'Emarginated Primaries\n(P6-P10 Slotted Tips)\nReduces Induced Drag by 12%',
             color='#c084fc', fontsize=8, fontweight='bold')

# Port Wing (Biomimetic Plumage)
spar_pts_port = [proj(x, -y, z) for x, y, z in zip(le_x_s, span_pts_s, spar_z_s)]
te_pts_port = [proj(x, -y, z) for x, y, z in zip(te_x_s, span_pts_s, te_z_s)]
wing_poly_port = patches.Polygon(spar_pts_port + te_pts_port[::-1], closed=True,
                                 facecolor='#1c1917', edgecolor='#78716c', linewidth=1.5, alpha=0.85, zorder=3)
ax_hero.add_patch(wing_poly_port)
spar_px_h, spar_py_h = zip(*spar_pts_port)
ax_hero.plot(spar_px_h, spar_py_h, color='#57534e', linewidth=3.5, zorder=4)

# 6. Tail Retrix Fan
tail_pivot = proj(580, 0, 0)
for ang in np.linspace(-28, 28, 12):
    rad = np.radians(ang)
    t_len = 190 - 15 * np.abs(ang)/28.0
    t_tip = proj(580 + t_len * np.cos(rad), t_len * np.sin(rad), 10)
    ax_hero.plot([tail_pivot[0], t_tip[0]], [tail_pivot[1], t_tip[1]], color='#94a3b8', linewidth=1.6, zorder=4)

ax_hero.scatter([tail_pivot[0]], [tail_pivot[1]], color='#10b981', s=120, marker='D', edgecolors='#fff', zorder=8)
ax_hero.text(tail_pivot[0] + 30, tail_pivot[1] - 15, '2-DOF Articulated Fan Tail\n(±25° Pitch Trim / ±20° Yaw)',
             color='#6ee7b7', fontsize=8.5, fontweight='bold')

# Callouts
ax_hero.annotate('Hooked Raptor Beak\n(Impact Bumper & Pitot Housing)',
                 xy=(beak_apex[0], beak_apex[1]), xytext=(-130, 480),
                 arrowprops=dict(arrowstyle='->', color='#f59e0b', lw=1.5),
                 color='#fde68a', fontsize=8.5, fontweight='bold',
                 bbox=dict(boxstyle='round,pad=0.4', facecolor='#1e293b', edgecolor='#f59e0b', alpha=0.9))

ax_hero.annotate('Aggressive Brow Ridge\n(Canopy Latch & Flow Tripper)',
                 xy=(brow_pt2[0], brow_pt2[1]), xytext=(-130, 360),
                 arrowprops=dict(arrowstyle='->', color='#facc15', lw=1.5),
                 color='#fef08a', fontsize=8.5, fontweight='bold',
                 bbox=dict(boxstyle='round,pad=0.4', facecolor='#1e293b', edgecolor='#facc15', alpha=0.9))

ax_hero.annotate('Tapered Carbon Spar\n(8mm OD Root -> 6mm OD Tip)',
                 xy=(spar_x_h[12], spar_y_h[12]), xytext=(120, 480),
                 arrowprops=dict(arrowstyle='->', color='#ef4444', lw=1.5),
                 color='#fca5a5', fontsize=8.5, fontweight='bold',
                 bbox=dict(boxstyle='round,pad=0.4', facecolor='#1e293b', edgecolor='#ef4444', alpha=0.9))

# ==========================================
# PANEL 2: BIOLOGICAL ANATOMY COMPARISON
# ==========================================
ax_bio = fig.add_subplot(gs[0, 1])
ax_bio.set_facecolor('#0f172a')
ax_bio.set_xticks([])
ax_bio.set_yticks([])
for spine in ax_bio.spines.values():
    spine.set_color('#1e293b')
    spine.set_linewidth(1.5)

ax_bio.text(0.04, 0.90, "BIOLOGICAL RAPTOR ANATOMY: GOLDEN vs. BALD EAGLE",
            color='#ffffff', fontsize=11, fontweight='bold', transform=ax_bio.transAxes)

ax_bio.text(0.04, 0.72,
            "1. Golden Eagle (Aquila chrysaetos) — Soaring & Uplift Specialist\n"
            "   • Morphology: Broad high-camber wings, slotted primaries (P6-P10), wedge-shaped tail.\n"
            "   • Plumage: Deep chocolate/umber body with rich golden-tawny cervical nape hackles.\n"
            "   • Cranial: Amber irises, recessed eyes beneath pronounced supraorbital overhang.\n"
            "   • Aerodynamic Role: Optimized for thermal soaring, high L/D, and gust penetration.",
            color='#fde68a', fontsize=8.2, transform=ax_bio.transAxes, family='sans-serif')

ax_bio.text(0.04, 0.32,
            "2. Bald Eagle (Haliaeetus leucocephalus) — High Maneuverability Sea Eagle\n"
            "   • Morphology: Deeply curved culmen beak, wide fanned rectrices, massive sternal keel.\n"
            "   • Plumage: Striking high-contrast white head & tail, obsidian brown-black torso.\n"
            "   • Cranial: Piercing pale-yellow eyes, bright chrome-yellow beak, aggressive brow cowl.\n"
            "   • Aerodynamic Role: Exceptional low-speed glide, high roll damping, large tail authority.",
            color='#bae6fd', fontsize=8.2, transform=ax_bio.transAxes, family='sans-serif')

ax_bio.text(0.04, 0.06,
            "DESIGN SYNTHESIS: We combine the Golden Eagle's high-efficiency soaring planform (AR=6.25)\n"
            "with the Bald Eagle's distinctive predatory cranial aesthetics and deep chest volume.",
            color='#4ade80', fontsize=8.2, fontweight='bold', transform=ax_bio.transAxes)

# ==========================================
# PANEL 3: BIOMIMETIC TRANSLATION MATRIX
# ==========================================
ax_mat = fig.add_subplot(gs[1, 1])
ax_mat.set_facecolor('#0f172a')
ax_mat.set_xticks([])
ax_mat.set_yticks([])
for spine in ax_mat.spines.values():
    spine.set_color('#1e293b')
    spine.set_linewidth(1.5)

ax_mat.text(0.04, 0.90, "BIOMIMETIC TRANSLATION MATRIX FOR MODEL-MAKERS",
            color='#ffffff', fontsize=11, fontweight='bold', transform=ax_mat.transAxes)

col_x = [0.03, 0.32, 0.65]
headers = ["Biological Feature", "Robotic Engineering Role", "Student Fabrication Method"]
for cx, h in zip(col_x, headers):
    ax_mat.text(cx, 0.77, h, color='#38bdf8', fontsize=8.5, fontweight='bold', transform=ax_mat.transAxes)
ax_mat.plot([0.02, 0.98], [0.73, 0.73], color='#334155', linewidth=1.2, transform=ax_mat.transAxes)

rows = [
    ("Hooked Beak & Nares", "Impact bumper + Pitot/FPV housing", "LW-PLA 3D print (0.4mm nozzle, 3% infill)"),
    ("Supraorbital Brow Ridge", "Canopy magnetic lock & flow splitter", "Integrated CAD cowl rib; neodymium magnets"),
    ("Muscular Pectoral Keel", "Twin 2830 motor & gearbox chassis", "2-piece clamshell nacelle (PETG or LW-PLA)"),
    ("Slender Flexible Neck", "Vibration isolator & drag fairing", "Molded silicone sleeve or thin PETG collar"),
    ("Slotted Primaries (P6-10)", "Tip vortex diffusers (reduces CDi)", "1.5mm CFRP rod fingers + Icarex skin"),
    ("12-Retrix Fan Tail", "2-DOF Pitch elevator & Yaw damping", "Articulated CFRP frame + dual 9g metal servos")
]

y_pos = 0.63
for r in rows:
    ax_mat.text(col_x[0], y_pos, r[0], color='#f1f5f9', fontsize=7.6, fontweight='bold', transform=ax_mat.transAxes)
    ax_mat.text(col_x[1], y_pos, r[1], color='#cbd5e1', fontsize=7.6, transform=ax_mat.transAxes)
    ax_mat.text(col_x[2], y_pos, r[2], color='#93c5fd', fontsize=7.6, family='monospace', transform=ax_mat.transAxes)
    y_pos -= 0.10

# ==========================================
# PANEL 4: FLIGHT PERFORMANCE & MASS SPECIFICATIONS
# ==========================================
ax_spec = fig.add_subplot(gs[2, 1])
ax_spec.set_facecolor('#0f172a')
ax_spec.set_xticks([])
ax_spec.set_yticks([])
for spine in ax_spec.spines.values():
    spine.set_color('#1e293b')
    spine.set_linewidth(1.5)

ax_spec.text(0.04, 0.90, "ROBOTIC EAGLE ENGINEERING SPECIFICATIONS",
             color='#ffffff', fontsize=11, fontweight='bold', transform=ax_spec.transAxes)

spec_items = [
    ("Total Wingspan (b):", "1.50 m (1500 mm)", "Aspect Ratio (AR):", "6.25"),
    ("Mean Chord (c_mac):", "0.24 m (240 mm)", "Total Wing Area (S):", "0.360 m²"),
    ("All-Up Weight (AUW):", "0.950 kg (950 g)", "Wing Loading (W/S):", "25.88 N/m²"),
    ("Cruise Speed (V):", "8.5 m/s (30.6 km/h)", "Flapping Freq (f):", "3.20 Hz (2.5-4.0 Hz)"),
    ("Stroke Angle (Φ):", "55° (+35° / -20°)", "Target CG Station:", "X = 87.0 mm (36.3% MAC)"),
    ("Static Margin (SM):", "+11.5% to +18.3%", "Vertical Center (Z_CoM):", "+11.5 mm (Nadir Arm)")
]

y_sp = 0.74
for line in spec_items:
    ax_spec.text(0.04, y_sp, line[0], color='#94a3b8', fontsize=7.8, transform=ax_spec.transAxes)
    ax_spec.text(0.28, y_sp, line[1], color='#38bdf8', fontsize=7.8, fontweight='bold', transform=ax_spec.transAxes)
    ax_spec.text(0.52, y_sp, line[2], color='#94a3b8', fontsize=7.8, transform=ax_spec.transAxes)
    ax_spec.text(0.78, y_sp, line[3], color='#facc15', fontsize=7.8, fontweight='bold', transform=ax_spec.transAxes)
    y_sp -= 0.095

# Clean colorway palette row at the bottom
ax_spec.plot([0.02, 0.98], [0.18, 0.18], color='#334155', linewidth=1.0, transform=ax_spec.transAxes)
ax_spec.text(0.04, 0.08, "COLORWAYS:", color='#ffffff', fontsize=7.6, fontweight='bold', transform=ax_spec.transAxes)
ax_spec.text(0.20, 0.08, "Golden Eagle: Bronze Umber / Tawny Amber / Matte Carbon Black", color='#f59e0b', fontsize=7.4, transform=ax_spec.transAxes)
ax_spec.text(0.20, 0.01, "Bald Eagle: Snow White Head & Tail / Obsidian Torso / Raptor Yellow Beak", color='#e2e8f0', fontsize=7.4, transform=ax_spec.transAxes)

# Save figure
output_path = r'c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals\Overall_Concept.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
plt.close()

print(f"Successfully generated updated: {output_path}")
