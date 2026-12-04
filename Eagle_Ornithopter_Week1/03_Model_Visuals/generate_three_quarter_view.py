import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import os

# Create 3D figure
fig = plt.figure(figsize=(19, 13), dpi=300)
fig.patch.set_facecolor('#0b1120') # Deep technical slate navy

# Setup 3D axis
ax = fig.add_subplot(111, projection='3d')
ax.set_facecolor('#0b1120')

# Disable 3D panes & grid for clean studio presentation
ax.grid(False)
ax.xaxis.pane.fill = False
ax.yaxis.pane.fill = False
ax.zaxis.pane.fill = False
ax.xaxis.pane.set_edgecolor('#1e293b')
ax.yaxis.pane.set_edgecolor('#1e293b')
ax.zaxis.pane.set_edgecolor('#1e293b')

# 1. CENTRAL CARBON FIBER SPINE BOOM (15x15mm square tube from X = 0 to 580)
spine_x = np.array([0, 580])
spine_y = np.array([0, 0])
spine_z = np.array([0, 0])
ax.plot(spine_x, spine_y, spine_z, color='#e2e8f0', linewidth=6.5, label='15x15mm Carbon Fiber Spine Boom')

# 2. FUSELAGE NACELLE & HEAD WIREFRAME / SURFACE
fuselage_x_stations = [-140, -115, -80, -40, 0, 45, 90, 150, 230, 320, 420, 520, 580]
half_widths =         [   2,   15,  26,  34, 50, 54, 50,  42,  32,  24,  18,  14,  10]
heights_top =         [  -5,   15,  32,  38, 30, 26, 22,  16,  12,   9,   7,   5,   4]
heights_bot =         [ -15,  -15, -25, -45,-65,-68,-60, -45, -30, -20, -14, -10,  -6]

u_theta = np.linspace(0, 2*np.pi, 24)
for i in range(len(fuselage_x_stations) - 1):
    x1, x2 = fuselage_x_stations[i], fuselage_x_stations[i+1]
    w1, w2 = half_widths[i], half_widths[i+1]
    ht1, ht2 = heights_top[i], heights_top[i+1]
    hb1, hb2 = heights_bot[i], heights_bot[i+1]
    
    y1 = w1 * np.cos(u_theta)
    z1 = np.where(np.sin(u_theta) >= 0, ht1 * np.sin(u_theta), -hb1 * np.sin(u_theta))
    y2 = w2 * np.cos(u_theta)
    z2 = np.where(np.sin(u_theta) >= 0, ht2 * np.sin(u_theta), -hb2 * np.sin(u_theta))
    
    color_ring = '#38bdf8' if 0 <= x1 <= 150 else '#64748b'
    ax.plot(np.full_like(y1, x1), y1, z1, color=color_ring, alpha=0.35, linewidth=1.0)
    
    quad_faces = []
    for j in range(len(u_theta)-1):
        quad = [
            [x1, y1[j], z1[j]],
            [x1, y1[j+1], z1[j+1]],
            [x2, y2[j+1], z2[j+1]],
            [x2, y2[j], z2[j]]
        ]
        quad_faces.append(quad)
    
    shell_color = '#0284c7' if 0 <= x1 <= 150 else '#1e293b'
    poly_collection = Poly3DCollection(quad_faces, alpha=0.18, facecolor=shell_color, edgecolor=color_ring, linewidth=0.5)
    ax.add_collection3d(poly_collection)

# 3. HOOKED RAPTOR BEAK
beak_apex = [-145, 0, -15]
beak_base_top = [-115, 0, 18]
beak_base_lat1 = [-115, 14, 0]
beak_base_lat2 = [-115, -14, 0]
beak_base_bot = [-115, 0, -18]

beak_facets = [
    [beak_apex, beak_base_top, beak_base_lat1],
    [beak_apex, beak_base_top, beak_base_lat2],
    [beak_apex, beak_base_bot, beak_base_lat1],
    [beak_apex, beak_base_bot, beak_base_lat2]
]
beak_poly = Poly3DCollection(beak_facets, facecolor='#f59e0b', edgecolor='#d97706', alpha=0.92, linewidth=1.5)
ax.add_collection3d(beak_poly)

# Supraorbital Ridges (Eyebrows)
ax.plot([-95, -70], [22, 26], [32, 28], color='#facc15', linewidth=4.0)
ax.plot([-95, -70], [-22, -26], [32, 28], color='#facc15', linewidth=4.0)
ax.scatter([-75, -75], [24, -24], [25, 25], color='#fbbf24', s=60, edgecolors='#000', linewidth=1.5)

