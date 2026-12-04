"""
Project Aquila: Eagle-Inspired Robotic Ornithopter
Technical Drawing Generator - Part 3: Body, Tail & Exploded Assembly Drawings
DWG-EO-2026-007, DWG-EO-2026-008, DWG-EO-2026-009
"""

import os
import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.path import Path
import drafting_utils as du

OUTPUT_DIR = r"c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\02_Technical_Drawings"

# -------------------------------------------------------------------------
# DRAWING 7: BODY & CHASSIS DIMENSIONS (DWG-EO-2026-007)
# -------------------------------------------------------------------------
def generate_body_dimensions():
    fig, ax = du.create_cad_figure(figsize=(17, 11), dpi=300)
    x0, y0, w, h = du.draw_sheet_border(ax)
    du.draw_title_block(ax, x0, y0, w, h,
                        title="FUSELAGE CHASSIS STRUCTURAL STATIONS & DIMENSIONS",
                        dwg_no="DWG-EO-2026-007",
                        scale="1:4", rev="A.1", sheet="7 OF 9")

    # Layout:
    # Top Half: View 1 - Top Planform View of Fuselage Chassis Frame (X: -200 to +700 mm)
    # Middle: View 2 - Side Elevation of Fuselage Chassis Frame
    # Bottom-Left: View 3 - Transverse Bulkhead Cross-Sections
    # Bottom-Center/Right: Master Fuselage Station Schedule & Notes

    s = 0.28  # 1 mm = 0.28 mm canvas
    # Origin for View 1 (Top View)
    v1_cx = x0 + 75.0
    v1_cy = y0 + h - 55.0

    def to_c1(x, y):
        return v1_cx + x * s, v1_cy + y * s

    # -------------------------------------------------------------------------
    # VIEW 1: TOP PLANFORM VIEW OF CHASSIS (INTERNAL FRAME)
    # -------------------------------------------------------------------------
    # Centerline
    cl_p1 = to_c1(-220, 0)
    cl_p2 = to_c1(720, 0)
    ax.plot([cl_p1[0], cl_p2[0]], [cl_p1[1], cl_p2[1]], color=du.COLOR_CENTER, linewidth=0.7, linestyle='-.')
    ax.text(cl_p2[0] + 2, cl_p2[1], "CL", fontsize=6, fontweight='bold', color=du.COLOR_CENTER, va='center')

    # External Fairing Outline (phantom dashed line)
    fus_top_pts = [
        (-200, 0), (-160, 20), (-120, 32), (-80, 35), (-40, 36), (0, 38),
        (45, 50), (80, 60), (120, 60), (180, 56), (240, 48), (320, 32),
        (400, 24), (500, 20), (700, 140), (700, -140),
        (500, -20), (400, -24), (320, -32), (240, -48), (180, -56), (120, -60),
        (80, -60), (45, -50), (0, -38), (-40, -36), (-80, -35), (-120, -32), (-160, -20)
    ]
    fus_top_c = [to_c1(x, y) for x, y in fus_top_pts]
    ax.add_patch(patches.Polygon(fus_top_c, closed=True, fill=False, edgecolor='#94A3B8', linewidth=1.0, linestyle='--'))

    # Internal Carbon Fiber Side Plates (2.0 mm Carbon Plate, Y = ±30 mm inside torso)
    # Plate runs from X = -10 mm to X = +320 mm
    sp_top_y = 30.0
    sp_bot_y = -30.0
    ax.plot([to_c1(-10, sp_top_y)[0], to_c1(320, sp_top_y)[0]], [to_c1(-10, sp_top_y)[1], to_c1(320, sp_top_y)[1]], color='#1E293B', linewidth=2.2)
    ax.plot([to_c1(-10, sp_bot_y)[0], to_c1(320, sp_bot_y)[0]], [to_c1(-10, sp_bot_y)[1], to_c1(320, sp_bot_y)[1]], color='#1E293B', linewidth=2.2)

    # Transverse Structural Bulkheads (Interlocking Tabs):
    bulkheads = [
        (-80, 35, "B0: HEAD JOINT"),
        (-10, 30, "B1: MOTOR FIREWALL"),
        (35, 30, "B2: GEARBOX FWD"),
        (55, 30, "B3: HINGE / CRANK"),
        (140, 30, "B4: AVIONICS BAY"),
        (320, 30, "B5: TAIL BOOM BULKHEAD")
    ]
    for bx, bw, blbl in bulkheads:
        bp1 = to_c1(bx, -bw)
        bp2 = to_c1(bx, bw)
        ax.plot([bp1[0], bp2[0]], [bp1[1], bp2[1]], color='#0F172A', linewidth=1.6)
        # Tab mortises
        ax.add_patch(patches.Rectangle((bp1[0] - 1.0, bp1[1]), 2.0, bw * 2 * s, facecolor='#64748B', edgecolor='#000', linewidth=0.5))

    # Wing Hinge Clevis Mounts (at X = 45 mm, Y = ±50 mm)
    for hy in [-50, 50]:
        h_pt = to_c1(45, hy)
        ax.add_patch(patches.Rectangle((h_pt[0] - 6.0 * s, h_pt[1] - 8.0 * s), 12.0 * s, 16.0 * s, facecolor='#DC2626', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))
        ax.add_patch(patches.Circle(h_pt, 2.5 * s, facecolor='#FFF', edgecolor=du.COLOR_LINE_HEAVY, linewidth=0.8))
        # Mounting extension out from Y = ±30 to ±50
        plate_anchor = to_c1(45, 30.0 if hy > 0 else -30.0)
        ax.plot([plate_anchor[0], h_pt[0]], [plate_anchor[1], h_pt[1]], color='#DC2626', linewidth=2.0)

    # Tail Boom Structure (Carbon Tube Ø22 mm OD from X = 320 to X = 500)
    tb_p1 = to_c1(320, -11)
    ax.add_patch(patches.Rectangle((tb_p1[0], tb_p1[1]), 180 * s, 22 * s, facecolor='#CBD5E1', edgecolor='#334155', linewidth=1.2))
    ax.text(to_c1(410, 0)[0], to_c1(410, 0)[1], "CARBON TAIL BOOM (Ø22 x 1.0mm)", fontsize=5, fontweight='bold', color='#1E293B', ha='center', va='center')

    # Tail 2-DoF Gimbal Mount at X = 500 mm
    ax.add_patch(patches.Circle(to_c1(500, 0), 4.0 * s, facecolor='#7C3AED', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))

    # Center of Mass (CG) Marker at X = 87.0 mm, Y = 0.0 mm
    cg_top = to_c1(87.0, 0.0)
    du.draw_cg_marker(ax, cg_top[0], cg_top[1], label="CG (X=87.0, Y=0.0)", size=3.5)

    # Dimensions on View 1
    # Total Length: 900.0 mm
    du.draw_dim_h(ax, to_c1(-200, 0)[0], to_c1(700, 0)[0], v1_cy + 42.0, "TOTAL FUSELAGE LENGTH 900.0 mm",
                  ext_y1=v1_cy + 15.0, ext_y2=v1_cy + 15.0, text_offset=2.5, fontsize=7.5)

    # Station Sub-Lengths
    dim_y_sub = v1_cy + 32.0
    du.draw_dim_h(ax, to_c1(-200, 0)[0], to_c1(-80, 0)[0], dim_y_sub, "120.0 HEAD",
                  ext_y1=dim_y_sub - 2, ext_y2=dim_y_sub - 2, text_offset=2.0, fontsize=5.5)
    du.draw_dim_h(ax, to_c1(-80, 0)[0], to_c1(0, 0)[0], dim_y_sub, "80.0 NECK",
                  ext_y1=dim_y_sub - 2, ext_y2=dim_y_sub - 2, text_offset=2.0, fontsize=5.5)
    du.draw_dim_h(ax, to_c1(0, 0)[0], to_c1(320, 0)[0], dim_y_sub, "320.0 TORSO",
                  ext_y1=dim_y_sub - 2, ext_y2=dim_y_sub - 2, text_offset=2.0, fontsize=5.5)
    du.draw_dim_h(ax, to_c1(320, 0)[0], to_c1(500, 0)[0], dim_y_sub, "180.0 BOOM",
                  ext_y1=dim_y_sub - 2, ext_y2=dim_y_sub - 2, text_offset=2.0, fontsize=5.5)
    du.draw_dim_h(ax, to_c1(500, 0)[0], to_c1(700, 0)[0], dim_y_sub, "200.0 TAIL",
                  ext_y1=dim_y_sub - 2, ext_y2=dim_y_sub - 2, text_offset=2.0, fontsize=5.5)

    # Width between hinges: 100.0 mm
    du.draw_dim_v(ax, to_c1(45, -50)[1], to_c1(45, 50)[1], to_c1(45, 0)[0] - 12.0, "100.0 HINGE SPAN",
                  ext_x1=to_c1(45, 0)[0], ext_x2=to_c1(45, 0)[0], text_offset=-2.5, fontsize=5.5, color='#DC2626')

    # Max Fairing Width: 120.0 mm
    du.draw_dim_v(ax, to_c1(100, -60)[1], to_c1(100, 60)[1], to_c1(100, 0)[0] + 18.0, "MAX WIDTH 120.0",
                  ext_x1=to_c1(100, 0)[0], ext_x2=to_c1(100, 0)[0], text_offset=2.5, fontsize=5.5)

    # Chassis Frame Plate Width: 60.0 mm
    du.draw_dim_v(ax, to_c1(200, -30)[1], to_c1(200, 30)[1], to_c1(200, 0)[0] + 8.0, "60.0 PLATE SPACING",
                  ext_x1=to_c1(200, 0)[0], ext_x2=to_c1(200, 0)[0], text_offset=2.0, fontsize=5.0)

    ax.text(to_c1(-200, 0)[0], v1_cy + 22.0, "VIEW 1: TOP PLANFORM - STRUCTURAL CHASSIS & BULKHEAD LAYOUT (SCALE 1:4)",
            fontsize=7.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    # -------------------------------------------------------------------------
    # VIEW 2: SIDE ELEVATION OF FUSELAGE CHASSIS (SCALE 1:4)
    # -------------------------------------------------------------------------
    v2_cx = v1_cx
    v2_cy = y0 + 130.0

    def to_c2(x, z):
        return v2_cx + x * s, v2_cy + z * s

    # Datum Line (Hinge Plane Z = 0)
    ax.plot([to_c2(-220, 0)[0], to_c2(720, 0)[0]], [to_c2(-220, 0)[1], to_c2(720, 0)[1]], color=du.COLOR_DATUM, linewidth=0.7, linestyle=':')
    ax.text(to_c2(-225, 0)[0], to_c2(-225, 0)[1], "Z = 0.0", fontsize=5.5, fontweight='bold', color=du.COLOR_DATUM, ha='right', va='center')

    # Side Profile Outline (Fairing in phantom line)
    fus_side_pts = [
        (-200, -10), (-160, 20), (-120, 26), (-80, 22), (-40, 25), (0, 32),
        (60, 42), (120, 45), (200, 40), (280, 28), (320, 18), (440, 11), (500, 8),
        (700, 22), (695, 12), (500, -12), (440, -14), (320, -18), (240, -38),
        (160, -58), (100, -65), (40, -62), (0, -52), (-40, -42), (-80, -35), (-120, -28), (-160, -18)
    ]
    fus_side_c = [to_c2(x, z) for x, z in fus_side_pts]
    ax.add_patch(patches.Polygon(fus_side_c, closed=True, fill=False, edgecolor='#94A3B8', linewidth=1.0, linestyle='--'))

    # Carbon Fiber Side Plate (Profile)
    plate_side_pts = [
        (-10, 28), (45, 32), (140, 32), (320, 15), (320, -15), (140, -45), (45, -55), (-10, -40)
    ]
    ax.add_patch(patches.Polygon([to_c2(x, z) for x, z in plate_side_pts], closed=True,
                                 facecolor='#E2E8F0', edgecolor='#1E293B', linewidth=1.5))

    # Bulkhead vertical slots & standoffs
    for bx, z_top, z_bot in [(-10, 28, -40), (35, 30, -52), (55, 32, -55), (140, 32, -45), (320, 15, -15)]:
        p_up = to_c2(bx, z_top)
        p_dn = to_c2(bx, z_bot)
        ax.plot([p_up[0], p_dn[0]], [p_up[1], p_dn[1]], color='#0F172A', linewidth=1.8)

    # Battery Tray (Slotted Rails for CG Tuning at Z = -35 to -55)
    bat_rail = to_c2(-50, -50)
    ax.add_patch(patches.Rectangle((bat_rail[0], bat_rail[1]), 120 * s, 18 * s, facecolor='#FEF08A', edgecolor='#D97706', linewidth=1.0))
    ax.text(bat_rail[0] + 60 * s, bat_rail[1] + 9 * s, "BATTERY CG TRAY (±25mm SLIDING)", fontsize=4.8, fontweight='bold', color='#92400E', ha='center', va='center')

    # Wing Hinge Axis Marker at X = 45 mm, Z = 0 mm
    h_side = to_c2(45, 0)
    ax.add_patch(patches.Circle(h_side, 2.5 * s, facecolor='#DC2626', edgecolor=du.COLOR_LINE_HEAVY, linewidth=0.8))

    # Center of Mass (CG) at X = 87.0 mm, Z = -11.5 mm
    cg_side = to_c2(87.0, -11.5)
    du.draw_cg_marker(ax, cg_side[0], cg_side[1], label="CG (Z = -11.5 mm)", size=3.5)

    # Dimensions on View 2
    # Body Height: 110.0 mm
    du.draw_dim_v(ax, to_c2(100, -65)[1], to_c2(120, 45)[1], to_c2(-200, 0)[0] - 15.0, "TOTAL HEIGHT 110.0 mm",
                  ext_x1=to_c2(100, 0)[0], ext_x2=to_c2(120, 0)[0], text_offset=-2.5, fontsize=6.5)

    # Hinge Location from RLE: 45.0 mm
    du.draw_dim_h(ax, to_c2(0, 0)[0], to_c2(45, 0)[0], to_c2(0, 36)[1], "45.0",
                  ext_y1=to_c2(0, 0)[1], ext_y2=h_side[1], text_offset=2.0, fontsize=5.5, color='#DC2626')

    # CG Location from RLE: 87.0 mm
    du.draw_dim_h(ax, to_c2(0, 0)[0], to_c2(87, 0)[0], to_c2(0, -62)[1], "87.0 CG (30% MAC)",
                  ext_y1=to_c2(0, 0)[1], ext_y2=cg_side[1], text_offset=-2.0, fontsize=5.5, color=du.COLOR_CG)

    ax.text(to_c2(-200, 0)[0], to_c2(-200, 25)[1], "VIEW 2: SIDE ELEVATION - STRUCTURAL BULKHEADS & CHASSIS RAILS (SCALE 1:4)",
            fontsize=7.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    # -------------------------------------------------------------------------
    # 3. MASTER FUSELAGE STATION SCHEDULE TABLE (LOWER LEFT)
    # -------------------------------------------------------------------------
    tbl_x = x0 + 10.0
    tbl_y = y0 + 68.0
    ax.text(tbl_x, tbl_y + 4, "MASTER FUSELAGE STATIONS & COMPONENT BREAKDOWN SCHEDULE:", fontsize=6.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    headers_f = ["STATION ID", "LOCATION X [mm]", "SECTION WIDTH [mm]", "SECTION HEIGHT [mm]", "PRIMARY STRUCTURE / HARDWARE"]
    col_wf = [25, 25, 28, 28, 45]
    fs_table = [
        ["FS -200 (NOSE)", "-200.0 mm", "15.0 mm", "20.0 mm", "EAGLE BEAK COWL / FPV CAMERA SENSOR"],
        ["FS -80 (HEAD/NECK)", "-80.0 mm", "70.0 mm", "57.0 mm", "BULKHEAD B0 (HEAD QUICK-RELEASE PIN)"],
        ["FS 0 (RLE DATUM)", "0.0 mm (DATUM)", "76.0 mm", "84.0 mm", "WING ROOT LEADING EDGE ALIGNMENT DATUM"],
        ["FS +35 (GEARBOX)", "+35.0 mm", "92.0 mm", "102.0 mm", "BULKHEAD B2 (DUAL-STAGE GEARBOX MOUNT)"],
        ["FS +45 (HINGE)", "+45.0 mm", "100.0 mm (HINGE)", "107.0 mm", "WING FLAPPING HINGES (Ø5mm Ti PINS)"],
        ["FS +87 (CG NOMINAL)", "+87.0 mm", "120.0 mm (MAX)", "110.0 mm (MAX)", "CENTER OF GRAVITY NOMINAL LOCATION (30% MAC)"],
        ["FS +140 (AVIONICS)", "+140.0 mm", "112.0 mm", "95.0 mm", "BULKHEAD B4 (AUTOPILOT / FC ISOLATION TRAY)"],
        ["FS +320 (BOOM JOINT)", "+320.0 mm", "64.0 mm", "36.0 mm", "BULKHEAD B5 (Ø22mm TAIL BOOM CLAMP)"],
        ["FS +500 (GIMBAL)", "+500.0 mm", "40.0 mm", "20.0 mm", "2-DoF TAIL PITCH/YAW GIMBAL PIVOT"],
        ["FS +700 (TAIL TIP)", "+700.0 mm", "280.0 mm (FANNED)", "10.0 mm", "TAIL FAN RECTRICES (10 CARBON BATTENS)"]
    ]

    tx_curr = tbl_x
    row_h = 3.2
    for c_idx, h_text in enumerate(headers_f):
        ax.add_patch(patches.Rectangle((tx_curr, tbl_y - row_h), col_wf[c_idx], row_h, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_THIN, linewidth=0.5))
        ax.text(tx_curr + col_wf[c_idx]/2, tbl_y - row_h/2, h_text, fontsize=4.8, fontweight='bold', ha='center', va='center')
        tx_curr += col_wf[c_idx]

    for r_idx, r_data in enumerate(fs_table):
        ry_pos = tbl_y - (r_idx + 2) * row_h
        tx_curr = tbl_x
        bg_col = '#F8FAFC' if r_idx % 2 == 0 else '#FFFFFF'
        for c_idx, val in enumerate(r_data):
            ax.add_patch(patches.Rectangle((tx_curr, ry_pos), col_wf[c_idx], row_h, facecolor=bg_col, edgecolor=du.COLOR_LINE_THIN, linewidth=0.4))
            ax.text(tx_curr + col_wf[c_idx]/2, ry_pos + row_h/2, val, fontsize=4.6, ha='center', va='center')
            tx_curr += col_wf[c_idx]

    # Notes Block
    notes = [
        "CHASSIS PLATES FABRICATED FROM 2.0 mm 3K TWILL CARBON FIBER PREPREG (QUASI-ISOTROPIC).",
        "STRUCTURAL BULKHEADS INTERLOCK VIA PRECISION CNC TABS AND BONDED WITH LOCTITE EA 9462.",
        "BATTERY COMPARTMENT ENABLES CONTINUOUS MASS BALANCING OVER 50 mm TOTAL TRAVEL.",
        "MAX TORSO WIDTH (120 mm) AND HEIGHT (110 mm) ACCOMMODATE DUAL CRANKS AND MOTOR.",
        "TOTAL WEIGHT TARGET FOR COMPLETE BARE AIRFRAME: 720 GRAMS."
    ]
    du.draw_notes_block(ax, x0 + 160.0, y0 + 65.0, notes, title="FUSELAGE STRUCTURAL NOTES:")

    out_path = os.path.join(OUTPUT_DIR, "Body_Dimensions.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated: {out_path}")


# -------------------------------------------------------------------------
# DRAWING 8: TAIL DIMENSIONS & GIMBAL MECHANISM (DWG-EO-2026-008)
# -------------------------------------------------------------------------
def generate_tail_dimensions():
    fig, ax = du.create_cad_figure(figsize=(17, 11), dpi=300)
    x0, y0, w, h = du.draw_sheet_border(ax)
    du.draw_title_block(ax, x0, y0, w, h,
                        title="TAIL FAN EMPENNAGE & 2-DoF GIMBAL MECHANISM",
                        dwg_no="DWG-EO-2026-008",
                        scale="1:2 & 1:1", rev="A.1", sheet="8 OF 9")

    # Layout:
    # Left Half: View 1 - Tail Fan Planform (Cruising vs. Flared spread) (Scale 1:2)
    # Right-Top: View 2 - Side Elevation of Tail Boom & Gimbal Joint (Scale 1:2)
    # Right-Bottom: View 3 - 2-DoF Gimbal Universal Pivot Mechanical Detail (Scale 1:1)

    # -------------------------------------------------------------------------
    # VIEW 1: TAIL FAN PLANFORM (SCALE 1:2)
    # -------------------------------------------------------------------------
    v1_cx = x0 + 90.0
    v1_cy = y0 + h - 85.0
    s1 = 0.52  # Scale 1:2 factor

    # Tail Pivot at FS +500 mm -> let pivot canvas pos be (v1_cx, v1_cy)
    # Tail fan extends from X = 0 to X = 200 mm (FS +500 to +700 mm)
    # Cruising fan: width 80 mm at root, 280 mm at tip (Y = ±140 mm)
    # Flared fan: width 80 mm at root, 440 mm at tip (Y = ±220 mm)
    def to_c1(x_tail, y_tail):
        return v1_cx + x_tail * s1, v1_cy + y_tail * s1

    # Centerline
    ax.plot([to_c1(-40, 0)[0], to_c1(230, 0)[0]], [to_c1(-40, 0)[1], to_c1(230, 0)[1]], color=du.COLOR_CENTER, linewidth=0.7, linestyle='-.')
    ax.text(to_c1(230, 0)[0] + 3, to_c1(230, 0)[1], "CL", fontsize=6, fontweight='bold', color=du.COLOR_CENTER, va='center')

    # Flared State Outline (Max Braking / Thermal Flared Fan) - Phantom Line
    flared_pts = [
        (0, -40), (40, -90), (100, -150), (160, -200), (200, -220), (205, -180),
        (210, -100), (212, 0), (210, 100), (205, 180), (200, 220), (160, 200),
        (100, 150), (40, 90), (0, 40)
    ]
    ax.add_patch(patches.Polygon([to_c1(x, y) for x, y in flared_pts], closed=True,
                                 facecolor='#FEF3C7', edgecolor='#F59E0B', linewidth=1.2, linestyle='--'))
    ax.text(to_c1(215, 170)[0], to_c1(215, 170)[1], "FLARED FAN ENVELOPE\n(AREA = 0.072 m²)",
            fontsize=5.5, fontweight='bold', color='#B45309')

    # Cruising State Outline (Nominal Fanned Tail, Width = 280 mm) - Solid Line
    cruise_pts = [
        (0, -40), (40, -65), (100, -105), (160, -135), (200, -140), (202, -100),
        (205, -50), (206, 0), (205, 50), (202, 100), (200, 140), (160, 135),
        (100, 105), (40, 65), (0, 40)
    ]
    ax.add_patch(patches.Polygon([to_c1(x, y) for x, y in cruise_pts], closed=True,
                                 facecolor='#F1F5F9', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.6))

    # Structural Carbon Feather Quills (10 Rectrices radiating from pivot)
    n_quills = 10
    quill_spread_angles = np.linspace(-math.radians(35), math.radians(35), n_quills)
    for q_idx, q_ang in enumerate(quill_spread_angles):
        qx_tip = 200 * math.cos(q_ang * 0.9)
        qy_tip = 138 * math.sin(q_ang * 2.3)
        p_q_root = to_c1(0, 0)
        p_q_tip = to_c1(qx_tip, qy_tip)
        ax.plot([p_q_root[0], p_q_tip[0]], [p_q_root[1], p_q_tip[1]], color='#0284C7', linewidth=1.2)
        ax.add_patch(patches.Circle(p_q_tip, 1.2 * s1, facecolor='#0284C7'))

    # Root Pivot Mount (Gimbal Hub at X = 0)
    ax.add_patch(patches.Circle(to_c1(0, 0), 4.5 * s1, facecolor='#7C3AED', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.2))
    ax.text(to_c1(0, 0)[0], to_c1(0, 0)[1] - 8, "2-DoF GIMBAL PIVOT\n(FS +500 mm)", fontsize=5.5, fontweight='bold', color='#6D28D9', ha='center', va='top')

    # Tail Boom extending forward (X < 0)
    ax.add_patch(patches.Rectangle((to_c1(-40, -11)[0], to_c1(-40, -11)[1]), 40 * s1, 22 * s1, facecolor='#94A3B8', edgecolor='#334155', linewidth=1.0))

    # Dimensions for View 1
    # Tail Length: 200.0 mm
    du.draw_dim_h(ax, to_c1(0, 0)[0], to_c1(200, 0)[0], v1_cy + 155.0 * s1, "TAIL LENGTH 200.0 mm",
                  ext_y1=v1_cy, ext_y2=to_c1(200, 0)[1], text_offset=2.5, fontsize=7.0)

    # Root Width: 80.0 mm
    du.draw_dim_v(ax, to_c1(0, -40)[1], to_c1(0, 40)[1], to_c1(0, 0)[0] - 12.0, "80.0 ROOT",
                  ext_x1=to_c1(0, 0)[0], ext_x2=to_c1(0, 0)[0], text_offset=-2.2, fontsize=5.5)

    # Cruising Width: 280.0 mm
    du.draw_dim_v(ax, to_c1(200, -140)[1], to_c1(200, 140)[1], to_c1(200, 0)[0] + 12.0, "CRUISING SPAN 280.0 mm",
                  ext_x1=to_c1(200, 0)[0], ext_x2=to_c1(200, 0)[0], text_offset=2.5, fontsize=6.5)

    # Flared Width: 440.0 mm
    du.draw_dim_v(ax, to_c1(200, -220)[1], to_c1(200, 220)[1], to_c1(200, 0)[0] + 28.0, "FLARED SPAN 440.0 mm",
                  ext_x1=to_c1(200, 0)[0], ext_x2=to_c1(200, 0)[0], text_offset=2.5, fontsize=6.0, color='#B45309')

    ax.text(to_c1(-40, 0)[0], v1_cy + 175.0 * s1, "VIEW 1: TAIL FAN PLANFORM - CRUISING & FLARED GEOMETRY (SCALE 1:2)",
            fontsize=7.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    # -------------------------------------------------------------------------
    # VIEW 2: SIDE ELEVATION OF TAIL BOOM & PITCH GIMBAL (SCALE 1:2)
    # -------------------------------------------------------------------------
    v2_cx = x0 + 265.0
    v2_cy = y0 + h - 60.0
    s2 = 0.52

    def to_c2(x_tail, z_tail):
        return v2_cx + x_tail * s2, v2_cy + z_tail * s2

    # Boom Centerline
    ax.plot([to_c2(-80, 0)[0], to_c2(220, 0)[0]], [to_c2(-80, 0)[1], to_c2(220, 0)[1]], color=du.COLOR_CENTER, linewidth=0.7, linestyle='-.')

    # Tail Boom Tube (Ø22 mm OD)
    ax.add_patch(patches.Rectangle((to_c2(-80, -11)[0], to_c2(-80, -11)[1]), 80 * s2, 22 * s2, facecolor='#CBD5E1', edgecolor='#334155', linewidth=1.2))

    # Dual Tail Servos inside boom (Pitch & Yaw digital micro servos)
    srv_pos = to_c2(-60, -8)
    ax.add_patch(patches.Rectangle((srv_pos[0], srv_pos[1]), 35 * s2, 16 * s2, facecolor='#DDD6FE', edgecolor='#6D28D9', linewidth=1.0))
    ax.text(srv_pos[0] + 17 * s2, srv_pos[1] + 8 * s2, "KST DS113MG\nDUAL SERVOS", fontsize=4.5, fontweight='bold', color='#5B21B6', ha='center', va='center')

    # Carbon Pushrod (Ø2.0 mm) from servo arm to tail pitch horn
    p_srv_arm = to_c2(-35, 12)
    p_tail_horn = to_c2(10, 16)
    ax.plot([p_srv_arm[0], p_tail_horn[0]], [p_srv_arm[1], p_tail_horn[1]], color='#1E293B', linewidth=1.6)
    ax.add_patch(patches.Circle(p_srv_arm, 1.5 * s2, facecolor='#000'))
    ax.add_patch(patches.Circle(p_tail_horn, 1.5 * s2, facecolor='#000'))
    ax.text((p_srv_arm[0] + p_tail_horn[0])/2, p_tail_horn[1] + 4, "Ø2.0mm CARBON PUSHROD", fontsize=4.8, ha='center', va='bottom')

    # 2-DoF Gimbal Universal Joint at (0, 0)
    g_pivot = to_c2(0, 0)
    ax.add_patch(patches.Circle(g_pivot, 4.0 * s2, facecolor='#7C3AED', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.2))

    # Tail Fan Side Profile in 3 Pitch Positions:
    # Neutral (0°), Pitch Up (+25°), Pitch Down (-25°)
    tail_len = 200.0
    for p_ang, p_style, p_col, p_lbl in [(0, '-', du.COLOR_LINE_HEAVY, "NEUTRAL 0°"),
                                         (25, '--', '#16A34A', "+25.0° PITCH UP"),
                                         (-25, '-.', '#DC2626', "-25.0° PITCH DOWN")]:
        rad = math.radians(p_ang)
        p_tip = to_c2(tail_len * math.cos(rad), tail_len * math.sin(rad))
        ax.plot([g_pivot[0], p_tip[0]], [g_pivot[1], p_tip[1]], color=p_col, linewidth=1.5, linestyle=p_style)
        ax.text(p_tip[0] + 3, p_tip[1], p_lbl, fontsize=5.5, fontweight='bold', color=p_col, va='center')

    # Dimensions for View 2
    du.draw_dim_v(ax, to_c2(0, 0)[1], p_tail_horn[1], to_c2(0, 0)[0] + 16.0 * s2, "16.0 MOMENT ARM",
                  ext_x1=to_c2(0, 0)[0], ext_x2=p_tail_horn[0], text_offset=2.0, fontsize=5.0)

    ax.text(v2_cx - 40, v2_cy + 35.0, "VIEW 2: SIDE ELEVATION - TAIL BOOM & PITCH RANGE (SCALE 1:2)",
            fontsize=7.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    # -------------------------------------------------------------------------
    # VIEW 3: 2-DoF UNIVERSAL GIMBAL JOINT MECHANICAL DETAIL (SCALE 1:1)
    # -------------------------------------------------------------------------
    v3_cx = x0 + 265.0
    v3_cy = y0 + 130.0
    s3 = 1.1

    # Universal Cross Joint / Gimbal Ring (7075-T6 CNC)
    # Pitch Axis (horizontal pin Ø3.0 mm), Yaw Axis (vertical pin Ø3.0 mm)
    ax.add_patch(patches.Rectangle((v3_cx - 15 * s3, v3_cy - 12 * s3), 30 * s3, 24 * s3, fill=False, edgecolor='#64748B', linewidth=0.8, linestyle=':'))
    # Gimbal outer ring
    ax.add_patch(patches.Circle((v3_cx, v3_cy), 12.0 * s3, fill=True, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.4))
    ax.add_patch(patches.Circle((v3_cx, v3_cy), 7.0 * s3, fill=True, facecolor='#FFFFFF', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))

    # Cross pin (Horizontal & Vertical pins)
    ax.plot([v3_cx - 14 * s3, v3_cx + 14 * s3], [v3_cy, v3_cy], color='#DC2626', linewidth=2.5) # Pitch pin
    ax.plot([v3_cx, v3_cx], [v3_cy - 14 * s3, v3_cy + 14 * s3], color='#2563EB', linewidth=2.5) # Yaw pin
    ax.add_patch(patches.Circle((v3_cx, v3_cy), 2.5 * s3, facecolor='#FCD34D', edgecolor='#000', linewidth=0.8))

    ax.text(v3_cx - 18 * s3, v3_cy, "PITCH PIN (Ø3mm Ti)", fontsize=5, fontweight='bold', color='#DC2626', ha='right', va='center')
    ax.text(v3_cx, v3_cy + 16 * s3, "YAW PIN (Ø3mm Ti)", fontsize=5, fontweight='bold', color='#2563EB', ha='center', va='bottom')

    ax.text(v3_cx - 40, v3_cy + 25.0, "VIEW 3: 2-DoF UNIVERSAL GIMBAL JOINT (FULL SCALE 1:1)",
            fontsize=7.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    # 4. Tail Specifications Table (Lower Left)
    tbl_x = x0 + 10.0
    tbl_y = y0 + 68.0
    ax.text(tbl_x, tbl_y + 4, "TAIL EMPENNAGE & CONTROL KINEMATICS SPECIFICATIONS:", fontsize=6.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    headers_t = ["PARAMETER", "DESIGN SPECIFICATION", "OPERATIONAL RANGE", "ACTUATION HARDWARE"]
    col_wt = [35, 35, 38, 45]
    tail_specs = [
        ["TAIL FAN PLANFORM LENGTH", "200.0 mm", "FS +500 mm TO FS +700 mm", "FIXED STRUCTURAL QUILL ROOTS"],
        ["CRUISING TAIL WIDTH", "280.0 mm (FANNED)", "CRUISING L/D SOARING", "NOMINAL TRIM SPREAD"],
        ["MAX FLARED TAIL WIDTH", "440.0 mm (FULL FLARE)", "BRAKING / RAPID DESCENT", "TENSION-LIMITING DACRON WEBBING"],
        ["ACTIVE TAIL LIFTING AREA", "0.072 m² (72,000 mm²)", "SOARING STABILITY", "10 OVERLAPPING FEATHER SLEEVES"],
        ["PITCH CONTROL TRAVEL", "±25.0° (ELEVATOR)", "TRIM AOA & FLAPPING SYNERGY", "KST DS113MG (2.8 kg-cm) SERVO"],
        ["YAW CONTROL TRAVEL", "±20.0° (RUDDER)", "DIRECTIONAL TURNING TRIM", "KST DS113MG (2.8 kg-cm) SERVO"]
    ]

    tx_curr = tbl_x
    row_h = 3.6
    for c_idx, h_text in enumerate(headers_t):
        ax.add_patch(patches.Rectangle((tx_curr, tbl_y - row_h), col_wt[c_idx], row_h, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_THIN, linewidth=0.5))
        ax.text(tx_curr + col_wt[c_idx]/2, tbl_y - row_h/2, h_text, fontsize=5.0, fontweight='bold', ha='center', va='center')
        tx_curr += col_wt[c_idx]

    for r_idx, r_data in enumerate(tail_specs):
        ry_pos = tbl_y - (r_idx + 2) * row_h
        tx_curr = tbl_x
        bg_col = '#F8FAFC' if r_idx % 2 == 0 else '#FFFFFF'
        for c_idx, val in enumerate(r_data):
            ax.add_patch(patches.Rectangle((tx_curr, ry_pos), col_wt[c_idx], row_h, facecolor=bg_col, edgecolor=du.COLOR_LINE_THIN, linewidth=0.4))
            ax.text(tx_curr + col_wt[c_idx]/2, ry_pos + row_h/2, val, fontsize=4.8, ha='center', va='center')
            tx_curr += col_wt[c_idx]

    # Notes Block
    notes = [
        "TAIL QUILLS FABRICATED FROM PULTRUDED SOLID CARBON FIBER (Ø1.5 mm TAPERING TO Ø0.8 mm).",
        "UNIVERSAL 2-DoF GIMBAL MACHINED FROM 7075-T6 BILLET ALUMINUM WITH HARD ANODIZE.",
        "DUAL PUSHRODS ROUTED INTERNALLY THROUGH TAIL BOOM USING LOW-FRICTION PTFE GUIDES.",
        "FAIL-SAFE MECHANICAL LIMITERS PREVENT SERVO OVER-TRAVEL BEYOND ±28° IN PITCH AND YAW.",
        "TAIL CAN DE-CAMBER AND TWIST PASSIVELY UNDER DYNAMIC FLAPPING VORTEX WAKE."
    ]
    du.draw_notes_block(ax, x0 + 165.0, y0 + 65.0, notes, title="EMPENNAGE FABRICATION NOTES:")

    out_path = os.path.join(OUTPUT_DIR, "Tail_Dimensions.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated: {out_path}")


# -------------------------------------------------------------------------
# DRAWING 9: EXPLODED ASSEMBLY & BILL OF MATERIALS (DWG-EO-2026-009)
# -------------------------------------------------------------------------
def generate_exploded_assembly():
    fig, ax = du.create_cad_figure(figsize=(17, 11), dpi=300)
    x0, y0, w, h = du.draw_sheet_border(ax)
    du.draw_title_block(ax, x0, y0, w, h,
                        title="EXPLODED MECHANICAL ASSEMBLY & BILL OF MATERIALS",
                        dwg_no="DWG-EO-2026-009",
                        scale="NTS (SCHEMATIC)", rev="A.1", sheet="9 OF 9")

    # Layout:
    # Left & Center: 3D Isometric / Orthographic Exploded Assembly Diagram
    # Upper-Right: Complete Bill of Materials (BOM) Table
    # Bottom: Assembly Sequence & Fastener Schedule Notes

    # Isometric projection transformation helper:
    # 30-degree isometric projection:
    # iso_x = (x - y) * cos(30°)
    # iso_y = (x + y) * sin(30°) + z
    cos30 = math.cos(math.radians(30))
    sin30 = math.sin(math.radians(30))

    s_iso = 0.22
    iso_ox = x0 + 130.0
    iso_oy = y0 + 115.0

    def to_iso(x, y, z):
        ix = (x - y) * cos30 * s_iso
        iy = ((x + y) * sin30 + z) * s_iso
        return iso_ox + ix, iso_oy + iy

    # Exploded subassembly offsets:
    # 1. Main Fuselage Chassis: at center (0, 0, 0)
    # 2. Motor & Transmission: offset down/forward (X = -80, Y = 0, Z = -180)
    # 3. Flapping Kinematic Mechanism: offset forward (X = -120, Y = 0, Z = -50)
    # 4. Hinge Brackets & Ti Pins: offset outward (Y = ±140)
    # 5. Starboard Wing Assembly: offset outward right (Y = +350, Z = +80)
    # 6. Port Wing Assembly: offset outward left (Y = -350, Z = +80)
    # 7. Tail Boom & Gimbal: offset aft (X = +250, Z = -50)
    # 8. Tail Fan Empennage: offset aft further (X = +450, Z = -30)
    # 9. 4S Flight Battery Pack: offset straight down (Z = -250)
    # 10. Avionics & FC Tray: offset upward (Z = +180)
    # 11. Upper Torso Hatch & Cowl: offset upward high (Z = +320)
    # 12. Ventral Carbon Belly Skid: offset downward low (Z = -320)

    # Exploded assembly guide / centerline trajectories (dashed red/blue lines)
    def draw_iso_traj(p1, p2, col='#94A3B8'):
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=col, linewidth=0.8, linestyle='-.')

    # Draw Subassembly 1: Main Fuselage Chassis (Item 1)
    c_p1 = to_iso(-10, -30, -30)
    c_p2 = to_iso(320, -30, -30)
    c_p3 = to_iso(320, 30, -30)
    c_p4 = to_iso(-10, 30, -30)
    c_box_base = [c_p1, c_p2, c_p3, c_p4]
    ax.add_patch(patches.Polygon(c_box_base, closed=True, facecolor='#CBD5E1', edgecolor='#1E293B', linewidth=1.2))
    # Vertical side plates
    ax.plot([c_p1[0], to_iso(-10, -30, 30)[0]], [c_p1[1], to_iso(-10, -30, 30)[1]], color='#1E293B', linewidth=1.2)
    ax.plot([c_p2[0], to_iso(320, -30, 20)[0]], [c_p2[1], to_iso(320, -30, 20)[1]], color='#1E293B', linewidth=1.2)
    ax.plot([c_p3[0], to_iso(320, 30, 20)[0]], [c_p3[1], to_iso(320, 30, 20)[1]], color='#1E293B', linewidth=1.2)
    ax.plot([c_p4[0], to_iso(-10, 30, 30)[0]], [c_p4[1], to_iso(-10, 30, 30)[1]], color='#1E293B', linewidth=1.2)
    # Bulkheads
    for bx in [35, 55, 140]:
        ax.plot([to_iso(bx, -30, -25)[0], to_iso(bx, 30, -25)[0]], [to_iso(bx, -30, -25)[1], to_iso(bx, 30, -25)[1]], color='#0F172A', linewidth=1.0)

    # Draw Subassembly 2: Motor & Transmission (Item 2) - offset down/forward
    m_center = to_iso(-80, 0, -180)
    draw_iso_traj(to_iso(15, 0, -10), m_center)
    ax.add_patch(patches.Circle(m_center, 7.5, facecolor='#94A3B8', edgecolor='#0F172A', linewidth=1.2))
    ax.text(m_center[0], m_center[1] - 10, "MOTOR & GEARBOX (42:1)", fontsize=5, fontweight='bold', ha='center', va='top')

    # Draw Subassembly 3: Flapping Cranks & Pushrods (Item 3)
    k_center = to_iso(-120, 0, -50)
    draw_iso_traj(to_iso(45, 0, 0), k_center)
    ax.add_patch(patches.Circle(k_center, 6.0, facecolor='#FCA5A5', edgecolor='#DC2626', linewidth=1.2))
    ax.plot([k_center[0] - 8, k_center[0] + 8], [k_center[1], k_center[1]], color='#DC2626', linewidth=2.0)

    # Draw Subassembly 4: Flapping Hinge Brackets & Ti Pins (Item 4)
    h_stbd = to_iso(45, 120, 0)
    h_port = to_iso(45, -120, 0)
    draw_iso_traj(to_iso(45, 50, 0), h_stbd)
    draw_iso_traj(to_iso(45, -50, 0), h_port)
    for hp in [h_stbd, h_port]:
        ax.add_patch(patches.Rectangle((hp[0] - 4, hp[1] - 4), 8, 8, facecolor='#DC2626', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))

    # Draw Subassembly 5: Starboard Wing Assembly (Item 5) - offset right/up
    w_sb_root = to_iso(45, 320, 80)
    w_sb_tip = to_iso(100, 780, 110)
    draw_iso_traj(h_stbd, w_sb_root)
    # Wing outline
    ax.plot([w_sb_root[0], w_sb_tip[0]], [w_sb_root[1], w_sb_tip[1]], color='#0284C7', linewidth=2.4)
    # Ribs representation
    for rf in [0.0, 0.25, 0.5, 0.75, 1.0]:
        rx = w_sb_root[0] + (w_sb_tip[0] - w_sb_root[0]) * rf
        ry = w_sb_root[1] + (w_sb_tip[1] - w_sb_root[1]) * rf
        ax.plot([rx, rx + 14 * (1 - 0.4*rf)], [ry, ry - 22 * (1 - 0.4*rf)], color='#64748B', linewidth=1.0)

    # Draw Subassembly 6: Port Wing Assembly (Item 6) - offset left/up
    w_pt_root = to_iso(45, -320, 80)
    w_pt_tip = to_iso(100, -780, 110)
    draw_iso_traj(h_port, w_pt_root)
    ax.plot([w_pt_root[0], w_pt_tip[0]], [w_pt_root[1], w_pt_tip[1]], color='#0284C7', linewidth=2.4)
    for rf in [0.0, 0.25, 0.5, 0.75, 1.0]:
        rx = w_pt_root[0] + (w_pt_tip[0] - w_pt_root[0]) * rf
        ry = w_pt_root[1] + (w_pt_tip[1] - w_pt_root[1]) * rf
        ax.plot([rx, rx - 14 * (1 - 0.4*rf)], [ry, ry - 22 * (1 - 0.4*rf)], color='#64748B', linewidth=1.0)

    # Draw Subassembly 7: Tail Boom & Gimbal Joint (Item 7)
    tb_iso = to_iso(380, 0, -40)
    draw_iso_traj(to_iso(320, 0, 0), tb_iso)
    ax.add_patch(patches.Rectangle((tb_iso[0] - 12, tb_iso[1] - 4), 24, 8, facecolor='#94A3B8', edgecolor='#334155', linewidth=1.0))

    # Draw Subassembly 8: Tail Fan Empennage (Item 8)
    tf_iso = to_iso(560, 0, -20)
    draw_iso_traj(tb_iso, tf_iso)
    # Fan wedge
    tf_poly = [tf_iso, (tf_iso[0] + 35, tf_iso[1] - 25), (tf_iso[0] - 25, tf_iso[1] - 25)]
    ax.add_patch(patches.Polygon(tf_poly, closed=True, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.2))

    # Draw Subassembly 9: 4S Flight Battery Pack (Item 9) - offset down
    bat_iso = to_iso(60, 0, -260)
    draw_iso_traj(to_iso(60, 0, -45), bat_iso)
    ax.add_patch(patches.Rectangle((bat_iso[0] - 15, bat_iso[1] - 7), 30, 14, facecolor='#FEF08A', edgecolor='#D97706', linewidth=1.2))
    ax.text(bat_iso[0], bat_iso[1], "4S LiPo BATTERY", fontsize=4.8, fontweight='bold', color='#92400E', ha='center', va='center')

    # Draw Subassembly 10: Avionics & FC Tray (Item 10) - offset up
    av_iso = to_iso(140, 0, 180)
    draw_iso_traj(to_iso(140, 0, 30), av_iso)
    ax.add_patch(patches.Rectangle((av_iso[0] - 14, av_iso[1] - 6), 28, 12, facecolor='#BBF7D0', edgecolor='#15803D', linewidth=1.2))
    ax.text(av_iso[0], av_iso[1], "AUTOPILOT / FC", fontsize=4.8, fontweight='bold', color='#14532D', ha='center', va='center')

    # Draw Subassembly 11: Upper Torso Hatch & Head Cowl (Item 11) - offset high up
    cowl_iso = to_iso(60, 0, 310)
    draw_iso_traj(to_iso(60, 0, 45), cowl_iso)
    cowl_pts = [
        (cowl_iso[0] - 35, cowl_iso[1] + 10), (cowl_iso[0], cowl_iso[1] + 16),
        (cowl_iso[0] + 45, cowl_iso[1] + 6), (cowl_iso[0] + 35, cowl_iso[1] - 10),
        (cowl_iso[0] - 25, cowl_iso[1] - 6)
    ]
    ax.add_patch(patches.Polygon(cowl_pts, closed=True, facecolor='#F8FAFC', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.4))
    ax.text(cowl_iso[0], cowl_iso[1], "UPPER DORSAL COWL", fontsize=4.8, fontweight='bold', ha='center', va='center')

    # Draw Subassembly 12: Ventral Carbon Belly Skid (Item 12) - offset low down
    skid_iso = to_iso(80, 0, -320)
    draw_iso_traj(to_iso(80, 0, -65), skid_iso)
    ax.plot([skid_iso[0] - 30, skid_iso[0] + 35], [skid_iso[1] + 5, skid_iso[1] - 5], color='#0F172A', linewidth=2.5)
    ax.text(skid_iso[0], skid_iso[1] - 6, "VENTRAL CARBON SKID", fontsize=4.8, fontweight='bold', ha='center', va='top')

    # Balloon Callouts (Items 1 through 12)
    du.draw_callout(ax, to_iso(140, 0, 0)[0], to_iso(140, 0, 0)[1], to_iso(140, 0, 0)[0] - 35, to_iso(140, 0, 0)[1] + 15, "MAIN CHASSIS", balloon=1)
    du.draw_callout(ax, m_center[0], m_center[1], m_center[0] - 30, m_center[1] + 10, "DRIVE MOTOR & GEARBOX", balloon=2)
    du.draw_callout(ax, k_center[0], k_center[1], k_center[0] - 25, k_center[1] - 15, "FLAPPING 4-BAR CRANK", balloon=3)
    du.draw_callout(ax, h_stbd[0], h_stbd[1], h_stbd[0] + 20, h_stbd[1] - 15, "WING HINGES & Ti PINS", balloon=4)
    du.draw_callout(ax, w_sb_root[0] + 25, w_sb_root[1], w_sb_root[0] + 45, w_sb_root[1] + 15, "STARBOARD WING ASSY", balloon=5)
    du.draw_callout(ax, w_pt_root[0] - 25, w_pt_root[1], w_pt_root[0] - 45, w_pt_root[1] + 15, "PORT WING ASSY", balloon=6)
    du.draw_callout(ax, tb_iso[0], tb_iso[1], tb_iso[0] + 25, tb_iso[1] - 15, "TAIL BOOM & GIMBAL", balloon=7)
    du.draw_callout(ax, tf_iso[0], tf_iso[1], tf_iso[0] + 25, tf_iso[1] + 15, "TAIL FAN EMPENNAGE", balloon=8)
    du.draw_callout(ax, bat_iso[0], bat_iso[1], bat_iso[0] + 25, bat_iso[1] - 15, "4S LiPo BATTERY PACK", balloon=9)
    du.draw_callout(ax, av_iso[0], av_iso[1], av_iso[0] + 25, av_iso[1] + 15, "AVIONICS & AUTOPILOT", balloon=10)
    du.draw_callout(ax, cowl_iso[0], cowl_iso[1], cowl_iso[0] - 25, cowl_iso[1] + 20, "DORSAL COWL & BEAK", balloon=11)
    du.draw_callout(ax, skid_iso[0], skid_iso[1], skid_iso[0] - 25, skid_iso[1] - 15, "VENTRAL BELLY SKID", balloon=12)

    # -------------------------------------------------------------------------
    # COMPLETE BILL OF MATERIALS (BOM) TABLE (UPPER RIGHT)
    # -------------------------------------------------------------------------
    bom_x = x0 + w - 175.0
    bom_y = y0 + h - 15.0
    ax.text(bom_x, bom_y + 3, "BILL OF MATERIALS (BOM) - MASTER ASSEMBLY SCHEDULE:", fontsize=6.0, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    headers_bom = ["ITEM", "PART DESCRIPTION", "QTY", "MATERIAL / SPECIFICATION", "DWG / PART NO."]
    col_wb = [10, 48, 10, 52, 45]
    bom_data = [
        ["1", "FUSELAGE CHASSIS FRAME", "1 SET", "2.0mm 3K CARBON PREPREG TWILL", "DWG-EO-2026-007"],
        ["2", "BRUSHLESS MOTOR & GEARBOX", "1 EA", "2836 850KV + 42:1 PLANETARY", "MTR-BL-2836-42"],
        ["3", "FLAPPING CRANK & LINKAGE", "2 SET", "7075-T6 CNC BILLET + M4 HEIM", "DWG-EO-2026-006"],
        ["4", "WING HINGE CLEVISES & PINS", "2 SET", "7075-T6 + Ø5mm Ti-6Al-4V PINS", "DWG-EO-2026-006"],
        ["5", "STARBOARD WING ASSEMBLY", "1 EA", "CARBON D-SPAR + ROHACELL RIBS", "DWG-EO-2026-004"],
        ["6", "PORT WING ASSEMBLY", "1 EA", "CARBON D-SPAR + ROHACELL RIBS", "DWG-EO-2026-004"],
        ["7", "TAIL BOOM & 2-DoF GIMBAL", "1 SET", "Ø22mm CARBON TUBE + 7075 U-JOINT", "DWG-EO-2026-008"],
        ["8", "TAIL FAN EMPENNAGE", "1 EA", "10 CARBON QUILLS + 40D NYLON", "DWG-EO-2026-008"],
        ["9", "FLIGHT BATTERY PACK", "1 EA", "4S 2200mAh 45C LiPo (310g)", "BAT-4S-2200-45C"],
        ["10", "AVIONICS & AUTOPILOT TRAY", "1 SET", "MATEK H743 + IMU + GPS + 40A ESC", "ELC-AV-H743-SYS"],
        ["11", "DORSAL FAIRING & HEAD COWL", "1 SET", "0.8mm VACUUM-BAG KEVLAR/EPOXY", "FUS-COWL-001"],
        ["12", "VENTRAL LANDING BELLY SKID", "1 EA", "1.5mm CARBON FIBER SPRING PLATE", "SKD-CRB-001"]
    ]

    tx_curr = bom_x
    row_h = 3.6
    for c_idx, h_text in enumerate(headers_bom):
        ax.add_patch(patches.Rectangle((tx_curr, bom_y - row_h), col_wb[c_idx], row_h, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_THIN, linewidth=0.5))
        ax.text(tx_curr + col_wb[c_idx]/2, bom_y - row_h/2, h_text, fontsize=4.8, fontweight='bold', ha='center', va='center')
        tx_curr += col_wb[c_idx]

    for r_idx, r_data in enumerate(bom_data):
        ry_pos = bom_y - (r_idx + 2) * row_h
        tx_curr = bom_x
        bg_col = '#F8FAFC' if r_idx % 2 == 0 else '#FFFFFF'
        for c_idx, val in enumerate(r_data):
            ax.add_patch(patches.Rectangle((tx_curr, ry_pos), col_wb[c_idx], row_h, facecolor=bg_col, edgecolor=du.COLOR_LINE_THIN, linewidth=0.4))
            ax.text(tx_curr + col_wb[c_idx]/2, ry_pos + row_h/2, val, fontsize=4.6, ha='center', va='center')
            tx_curr += col_wb[c_idx]

    # Notes Block (Lower Left)
    notes = [
        "ASSEMBLY SEQUENCE: 1 -> 2 -> 3 -> 4 -> 7 -> 9 -> 10 -> 8 -> 5 & 6 -> 11 & 12.",
        "ALL STRUCTURAL M3/M4 FASTENERS: GRADE 10.9 TORX WITH LOCTITE 243 THREADLOCKER.",
        "ALL PIVOT PINS LUBRICATED WITH KRYTOX GPL-205 FLUORINATED AEROSPACE GREASE.",
        "FINAL CG CHECK REQUIRED WITH BATTERY INSTALLED BEFORE FLIGHT QUALIFICATION.",
        "TOTAL FLYING ALL-UP WEIGHT (AUW) ESTIMATE: 1350 GRAMS."
    ]
    du.draw_notes_block(ax, x0 + 10.0, y0 + 65.0, notes, title="MECHANICAL ASSEMBLY & FASTENER NOTES:")

    out_path = os.path.join(OUTPUT_DIR, "Exploded_Assembly.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated: {out_path}")

if __name__ == '__main__':
    generate_body_dimensions()
    generate_tail_dimensions()
    generate_exploded_assembly()
