"""
Project Aquila: Eagle-Inspired Robotic Ornithopter
Technical Drawing Generator - Part 1: Overall Views (Top, Front, Side)
DWG-EO-2026-001, DWG-EO-2026-002, DWG-EO-2026-003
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
# DRAWING 1: OVERALL TOP VIEW (DWG-EO-2026-001)
# -------------------------------------------------------------------------
def generate_overall_top_view():
    fig, ax = du.create_cad_figure(figsize=(17, 11), dpi=300)
    x0, y0, w, h = du.draw_sheet_border(ax)
    du.draw_title_block(ax, x0, y0, w, h,
                        title="OVERALL TOP VIEW - GENERAL ARRANGEMENT",
                        dwg_no="DWG-EO-2026-001",
                        scale="1:5", rev="A.1", sheet="1 OF 9")

    # Drawing area in drafting sheet coordinates
    # We map aircraft coordinates (Y: lateral [-750, 750], X: longitudinal [-200, 700])
    # to canvas coordinates (cx, cy).
    # Center canvas at: cx0 = x0 + w/2 - 25 = 20 + 401.8/2 - 25 ≈ 195 mm
    # cy0 = y0 + h/2 + 10 ≈ 10 + 259.4/2 + 10 ≈ 150 mm
    # Scale: 1 mm aircraft = 0.21 mm canvas (Scale ~ 1:4.76, nominal 1:5)
    s = 0.205
    cx0 = x0 + (w - 155) / 2 + 15   # 20 + 246/2 + 15 = 158
    cy0 = y0 + h / 2 + 18           # 10 + 130 + 18 = 158

    def to_canvas(x_ac, y_ac):
        # In Top View: X positive is aft (downwards on sheet), Y positive is starboard (rightwards on sheet)
        # So canvas_x = cx0 + y_ac * s
        # canvas_y = cy0 - (x_ac - 150) * s
        return cx0 + y_ac * s, cy0 - (x_ac - 150) * s

    # 1. Centerline & Grid
    cl_x1, cl_y1 = to_canvas(-240, 0)
    cl_x2, cl_y2 = to_canvas(740, 0)
    ax.plot([cl_x1, cl_x2], [cl_y1, cl_y2], color=du.COLOR_CENTER, linewidth=0.8, linestyle='-.')
    ax.text(cl_x2, cl_y2 - 3, "CL FUSELAGE", fontsize=6, fontweight='bold', color=du.COLOR_CENTER, ha='center', va='top')

    # Datum Origin (0,0) at Root Leading Edge & Centerline
    d0_x, d0_y = to_canvas(0, 0)
    ax.plot([d0_x - 12, d0_x + 12], [d0_y, d0_y], color=du.COLOR_DATUM, linewidth=0.6, linestyle=':')
    ax.text(d0_x - 15, d0_y, "RLE DATUM (0,0,0)", fontsize=5.5, fontweight='bold', color=du.COLOR_DATUM, ha='right', va='center')

    # 2. Draw Fuselage Planform Outline
    # Stations: Beak (-200, 0), Head-Neck (-80, ±35), Neck-Torso (0, ±38), Max Torso (80, ±60),
    # Torso-Hinge (45, ±50), Mid-Torso (160, ±58), Torso-Boom (320, ±32), Boom-Tail (500, ±20)
    fus_pts_starboard = [
        (-200, 0), (-180, 8), (-150, 22), (-120, 32), (-80, 35), (-40, 36),
        (0, 38), (45, 50), (80, 60), (120, 60), (180, 56), (240, 48), (300, 38),
        (320, 32), (380, 26), (440, 22), (500, 20)
    ]
    fus_canvas_sb = [to_canvas(x, y) for x, y in fus_pts_starboard]
    fus_canvas_port = [to_canvas(x, -y) for x, y in reversed(fus_pts_starboard)]
    fus_polygon = fus_canvas_sb + fus_canvas_port
    fus_poly_patch = patches.Polygon(fus_polygon, closed=True, facecolor='#F1F5F9', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.5)
    ax.add_patch(fus_poly_patch)

    # Internal bulkheads / components in fuselage (dashed)
    for bx, bw, label in [(-10, 40, "FIREWALL"), (35, 48, "GEARBOX FWD"), (55, 48, "HINGE BULKHEAD"), (140, 52, "AVIONICS BAY"), (320, 30, "BOOM JOINT")]:
        p1 = to_canvas(bx, -bw)
        p2 = to_canvas(bx, bw)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=du.COLOR_HIDDEN, linewidth=0.8, linestyle='--')

    # 3. Draw Tail Planform (500 to 700 mm, width 80 to 280 mm)
    tail_pts_sb = [
        (500, 20), (500, 40), (560, 75), (630, 115), (680, 138), (700, 140),
        (700, 120), (695, 90), (690, 50), (688, 0)
    ]
    tail_canvas_sb = [to_canvas(x, y) for x, y in tail_pts_sb]
    tail_canvas_port = [to_canvas(x, -y) for x, y in reversed(tail_pts_sb)]
    tail_poly = tail_canvas_sb + tail_canvas_port
    tail_patch = patches.Polygon(tail_poly, closed=True, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.4)
    ax.add_patch(tail_patch)

    # Tail feather battens (10 radiating quills)
    for t_ang in np.linspace(-0.25, 0.25, 10):
        t_root = to_canvas(505, 0)
        t_tip_y = 135 * math.sin(t_ang * 4.2)
        t_tip_x = 500 + 195 * math.cos(t_ang * 1.5)
        t_tip = to_canvas(t_tip_x, t_tip_y)
        ax.plot([t_root[0], t_tip[0]], [t_root[1], t_tip[1]], color='#475569', linewidth=0.8)

    # 4. Draw Moving Wings (Port & Starboard)
    for side in [1, -1]: # 1 = Starboard, -1 = Port
        # Wing Planform:
        # Root LE: (0, 50*side), Tip LE: (55, 750*side)
        # Tip TE: (215, 750*side), Root TE: (300, 50*side)
        # 4 Emarginated Slotted Primary Feathers at wingtip (P10, P9, P8, P7)
        w_root_le = to_canvas(0, 50 * side)
        w_tip_le = to_canvas(55, 750 * side)
        w_p10 = to_canvas(35, 785 * side)
        w_p9 = to_canvas(75, 795 * side)
        w_p8 = to_canvas(125, 790 * side)
        w_p7 = to_canvas(175, 775 * side)
        w_tip_te = to_canvas(215, 750 * side)
        w_root_te = to_canvas(300, 50 * side)

        wing_poly = [w_root_le, w_tip_le, w_p10, w_p9, w_p8, w_p7, w_tip_te, w_root_te]
        wing_patch = patches.Polygon(wing_poly, closed=True, facecolor='#F8FAFC', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.5)
        ax.add_patch(wing_patch)

        # Primary Leading Edge D-Spar (OD 10mm carbon tube)
        spar_r_le = to_canvas(16, 50 * side)
        spar_t_le = to_canvas(68, 745 * side)
        ax.plot([spar_r_le[0], spar_t_le[0]], [spar_r_le[1], spar_t_le[1]], color='#0284C7', linewidth=2.0)

        # Secondary Diagonal Spar (OD 6mm tube from hinge to Rib 4)
        diag_r = to_canvas(45, 50 * side)
        diag_t = to_canvas(145, 470 * side)
        ax.plot([diag_r[0], diag_t[0]], [diag_r[1], diag_t[1]], color='#0284C7', linewidth=1.2, linestyle='-')

        # Ribs (Stations at y = 50, 190, 330, 470, 610, 750)
        rib_y_stations = [50, 190, 330, 470, 610, 750]
        for idx, ry in enumerate(rib_y_stations):
            span_frac = (ry - 50) / 700.0
            r_le_x = 0 + 55 * span_frac
            r_te_x = 300 - 85 * span_frac
            p_le = to_canvas(r_le_x, ry * side)
            p_te = to_canvas(r_te_x, ry * side)
            ax.plot([p_le[0], p_te[0]], [p_le[1], p_te[1]], color='#64748B', linewidth=1.0, linestyle='-')
            # Label Ribs on starboard side
            if side == 1 and idx in [0, 2, 3, 5]:
                ax.text(p_te[0], p_te[1] - 3.5, f"RIB {idx+1}", fontsize=5, color='#475569', ha='center', va='top')

        # Wing Root Flapping Hinge Clevis & Pin
        h_pt = to_canvas(45, 50 * side)
        ax.add_patch(patches.Circle(h_pt, 2.2, fill=True, facecolor='#DC2626', edgecolor=du.COLOR_LINE_HEAVY, linewidth=0.8))
        ax.plot([h_pt[0] - 3, h_pt[0] + 3], [h_pt[1], h_pt[1]], color=du.COLOR_LINE_HEAVY, linewidth=0.8)

    # 5. Mean Aerodynamic Chord (MAC = 240 mm at Y = ±364.5 mm)
    mac_le = to_canvas(24.7, 364.5)
    mac_te = to_canvas(264.7, 364.5)
    ax.plot([mac_le[0], mac_te[0]], [mac_le[1], mac_te[1]], color='#D97706', linewidth=1.4, linestyle='--')
    ax.text(mac_le[0] + 3, (mac_le[1] + mac_te[1]) / 2, "MAC = 240 mm\n(Y = 364.5)", fontsize=5.5,
            fontweight='bold', color='#B45309', va='center', ha='left')

    # 6. Center of Gravity (CG) Marker at X = 87 mm, Y = 0 mm
    cg_x, cg_y = to_canvas(87.0, 0.0)
    du.draw_cg_marker(ax, cg_x, cg_y, label="CG (X=87.0, Y=0.0)", size=3.5)

    # Aerodynamic Center (AC) Marker at X = 84.7 mm ≈ 85 mm
    ac_x, ac_y = to_canvas(84.7, 0.0)
    ax.add_patch(patches.Circle((ac_x, ac_y), 2.2, fill=False, edgecolor='#2563EB', linewidth=1.0, linestyle=':'))
    ax.text(ac_x - 4, ac_y + 4, "AC (X=84.7, 25% MAC)", fontsize=5.5, color='#2563EB', ha='right', va='bottom')

    # -------------------------------------------------------------------------
    # DIMENSION LINES (TOP VIEW)
    # -------------------------------------------------------------------------
    # A. Total Wingspan: 1500.0 mm (top horizontal dimension)
    pt_w_left = to_canvas(55, -750)
    pt_w_right = to_canvas(55, 750)
    dim_y_top = cy0 + 105.0
    du.draw_dim_h(ax, pt_w_left[0], pt_w_right[0], dim_y_top, "TOTAL WINGSPAN 1500.0 mm",
                  ext_y1=pt_w_left[1], ext_y2=pt_w_right[1], text_offset=2.5, fontsize=7.5)

    # Sub-span dimensions: Port 700 mm, Fuselage 100 mm, Starboard 700 mm
    pt_h_left = to_canvas(45, -50)
    pt_h_right = to_canvas(45, 50)
    dim_y_sub = cy0 + 94.0
    du.draw_dim_h(ax, pt_w_left[0], pt_h_left[0], dim_y_sub, "700.0 (MOVING WING)",
                  ext_y1=dim_y_top - 2, ext_y2=pt_h_left[1], text_offset=2.2, fontsize=6.0)
    du.draw_dim_h(ax, pt_h_left[0], pt_h_right[0], dim_y_sub, "100.0",
                  ext_y1=pt_h_left[1], ext_y2=pt_h_right[1], text_offset=2.2, fontsize=6.0)
    du.draw_dim_h(ax, pt_h_right[0], pt_w_right[0], dim_y_sub, "700.0 (MOVING WING)",
                  ext_y1=pt_h_right[1], ext_y2=dim_y_top - 2, text_offset=2.2, fontsize=6.0)

    # B. Overall Length: 900.0 mm (rightmost vertical dimension)
    pt_nose = to_canvas(-200, 0)
    pt_tail = to_canvas(700, 0)
    dim_x_len = cx0 + 750 * s + 38.0
    du.draw_dim_v(ax, pt_tail[1], pt_nose[1], dim_x_len, "TOTAL BODY LENGTH 900.0 mm",
                  ext_x1=pt_nose[0], ext_x2=pt_tail[0], text_offset=3.0, fontsize=7.5)

    # Station Sub-Lengths: Head 120, Neck 80, Torso 320, Boom 180, Tail 200
    dim_x_sub = cx0 + 750 * s + 25.0
    pt_s_head = to_canvas(-80, 0)
    pt_s_neck = to_canvas(0, 0)
    pt_s_torso = to_canvas(320, 0)
    pt_s_boom = to_canvas(500, 0)

    du.draw_dim_v(ax, pt_s_head[1], pt_nose[1], dim_x_sub, "HEAD 120.0",
                  ext_x1=pt_nose[0], ext_x2=pt_s_head[0], text_offset=2.2, fontsize=5.5)
    du.draw_dim_v(ax, pt_s_neck[1], pt_s_head[1], dim_x_sub, "NECK 80.0",
                  ext_x1=pt_s_head[0], ext_x2=pt_s_neck[0], text_offset=2.2, fontsize=5.5)
    du.draw_dim_v(ax, pt_s_torso[1], pt_s_neck[1], dim_x_sub, "TORSO / FUSELAGE 320.0",
                  ext_x1=pt_s_neck[0], ext_x2=pt_s_torso[0], text_offset=2.2, fontsize=5.5)
    du.draw_dim_v(ax, pt_s_boom[1], pt_s_torso[1], dim_x_sub, "BOOM 180.0",
                  ext_x1=pt_s_torso[0], ext_x2=pt_s_boom[0], text_offset=2.2, fontsize=5.5)
    du.draw_dim_v(ax, pt_tail[1], pt_s_boom[1], dim_x_sub, "TAIL 200.0",
                  ext_x1=pt_s_boom[0], ext_x2=pt_tail[0], text_offset=2.2, fontsize=5.5)

    # C. Root Chord: 300.0 mm & Tip Chord: 160.0 mm
    pt_r_le = to_canvas(0, 50)
    pt_r_te = to_canvas(300, 50)
    dim_x_rchord = cx0 + 50 * s - 16.0
    du.draw_dim_v(ax, pt_r_te[1], pt_r_le[1], dim_x_rchord, "ROOT CHORD 300.0 mm",
                  ext_x1=pt_r_le[0], ext_x2=pt_r_te[0], text_offset=-2.5, fontsize=6.0)

    pt_t_le = to_canvas(55, 750)
    pt_t_te = to_canvas(215, 750)
    dim_x_tchord = cx0 + 750 * s + 10.0
    du.draw_dim_v(ax, pt_t_te[1], pt_t_le[1], dim_x_tchord, "TIP CHORD 160.0 mm",
                  ext_x1=pt_t_le[0], ext_x2=pt_t_te[0], text_offset=2.2, fontsize=6.0)

    # D. Wing Root Hinge Location: X = 45.0 mm aft of RLE
    pt_h_starboard = to_canvas(45, 50)
    dim_x_hinge = cx0 + 50 * s - 25.0
    du.draw_dim_v(ax, pt_h_starboard[1], pt_r_le[1], dim_x_hinge, "45.0 HINGE",
                  ext_x1=pt_r_le[0], ext_x2=pt_h_starboard[0], text_offset=-2.2, fontsize=5.5, color='#DC2626')

    # CG Location from RLE: 87.0 mm
    dim_x_cg = cx0 - 15.0
    du.draw_dim_v(ax, cg_y, pt_s_neck[1], dim_x_cg, "87.0 CG (30% MAC)",
                  ext_x1=pt_s_neck[0], ext_x2=cg_x, text_offset=-2.5, fontsize=5.5, color=du.COLOR_CG)

    # E. Tail Width: 280.0 mm
    pt_tl = to_canvas(700, -140)
    pt_tr = to_canvas(700, 140)
    dim_y_tail = pt_tail[1] - 12.0
    du.draw_dim_h(ax, pt_tl[0], pt_tr[0], dim_y_tail, "TAIL SPAN 280.0 mm (FANNED)",
                  ext_y1=pt_tl[1], ext_y2=pt_tr[1], text_offset=-2.5, fontsize=6.5)

    # F. Max Fuselage Width: 120.0 mm
    pt_f_max_l = to_canvas(90, -60)
    pt_f_max_r = to_canvas(90, 60)
    dim_y_fmax = to_canvas(90, 0)[1]
    du.draw_dim_h(ax, pt_f_max_l[0], pt_f_max_r[0], dim_y_fmax + 12.0, "MAX WIDTH 120.0",
                  ext_y1=pt_f_max_l[1], ext_y2=pt_f_max_r[1], text_offset=2.0, fontsize=5.5)

    # Callouts
    du.draw_callout(ax, pt_h_right[0], pt_h_right[1], pt_h_right[0] + 25, pt_h_right[1] + 15,
                    "WING ROOT FLAPPING HINGE\nX = +45.0, Y = +50.0, Z = 0.0\nØ5mm Ti PIVOT PIN", balloon=1)
    du.draw_callout(ax, spar_r_le[0] + 15, spar_r_le[1] + 3, spar_r_le[0] + 40, spar_r_le[1] + 35,
                    "PRIMARY LEADING EDGE SPAR\nØ10mm OD x 1.0mm 3K CARBON TUBE", balloon=2)
    du.draw_callout(ax, to_canvas(100, 780)[0], to_canvas(100, 780)[1], to_canvas(100, 780)[0] + 15, to_canvas(100, 780)[1] + 20,
                    "SLOTTED BIOMIMETIC TIPS\n4 EMARGINATED PRIMARY FEATHERS", balloon=3)

    # Notes Block
    notes = [
        "ALL DIMENSIONS IN MILLIMETERS [mm] UNLESS NOTED.",
        "TOTAL WING AREA: 0.360 m² (360,000 mm²). TAIL AREA: 0.072 m² (72,000 mm²).",
        "REFERENCE DATUM (0,0,0) LOCATED AT WING ROOT LEADING EDGE ON CENTERLINE.",
        "CENTER OF MASS (CG): X = +87.0 mm AFT OF RLE, Y = 0.0 mm, Z = +11.5 mm BELOW HINGE.",
        "WING INCIDENCE ANGLE: +2.5° AT ROOT. PASSIVE AEROELASTIC TWIST: -8.0° AT TIP.",
        "GENERAL TOLERANCE: ISO 2768-m (LINEAR ±0.5 mm, ANGULAR ±0.5°)."
    ]
    du.draw_notes_block(ax, x0 + 10, y0 + 65, notes, title="GENERAL ARRANGEMENT TOP VIEW NOTES:")

    out_path = os.path.join(OUTPUT_DIR, "Overall_Top_View.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated: {out_path}")


# -------------------------------------------------------------------------
# DRAWING 2: OVERALL FRONT VIEW (DWG-EO-2026-002)
# -------------------------------------------------------------------------
def generate_overall_front_view():
    fig, ax = du.create_cad_figure(figsize=(17, 11), dpi=300)
    x0, y0, w, h = du.draw_sheet_border(ax)
    du.draw_title_block(ax, x0, y0, w, h,
                        title="OVERALL FRONT VIEW & FLAPPING ENVELOPE",
                        dwg_no="DWG-EO-2026-002",
                        scale="1:5", rev="A.1", sheet="2 OF 9")

    # Front View Mapping:
    # Lateral Y: [-750, 750] mm -> horizontal canvas
    # Vertical Z: [-450, +300] mm (flapping envelope) -> vertical canvas
    s = 0.205
    cx0 = x0 + (w - 155) / 2 + 15
    cy0 = y0 + h / 2 - 5

    def to_canvas(y_ac, z_ac):
        # z_ac: positive down in aircraft coordinates, but let's treat Z up as positive elevation for drafting clarity
        # canvas_x = cx0 + y_ac * s
        # canvas_y = cy0 + z_ac * s  (z_ac > 0 is up, z_ac < 0 is down)
        return cx0 + y_ac * s, cy0 + z_ac * s

    # 1. Hinge Reference Plane (Z = 0) & Fuselage Centerline (Y = 0)
    hl_left = to_canvas(-800, 0)
    hl_right = to_canvas(800, 0)
    ax.plot([hl_left[0], hl_right[0]], [hl_left[1], hl_right[1]], color=du.COLOR_DATUM, linewidth=0.7, linestyle=':')
    ax.text(hl_left[0] - 3, hl_left[1], "WING HINGE PLANE (Z = 0.0)", fontsize=5.5, fontweight='bold', color=du.COLOR_DATUM, ha='right', va='center')

    cl_bot = to_canvas(0, -180)
    cl_top = to_canvas(0, 430)
    ax.plot([cl_bot[0], cl_top[0]], [cl_bot[1], cl_top[1]], color=du.COLOR_CENTER, linewidth=0.8, linestyle='-.')
    ax.text(cl_top[0], cl_top[1] + 3, "CL", fontsize=6.5, fontweight='bold', color=du.COLOR_CENTER, ha='center', va='bottom')

    # 2. Fuselage Front Cross-Section Profile
    # Head & Chest profile: Max width 120 mm (±60), Height 110 mm (Upper +45, Lower -65)
    fus_front_pts = [
        (0, 45), (25, 42), (48, 25), (50, 0), (60, -20), (55, -45), (35, -60), (0, -65),
        (-35, -60), (-55, -45), (-60, -20), (-50, 0), (-48, 25), (-25, 42)
    ]
    fus_poly = [to_canvas(y, z) for y, z in fus_front_pts]
    ax.add_patch(patches.Polygon(fus_poly, closed=True, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.5))

    # Eagle Head Feature (Hooked beak & eye ridges)
    beak_pts = [(0, 18), (10, 8), (6, -12), (0, -22), (-6, -12), (-10, 8)]
    beak_poly = [to_canvas(y, z) for y, z in beak_pts]
    ax.add_patch(patches.Polygon(beak_poly, closed=True, facecolor='#FCD34D', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))
    # Eyes
    ax.add_patch(patches.Circle(to_canvas(18, 22), 2.5, facecolor='#FEF08A', edgecolor='#000', linewidth=0.8))
    ax.add_patch(patches.Circle(to_canvas(18, 22), 1.2, facecolor='#000'))
    ax.add_patch(patches.Circle(to_canvas(-18, 22), 2.5, facecolor='#FEF08A', edgecolor='#000', linewidth=0.8))
    ax.add_patch(patches.Circle(to_canvas(-18, 22), 1.2, facecolor='#000'))

    # Wing Hinge Clevis brackets at Y = ±50 mm, Z = 0 mm
    h_port = to_canvas(-50, 0)
    h_stbd = to_canvas(50, 0)
    for hp in [h_port, h_stbd]:
        ax.add_patch(patches.Rectangle((hp[0] - 2.5, hp[1] - 3.5), 5.0, 7.0, facecolor='#DC2626', edgecolor=du.COLOR_LINE_HEAVY, linewidth=0.8))
        ax.add_patch(patches.Circle(hp, 1.5, facecolor='#FFF', edgecolor=du.COLOR_LINE_HEAVY, linewidth=0.6))

    # 3. Wings in 3 Configurations:
    # A. Neutral Glide Dihedral (+3.5 deg)
    # B. Max Upstroke (+35.0 deg)
    # C. Max Downstroke (-20.0 deg)
    wing_len = 700.0

    configs = [
        # (angle_deg, style, color, lw, label)
        (3.5, '-', du.COLOR_LINE_HEAVY, 1.6, "NEUTRAL GLIDE DIHEDRAL (+3.5°)"),
        (35.0, '--', '#DC2626', 1.2, "MAX UPSTROKE (+35.0°)"),
        (-20.0, '-.', '#2563EB', 1.2, "MAX DOWNSTROKE (-20.0°)")
    ]

    for ang, style, col, lw, lbl in configs:
        rad = math.radians(ang)
        # Starboard Wing
        sw_root = to_canvas(50, 0)
        sw_tip = to_canvas(50 + wing_len * math.cos(rad), wing_len * math.sin(rad))
        ax.plot([sw_root[0], sw_tip[0]], [sw_root[1], sw_tip[1]], color=col, linewidth=lw, linestyle=style)
        # Port Wing
        pw_root = to_canvas(-50, 0)
        pw_tip = to_canvas(-50 - wing_len * math.cos(rad), wing_len * math.sin(rad))
        ax.plot([pw_root[0], pw_tip[0]], [pw_root[1], pw_tip[1]], color=col, linewidth=lw, linestyle=style)

        # Airfoil thickness representation along the spar
        if ang == 3.5:
            # Draw thickness envelope along neutral wing
            for frac in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
                sy = 50 + wing_len * frac * math.cos(rad)
                sz = wing_len * frac * math.sin(rad)
                thick = 19.5 * (1.0 - 0.467 * frac) # thickness from 19.5 to 10.4 mm
                p_up = to_canvas(sy, sz + thick * 0.65)
                p_dn = to_canvas(sy, sz - thick * 0.35)
                ax.plot([p_up[0], p_dn[0]], [p_up[1], p_dn[1]], color='#64748B', linewidth=1.0)
                # Port
                py = -50 - wing_len * frac * math.cos(rad)
                p_up_p = to_canvas(py, sz + thick * 0.65)
                p_dn_p = to_canvas(py, sz - thick * 0.35)
                ax.plot([p_up_p[0], p_dn_p[0]], [p_up_p[1], p_dn_p[1]], color='#64748B', linewidth=1.0)

    # Flapping Angular Stroke Arcs (at Starboard Wing)
    arc_r = 160.0 # mm from hinge
    # Upstroke arc: 0 to +35 deg
    arc_angles = np.linspace(-math.radians(20), math.radians(35), 40)
    arc_x = [to_canvas(50 + arc_r * math.cos(a), arc_r * math.sin(a))[0] for a in arc_angles]
    arc_y = [to_canvas(50 + arc_r * math.cos(a), arc_r * math.sin(a))[1] for a in arc_angles]
    ax.plot(arc_x, arc_y, color='#B45309', linewidth=1.0, linestyle=':')

    # Arc dimension labels
    tip_up = to_canvas(50 + wing_len * math.cos(math.radians(35)), wing_len * math.sin(math.radians(35)))
    tip_dn = to_canvas(50 + wing_len * math.cos(math.radians(-20)), wing_len * math.sin(math.radians(-20)))
    tip_nt = to_canvas(50 + wing_len * math.cos(math.radians(3.5)), wing_len * math.sin(math.radians(3.5)))

    ax.text(tip_up[0] + 5, tip_up[1], "+35.0° MAX UPSTROKE\n(Z = +401.5 mm)", fontsize=6, fontweight='bold', color='#DC2626', va='center')
    ax.text(tip_nt[0] + 5, tip_nt[1], "+3.5° GLIDE DIHEDRAL\n(NOMINAL CRUISING)", fontsize=6, fontweight='bold', color=du.COLOR_LINE_HEAVY, va='center')
    ax.text(tip_dn[0] + 5, tip_dn[1], "-20.0° MAX DOWNSTROKE\n(Z = -239.4 mm)", fontsize=6, fontweight='bold', color='#2563EB', va='center')

    # Total Stroke Callout
    arc_mid = to_canvas(50 + (arc_r + 15) * math.cos(math.radians(7.5)), (arc_r + 15) * math.sin(math.radians(7.5)))
    ax.text(arc_mid[0] + 8, arc_mid[1], "TOTAL FLAPPING STROKE\nAMPLITUDE = 55.0°", fontsize=6.5,
            fontweight='bold', color='#B45309', bbox=dict(boxstyle='round,pad=0.2', fc='#FEF3C7', ec='#F59E0B'))

    # 4. Center of Mass Vertical Location (Z = -11.5 mm below hinge)
    cg_front = to_canvas(0, -11.5)
    du.draw_cg_marker(ax, cg_front[0], cg_front[1], label="CG (Z = -11.5 mm)", size=3.5)

    # -------------------------------------------------------------------------
    # DIMENSION LINES (FRONT VIEW)
    # -------------------------------------------------------------------------
    # A. Total Wingspan: 1500.0 mm
    pw_neutral_tip = to_canvas(-50 - wing_len * math.cos(math.radians(3.5)), wing_len * math.sin(math.radians(3.5)))
    sw_neutral_tip = to_canvas(50 + wing_len * math.cos(math.radians(3.5)), wing_len * math.sin(math.radians(3.5)))
    dim_y_span = cy0 - 75.0
    du.draw_dim_h(ax, pw_neutral_tip[0], sw_neutral_tip[0], dim_y_span, "TOTAL WINGSPAN 1500.0 mm (NEUTRAL GLIDE)",
                  ext_y1=pw_neutral_tip[1], ext_y2=sw_neutral_tip[1], text_offset=-2.5, fontsize=7.5)

    # B. Moving Wing Length: 700.0 mm (Port & Starboard)
    dim_y_subwing = dim_y_span + 10.0
    du.draw_dim_h(ax, pw_neutral_tip[0], h_port[0], dim_y_subwing, "700.0 MOVING WING",
                  ext_y1=pw_neutral_tip[1], ext_y2=h_port[1], text_offset=-2.2, fontsize=6.0)
    du.draw_dim_h(ax, h_port[0], h_stbd[0], dim_y_subwing, "100.0",
                  ext_y1=h_port[1], ext_y2=h_stbd[1], text_offset=-2.2, fontsize=6.0)
    du.draw_dim_h(ax, h_stbd[0], sw_neutral_tip[0], dim_y_subwing, "700.0 MOVING WING",
                  ext_y1=h_stbd[1], ext_y2=sw_neutral_tip[1], text_offset=-2.2, fontsize=6.0)

    # C. Body Max Width: 120.0 mm
    b_max_l = to_canvas(-60, -20)
    b_max_r = to_canvas(60, -20)
    dim_y_bwidth = cy0 - 55.0
    du.draw_dim_h(ax, b_max_l[0], b_max_r[0], dim_y_bwidth, "MAX BODY WIDTH 120.0 mm",
                  ext_y1=b_max_l[1], ext_y2=b_max_r[1], text_offset=-2.2, fontsize=6.0)

    # D. Body Total Height: 110.0 mm
    b_top = to_canvas(0, 45)
    b_bot = to_canvas(0, -65)
    dim_x_bheight = cx0 - 85.0
    du.draw_dim_v(ax, b_bot[1], b_top[1], dim_x_bheight, "TOTAL BODY HEIGHT 110.0 mm",
                  ext_x1=b_bot[0], ext_x2=b_top[0], text_offset=-2.5, fontsize=6.5)

    # Height sub-dimensions: +45 upper, -65 lower
    dim_x_subh = cx0 - 72.0
    h_plane = to_canvas(0, 0)
    du.draw_dim_v(ax, h_plane[1], b_top[1], dim_x_subh, "45.0 DORSAL",
                  ext_x1=b_top[0], ext_x2=h_plane[0], text_offset=-2.0, fontsize=5.5)
    du.draw_dim_v(ax, b_bot[1], h_plane[1], dim_x_subh, "65.0 VENTRAL",
                  ext_x1=h_plane[0], ext_x2=b_bot[0], text_offset=-2.0, fontsize=5.5)

    # CG Vertical Distance: 11.5 mm
    dim_x_cg_v = cx0 + 20.0
    du.draw_dim_v(ax, cg_front[1], h_plane[1], dim_x_cg_v, "11.5 CG",
                  ext_x1=cg_front[0], ext_x2=h_plane[0], text_offset=2.0, fontsize=5.5, color=du.COLOR_CG)

    # Callouts
    du.draw_callout(ax, h_stbd[0], h_stbd[1], h_stbd[0] + 35, h_stbd[1] + 25,
                    "DUAL CLEVIS FLAPPING HINGE\n7075-T6 CNC BILLET BRACKET\nIGUS PEEK BUSHINGS", balloon=1)
    du.draw_callout(ax, cg_front[0], cg_front[1], cg_front[0] - 40, cg_front[1] - 30,
                    "PENDULUM STABILITY CG\n11.5 mm BELOW HINGE AXIS\nPROVIDES POSITIVE SPIRAL STABILITY", balloon=2)

    # Notes Block
    notes = [
        "WING FLAPPING KINEMATICS: SYMMETRIC 4-BAR CRANK-ROCKER MECHANISM.",
        "STROKE FREQUENCY: NOMINAL 3.0 Hz (VARIABLE 2.2 - 3.8 Hz VIA ESC PWM).",
        "UPSTROKE LIMIT: +35.0° (TIP ELEVATION +401.5 mm ABOVE HINGE PLANE).",
        "DOWNSTROKE LIMIT: -20.0° (TIP DEPRESSION -239.4 mm BELOW HINGE PLANE).",
        "NEUTRAL GLIDE DIHEDRAL: +3.5° UPWARD GULL ANGLE FOR LATERAL STABILITY.",
        "CG LOCATED AT Z = +11.5 mm BELOW WING HINGE CENTERLINE."
    ]
    du.draw_notes_block(ax, x0 + 10, y0 + 65, notes, title="OVERALL FRONT VIEW & KINEMATIC NOTES:")

    out_path = os.path.join(OUTPUT_DIR, "Overall_Front_View.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated: {out_path}")


# -------------------------------------------------------------------------
# DRAWING 3: OVERALL SIDE VIEW (DWG-EO-2026-003)
# -------------------------------------------------------------------------
def generate_overall_side_view():
    fig, ax = du.create_cad_figure(figsize=(17, 11), dpi=300)
    x0, y0, w, h = du.draw_sheet_border(ax)
    du.draw_title_block(ax, x0, y0, w, h,
                        title="OVERALL SIDE VIEW & INTERNAL PACKAGING",
                        dwg_no="DWG-EO-2026-003",
                        scale="1:5", rev="A.1", sheet="3 OF 9")

    # Side View Mapping:
    # Longitudinal X: [-200, 700] mm -> horizontal canvas (X=0 at RLE)
    # Vertical Z: [-65, 45] mm -> vertical canvas (Z=0 at Hinge)
    s = 0.28
    cx0 = x0 + 80.0
    cy0 = y0 + h / 2 + 10.0

    def to_canvas(x_ac, z_ac):
        # canvas_x = cx0 + (x_ac - 0) * s
        # canvas_y = cy0 + z_ac * s
        return cx0 + x_ac * s, cy0 + z_ac * s

    # 1. Hinge Reference Plane (Z = 0) & RLE Datum (X = 0)
    hp_left = to_canvas(-220, 0)
    hp_right = to_canvas(720, 0)
    ax.plot([hp_left[0], hp_right[0]], [hp_left[1], hp_right[1]], color=du.COLOR_DATUM, linewidth=0.7, linestyle=':')
    ax.text(hp_left[0] - 2, hp_left[1], "HINGE PLANE (Z=0.0)", fontsize=5.5, fontweight='bold', color=du.COLOR_DATUM, ha='right', va='center')

    rle_bot = to_canvas(0, -75)
    rle_top = to_canvas(0, 60)
    ax.plot([rle_bot[0], rle_top[0]], [rle_bot[1], rle_top[1]], color=du.COLOR_DATUM, linewidth=0.7, linestyle=':')
    ax.text(rle_top[0], rle_top[1] + 2, "RLE (X=0.0)", fontsize=5.5, fontweight='bold', color=du.COLOR_DATUM, ha='center', va='bottom')

    # 2. Fuselage Silhouette Profile (Side Elevation)
    # Stations:
    # Beak (-200, -10), Head Top (-140, 25), Head/Neck (-80, 20),
    # Neck/Torso (0, 32), Mid Torso Dorsal (120, 45), Aft Torso (320, 18),
    # Boom (440, 10), Tail Hinge (500, 8), Tail Tip (700, 22),
    # Tail Bottom (680, 5), Boom Bot (500, -12), Boom Torso (320, -18),
    # Torso Ventral Max (100, -65), Neck Bot (-40, -42), Throat (-100, -32),
    # Beak Tip (-200, -10)
    fus_side_pts = [
        (-200, -10), (-180, 5), (-140, 26), (-100, 24), (-80, 22), (-40, 25),
        (0, 32), (60, 42), (120, 45), (200, 40), (280, 28), (320, 18),
        (380, 14), (440, 11), (500, 8), (700, 22), (695, 12), (500, -12),
        (440, -14), (380, -16), (320, -18), (240, -38), (160, -58), (100, -65),
        (40, -62), (0, -52), (-40, -42), (-80, -35), (-120, -28), (-160, -18), (-190, -14)
    ]
    fus_side_canvas = [to_canvas(x, z) for x, z in fus_side_pts]
    fus_side_patch = patches.Polygon(fus_side_canvas, closed=True, facecolor='#F8FAFC', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.6)
    ax.add_patch(fus_side_patch)

    # 3. Wing Root Chord Profile (at Y = 50 mm)
    # Root Chord = 300 mm, from X = 0 to X = 300 mm.
    # Angle of Incidence = +2.5° (nose up relative to Z=0 line)
    inc_rad = math.radians(2.5)
    r_chord = 300.0
    af_x = np.linspace(0, r_chord, 60)
    # Cambered thin airfoil upper and lower coordinates
    af_yu = [19.5 * 4 * (x/r_chord) * (1 - x/r_chord) + (x - 45) * math.sin(-inc_rad) for x in af_x]
    af_yl = [-5.0 * 4 * (x/r_chord) * (1 - x/r_chord) + (x - 45) * math.sin(-inc_rad) for x in af_x]

    af_pts = [to_canvas(x, yu) for x, yu in zip(af_x, af_yu)] + [to_canvas(x, yl) for x, yl in reversed(list(zip(af_x, af_yl)))]
    ax.add_patch(patches.Polygon(af_pts, closed=True, facecolor='#E0F2FE', edgecolor='#0284C7', linewidth=1.4))
    ax.text(to_canvas(150, 32)[0], to_canvas(150, 32)[1], "ROOT AIRFOIL CHORD = 300 mm (INCIDENCE +2.5°)",
            fontsize=5.5, fontweight='bold', color='#0369A1', ha='center', va='bottom')

    # Wing Hinge Axis at X = 45.0 mm, Z = 0.0 mm
    h_side = to_canvas(45.0, 0.0)
    ax.add_patch(patches.Circle(h_side, 2.5, facecolor='#DC2626', edgecolor=du.COLOR_LINE_HEAVY, linewidth=0.8))
    ax.plot([h_side[0] - 4, h_side[0] + 4], [h_side[1], h_side[1]], color=du.COLOR_LINE_HEAVY, linewidth=0.8)

    # 4. Internal Components Packaging (Cutaway Schematic)
    # A. Brushless Motor (X = -20 to +15 mm, Z = -15 to +10 mm)
    m_p1 = to_canvas(-20, -12)
    m_w = 35 * s
    m_h = 28 * s
    ax.add_patch(patches.Rectangle((m_p1[0], m_p1[1]), m_w, m_h, facecolor='#CBD5E1', edgecolor='#334155', linewidth=1.0))
    ax.text(m_p1[0] + m_w/2, m_p1[1] + m_h/2, "MOTOR\n2836", fontsize=5, fontweight='bold', ha='center', va='center')

    # B. Dual-Stage Planetary Gearbox (X = +15 to +45 mm, Z = -18 to +12 mm)
    gb_p1 = to_canvas(15, -15)
    gb_w = 30 * s
    gb_h = 30 * s
    ax.add_patch(patches.Rectangle((gb_p1[0], gb_p1[1]), gb_w, gb_h, facecolor='#94A3B8', edgecolor='#1E293B', linewidth=1.0))
    ax.text(gb_p1[0] + gb_w/2, gb_p1[1] + gb_h/2, "GEARBOX\n42:1", fontsize=5, fontweight='bold', ha='center', va='center')

    # C. 4-Bar Flapping Crank & Rocker (at X = 45 mm)
    crank_c = to_canvas(45, -10)
    ax.add_patch(patches.Circle(crank_c, 18 * s, fill=False, edgecolor='#B91C1C', linewidth=1.0, linestyle='--'))
    ax.plot([crank_c[0], h_side[0]], [crank_c[1] + 18 * s, h_side[1]], color='#B91C1C', linewidth=1.4)

    # D. 4S LiPo Battery (X = -60 to +25 mm, Z = -58 to -28 mm)
    bat_p1 = to_canvas(-60, -58)
    bat_w = 85 * s
    bat_h = 30 * s
    ax.add_patch(patches.Rectangle((bat_p1[0], bat_p1[1]), bat_w, bat_h, facecolor='#FDE68A', edgecolor='#D97706', linewidth=1.0))
    ax.text(bat_p1[0] + bat_w/2, bat_p1[1] + bat_h/2, "4S 2200mAh LiPo PACK (310g)\n[FORE/AFT CG ADJUST TRAY]", fontsize=4.8, fontweight='bold', color='#92400E', ha='center', va='center')

    # E. Avionics Flight Controller (X = 90 to 160 mm, Z = -5 to +18 mm)
    fc_p1 = to_canvas(90, -5)
    fc_w = 70 * s
    fc_h = 22 * s
    ax.add_patch(patches.Rectangle((fc_p1[0], fc_p1[1]), fc_w, fc_h, facecolor='#BBF7D0', edgecolor='#15803D', linewidth=1.0))
    ax.text(fc_p1[0] + fc_w/2, fc_p1[1] + fc_h/2, "AUTOPILOT / FC / IMU", fontsize=5, fontweight='bold', color='#14532D', ha='center', va='center')

    # F. Tail Actuation Servos (X = 420 to 470 mm, Z = -8 to +6 mm)
    srv_p1 = to_canvas(420, -8)
    srv_w = 45 * s
    srv_h = 16 * s
    ax.add_patch(patches.Rectangle((srv_p1[0], srv_p1[1]), srv_w, srv_h, facecolor='#DDD6FE', edgecolor='#6D28D9', linewidth=1.0))
    ax.text(srv_p1[0] + srv_w/2, srv_p1[1] + srv_h/2, "TAIL SERVOS\n(PITCH & YAW)", fontsize=4.8, fontweight='bold', color='#5B21B6', ha='center', va='center')

    # G. Tail 2-DoF Gimbal Mechanism (at X = 500 mm, Z = 8 mm)
    tg_c = to_canvas(500, 8)
    ax.add_patch(patches.Circle(tg_c, 2.5, facecolor='#7C3AED', edgecolor=du.COLOR_LINE_HEAVY, linewidth=0.8))
    # Tail Pitch Range Arc
    tp_up = to_canvas(700, 8 + 200 * math.sin(math.radians(25)))
    tp_dn = to_canvas(700, 8 - 200 * math.sin(math.radians(25)))
    ax.plot([tg_c[0], tp_up[0]], [tg_c[1], tp_up[1]], color='#6D28D9', linewidth=0.8, linestyle='--')
    ax.plot([tg_c[0], tp_dn[0]], [tg_c[1], tp_dn[1]], color='#6D28D9', linewidth=0.8, linestyle='--')
    ax.text(tp_up[0] + 3, tp_up[1], "+25° ELEVATOR PITCH UP", fontsize=5, color='#6D28D9', va='center')
    ax.text(tp_dn[0] + 3, tp_dn[1], "-25° ELEVATOR PITCH DOWN", fontsize=5, color='#6D28D9', va='center')

    # 5. Center of Mass (CG) at X = 87.0 mm, Z = -11.5 mm (below hinge)
    cg_side = to_canvas(87.0, -11.5)
    du.draw_cg_marker(ax, cg_side[0], cg_side[1], label="CG (X=87.0, Z=-11.5)", size=3.5)

    # -------------------------------------------------------------------------
    # DIMENSION LINES (SIDE VIEW)
    # -------------------------------------------------------------------------
    # A. Total Length: 900.0 mm (top horizontal dimension)
    p_nose = to_canvas(-200, 26)
    p_tail = to_canvas(700, 22)
    dim_y_tot_len = cy0 + 68.0
    du.draw_dim_h(ax, p_nose[0], p_tail[0], dim_y_tot_len, "TOTAL LENGTH 900.0 mm",
                  ext_y1=p_nose[1], ext_y2=p_tail[1], text_offset=2.5, fontsize=7.5)

    # Sub-Lengths: Head 120, Neck 80, Torso 320, Boom 180, Tail 200
    p_head = to_canvas(-80, 22)
    p_neck = to_canvas(0, 32)
    p_torso = to_canvas(320, 18)
    p_boom = to_canvas(500, 8)
    dim_y_sub_len = dim_y_tot_len - 10.0

    du.draw_dim_h(ax, p_nose[0], p_head[0], dim_y_sub_len, "120.0 HEAD",
                  ext_y1=p_nose[1], ext_y2=p_head[1], text_offset=2.0, fontsize=5.5)
    du.draw_dim_h(ax, p_head[0], p_neck[0], dim_y_sub_len, "80.0 NECK",
                  ext_y1=p_head[1], ext_y2=p_neck[1], text_offset=2.0, fontsize=5.5)
    du.draw_dim_h(ax, p_neck[0], p_torso[0], dim_y_sub_len, "320.0 TORSO",
                  ext_y1=p_neck[1], ext_y2=p_torso[1], text_offset=2.0, fontsize=5.5)
    du.draw_dim_h(ax, p_torso[0], p_boom[0], dim_y_sub_len, "180.0 BOOM",
                  ext_y1=p_torso[1], ext_y2=p_boom[1], text_offset=2.0, fontsize=5.5)
    du.draw_dim_h(ax, p_boom[0], p_tail[0], dim_y_sub_len, "200.0 TAIL",
                  ext_y1=p_boom[1], ext_y2=p_tail[1], text_offset=2.0, fontsize=5.5)

    # B. Body Height: 110.0 mm (leftmost vertical dimension)
    p_max_top = to_canvas(120, 45)
    p_max_bot = to_canvas(100, -65)
    dim_x_bheight = to_canvas(-200, 0)[0] - 22.0
    du.draw_dim_v(ax, p_max_bot[1], p_max_top[1], dim_x_bheight, "MAX BODY HEIGHT 110.0 mm",
                  ext_x1=p_max_bot[0], ext_x2=p_max_top[0], text_offset=-2.5, fontsize=6.5)

    # C. Hinge Location: X = 45.0 mm aft of RLE
    dim_y_h_loc = cy0 - 75.0
    du.draw_dim_h(ax, p_neck[0], h_side[0], dim_y_h_loc, "45.0 HINGE",
                  ext_y1=p_neck[1], ext_y2=h_side[1], text_offset=-2.2, fontsize=5.5, color='#DC2626')

    # D. CG Location: X = 87.0 mm aft of RLE
    du.draw_dim_h(ax, p_neck[0], cg_side[0], dim_y_h_loc - 10.0, "87.0 CG (30% MAC)",
                  ext_y1=p_neck[1], ext_y2=cg_side[1], text_offset=-2.2, fontsize=5.5, color=du.COLOR_CG)

    # E. CG Vertical Distance: 11.5 mm below hinge
    dim_x_cg_v = cg_side[0] + 18.0
    du.draw_dim_v(ax, cg_side[1], to_canvas(87.0, 0)[1], dim_x_cg_v, "11.5 mm",
                  ext_x1=cg_side[0], ext_x2=to_canvas(87.0, 0)[0], text_offset=2.0, fontsize=5.5, color=du.COLOR_CG)

    # Callouts
    du.draw_callout(ax, h_side[0], h_side[1], h_side[0] + 20, h_side[1] + 35,
                    "WING FLAPPING PIVOT AXIS\nX = +45.0 mm, Z = 0.0 mm\nØ5mm Ti-6Al-4V PIN", balloon=1)
    du.draw_callout(ax, tg_c[0], tg_c[1], tg_c[0] - 25, tg_c[1] + 35,
                    "2-DoF TAIL GIMBAL PIVOT\nPITCH ±25°, YAW ±20°\nFS +500 mm", balloon=2)

    # Notes Block
    notes = [
        "FUSELAGE PROFILE COMPLIES WITH TOTAL 900 mm STATION BREAKDOWN.",
        "BATTERY TRAY ALLOWS ±25 mm FORE/AFT SLIDING TO PRECISELY CALIBRATE CG.",
        "WING INCIDENCE SET AT +2.5° RELATIVE TO LONGITUDINAL FUSELAGE DATUM.",
        "STRUCTURAL BULKHEADS LOCATED AT STATIONS FS -10, +35, +55, +140, +320.",
        "SKIN FAIRING MATERIAL: 0.8 mm VACUUM-BAG KEVLAR/CARBON COMPOSITE."
    ]
    du.draw_notes_block(ax, x0 + 10, y0 + 65, notes, title="SIDE ELEVATION & INTERNAL PACKAGING NOTES:")

    out_path = os.path.join(OUTPUT_DIR, "Overall_Side_View.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated: {out_path}")

if __name__ == '__main__':
    generate_overall_top_view()
    generate_overall_front_view()
    generate_overall_side_view()