# 4. INTERNAL POWERTRAIN & GEARBOX
for ym in [-30, 30]:
    z_cyl = np.linspace(-22, -2, 8)
    theta_cyl = np.linspace(0, 2*np.pi, 16)
    theta_mesh, z_mesh = np.meshgrid(theta_cyl, z_cyl)
    x_mesh = 35 + 14 * np.cos(theta_mesh)
    y_mesh = ym + 14 * np.sin(theta_mesh)
    ax.plot_surface(x_mesh, y_mesh, z_mesh, color='#1d4ed8', alpha=0.85, edgecolor='#60a5fa', linewidth=0.5)

for yg in [-35, 35]:
    gx = [30, 55, 55, 30, 30]
    gy = [yg-10, yg-10, yg+10, yg+10, yg-10]
    gz = [0, 0, 0, 0, 0]
    ax.plot(gx, gy, gz, color='#818cf8', linewidth=2.0)
    ax.scatter([45], [yg], [10], color='#fbbf24', s=80, edgecolors='#000')
    sign = 1 if yg > 0 else -1
    ax.plot([45, 45], [yg, sign * 45], [10, 20], color='#f43f5e', linewidth=4.0)

# Flapping Hinge Cleats
ax.scatter([45, 45], [-45, 45], [0, 0], color='#fbbf24', s=140, marker='o', edgecolors='#000', linewidth=2.0)

# Battery Pack
bx = [0, 40, 40, 0, 0]
by = [-16, -16, 16, 16, -16]
bz = [-50, -50, -50, -50, -50]
ax.plot(bx, by, bz, color='#34d399', linewidth=2.5)
ax.plot(bx, by, np.array(bz) + 20, color='#34d399', linewidth=2.5)

# Flight Controller Deck
ax.plot([60, 95, 95, 60, 60], [-15, -15, 15, 15, -15], [-15, -15, -15, -15, -15], color='#f59e0b', linewidth=2.0)

# 5. WINGS: THREE-DIMENSIONAL PLANFORM, SPARS & CAMBER
span_pts = np.linspace(45, 750, 40)
le_x = 15 * np.sin(np.pi * (span_pts - 45) / 705) ** 1.5 + 40 * ((span_pts - 45)/705)**2
spar_z = (span_pts - 45) * np.tan(np.radians(4.0)) + 12 * ((span_pts - 45)/705)**2
te_x = 300 - 140 * ((span_pts - 45) / 705) ** 0.85
te_z = spar_z - 15

# Main Spars
ax.plot(le_x[:25], span_pts[:25], spar_z[:25], color='#ef4444', linewidth=6.5, solid_capstyle='round')
ax.plot(le_x[24:], span_pts[24:], spar_z[24:], color='#f87171', linewidth=4.5, solid_capstyle='round')
ax.plot(le_x[:25], -span_pts[:25], spar_z[:25], color='#ef4444', linewidth=6.5, solid_capstyle='round')
ax.plot(le_x[24:], -span_pts[24:], spar_z[24:], color='#f87171', linewidth=4.5, solid_capstyle='round')

# Wing Membranes
n_chord = 10
s_grid, c_grid = np.meshgrid(span_pts, np.linspace(0, 1, n_chord))
x_surf_r = (1 - c_grid) * np.interp(s_grid, span_pts, le_x) + c_grid * np.interp(s_grid, span_pts, te_x)
y_surf_r = s_grid
z_surf_r = (1 - c_grid) * np.interp(s_grid, span_pts, spar_z) + c_grid * np.interp(s_grid, span_pts, te_z) + 16 * np.sin(np.pi * c_grid)

ax.plot_surface(x_surf_r, y_surf_r, z_surf_r, alpha=0.35, color='#0284c7', edgecolor='#38bdf8', linewidth=0.2)
ax.plot_surface(x_surf_r, -y_surf_r, z_surf_r, alpha=0.55, color='#1c1917', edgecolor='#78716c', linewidth=0.2)

# Battens
batten_y_stations = [120, 210, 310, 420, 530, 640]
for by in batten_y_stations:
    bx_le = np.interp(by, span_pts, le_x)
    bz_le = np.interp(by, span_pts, spar_z)
    te_y_target = by + 65
    bx_te = np.interp(min(te_y_target, 740), span_pts, te_x)
    bz_te = np.interp(min(te_y_target, 740), span_pts, te_z)
    
    b_pts = np.linspace(0, 1, 15)
    bx_arc = (1 - b_pts) * bx_le + b_pts * bx_te
    by_arc = (1 - b_pts) * by + b_pts * min(te_y_target, 740)
    bz_arc = (1 - b_pts) * bz_le + b_pts * bz_te + 15 * np.sin(np.pi * b_pts)
    
    ax.plot(bx_arc, by_arc, bz_arc, color='#38bdf8', linewidth=2.5)
    ax.plot(bx_arc, -by_arc, bz_arc, color='#a8a29e', linewidth=2.0)

# Primaries
primaries_3d = [
    {"name": "P6",  "root_y": 570, "tip_x": 230, "tip_y": 660, "dz": 10},
    {"name": "P7",  "root_y": 615, "tip_x": 200, "tip_y": 695, "dz": 20},
    {"name": "P8",  "root_y": 660, "tip_x": 165, "tip_y": 725, "dz": 32},
    {"name": "P9",  "root_y": 705, "tip_x": 120, "tip_y": 745, "dz": 45},
    {"name": "P10", "root_y": 745, "tip_x": 65,  "tip_y": 755, "dz": 60},
]

for p in primaries_3d:
    ry = p["root_y"]
    rx = np.interp(ry, span_pts, le_x)
    rz = np.interp(ry, span_pts, spar_z)
    tx, ty, tz = p["tip_x"], p["tip_y"], rz + p["dz"]
    
    ax.plot([rx, tx], [ry, ty], [rz, tz], color='#c084fc', linewidth=2.8)
    ax.plot([rx, tx], [-ry, -ty], [rz, tz], color='#e2e8f0', linewidth=2.0)

# 6. TAIL FAN
tail_pivot_x = 580
tail_length = 190
for ang in np.linspace(-30, 30, 12):
    rad = np.radians(ang)
    t_len = tail_length - 15 * np.abs(ang)/30.0
    t_tip_x = tail_pivot_x + t_len * np.cos(rad)
    t_tip_y = t_len * 1.05 * np.sin(rad)
    t_tip_z = 8 + 12 * (1 - (np.abs(ang)/30.0)**2)
    ax.plot([tail_pivot_x, t_tip_x], [0, t_tip_y], [0, t_tip_z], color='#94a3b8', linewidth=1.8)

ax.scatter([530, 530], [-18, 18], [0, 0], color='#ef4444', s=60, marker='s', edgecolors='#fff')
ax.plot([530, 575], [-18, -8], [0, 0], color='#f87171', linewidth=2.0)
ax.plot([530, 575], [18, 8], [0, 0], color='#f87171', linewidth=2.0)
ax.scatter([580], [0], [0], color='#10b981', s=100, marker='D', edgecolors='#fff')

# 7. CENTER OF MASS SPHERE
ax.scatter([87], [0], [-11.5], color='#facc15', s=260, marker='o', edgecolors='#000', linewidth=2.5)

# 8. CALLOUT TEXT & ANNOTATIONS (Cleanly separated in 3D space)
ax.text(-150, 0, 50, 'Hooked Raptor Beak\n& Nares Pitot Port', color='#fde68a', fontsize=9.5, fontweight='bold', ha='center')
ax.text(30, 220, 85, 'Wing Root Flapping Cleat (MR684ZZ)\nTwin 2830 Motors & 24:1 Gearbox', color='#38bdf8', fontsize=8.5, fontweight='bold')
ax.text(120, 740, 110, 'Slotted Primaries (P6-P10)\nVortex Diffusion Tips', color='#c084fc', fontsize=9, fontweight='bold')
ax.text(620, 0, 55, '2-DOF Retrix Tail Fan\n(±25° Pitch / ±20° Yaw)', color='#a7f3d0', fontsize=9, fontweight='bold')
ax.text(87, -250, -35, 'Target Center of Mass\nX=87mm, Z=+11.5mm (Nadir)\nPendulum Restoring Arm', color='#fde047', fontsize=8.5, fontweight='bold')

# View orientation
ax.view_init(elev=22, azim=-50)
ax.set_box_aspect((1.3, 1.8, 0.65))

# Tighter limits
ax.set_xlim(-160, 780)
ax.set_ylim(-770, 770)
ax.set_zlim(-90, 180)

ax.set_xlabel('Station X (mm)', color='#94a3b8', fontsize=9, labelpad=5)
ax.set_ylabel('Span Y (mm)', color='#94a3b8', fontsize=9, labelpad=5)
ax.set_zlabel('Elevation Z (mm)', color='#94a3b8', fontsize=9, labelpad=5)
ax.tick_params(colors='#64748b', labelsize=8)

# Title Block on Figure
plt.title("EAGLE-INSPIRED ROBOTIC ORNITHOPTER — 3D ISOMETRIC CHASSIS & MECHANISM CUTAWAY\n"
          "Biomimetic Eagle Fairings Mapped Over Dual Independent Brushless Powertrain & Aeroelastic Wing Skeleton",
          color='#ffffff', fontsize=14, fontweight='bold', pad=15)

plt.tight_layout()
output_path = r'c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\03_Model_Visuals\Three_Quarter_View.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
plt.close()

print(f"Successfully generated updated: {output_path}")
