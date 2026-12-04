"""
Project Aquila: Eagle-Inspired Robotic Ornithopter
Technical Drawing Generator - Part 2: Wing & Hinge Detailed Drawings
DWG-EO-2026-004, DWG-EO-2026-005, DWG-EO-2026-006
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
# DRAWING 4: WING DIMENSIONS & STRUCTURAL LAYOUT (DWG-EO-2026-004)
# -------------------------------------------------------------------------
def generate_wing_dimensions():
    fig, ax = du.create_cad_figure(figsize=(17, 11), dpi=300)
    x0, y0, w, h = du.draw_sheet_border(ax)
    du.draw_title_block(ax, x0, y0, w, h,
                        title="STARBOARD WING PLANFORM & STRUCTURAL LAYOUT",
                        dwg_no="DWG-EO-2026-004",
                        scale="1:3", rev="A.1", sheet="4 OF 9")

    # Starboard Wing Planform Coordinate Mapping:
    # Span Y: [0, 700] mm (outboard from hinge) -> horizontal canvas
    # Chord X: [0, 300] mm (chordwise, X=0 at RLE) -> vertical canvas (leading edge at top)
    s = 0.33  # Scale: 1 mm = 0.33 mm canvas
    cx0 = x0 + 35.0
    cy0 = y0 + h - 55.0

    def to_canvas(span_y, chord_x):
        # span_y: 0 to 700 mm -> horizontal (rightward)
        # chord_x: 0 to 300 mm -> vertical (downward from top LE)
        return cx0 + span_y * s, cy0 - chord_x * s

    # 1. Datum Lines
    # Root Leading Edge Datum (X=0) & Wing Root Hinge Line (Y=0)
    d_h_p1 = to_canvas(0, -20)
    d_h_p2 = to_canvas(0, 320)
    ax.plot([d_h_p1[0], d_h_p2[0]], [d_h_p1[1], d_h_p2[1]], color=du.COLOR_DATUM, linewidth=0.8, linestyle='-.')
    ax.text(d_h_p1[0], d_h_p1[1] + 2, "WING ROOT HINGE LINE (Y = 0.0)", fontsize=6, fontweight='bold', color=du.COLOR_DATUM, ha='center', va='bottom')

    # 2. Wing Perimeter Outline
    # Root LE: (0, 0), Tip LE: (700, 55)
    # Slotted Primary Feathers:
    # P10: (740, 35), P9: (760, 75), P8: (755, 125), P7: (735, 175)
    # Tip TE: (700, 215), Root TE: (0, 300)
    pts_wing = [
        (0, 0), (700, 55),
        (745, 35), (765, 75), (755, 125), (735, 175),
        (700, 215), (0, 300)
    ]
    canvas_wing = [to_canvas(y, x) for y, x in pts_wing]
    ax.add_patch(patches.Polygon(canvas_wing, closed=True, facecolor='#F8FAFC', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.6))

    # 3. Structural Spars
    # A. Primary Leading Edge D-Spar:
    # OD 10mm from Y=0 to Y=500, stepping down to OD 8mm from Y=500 to Y=700
    sp1_root = to_canvas(0, 16)
    sp1_mid = to_canvas(500, 44)
    sp1_tip = to_canvas(700, 68)
    ax.plot([sp1_root[0], sp1_mid[0]], [sp1_root[1], sp1_mid[1]], color='#0284C7', linewidth=2.8)
    ax.plot([sp1_mid[0], sp1_tip[0]], [sp1_mid[1], sp1_tip[1]], color='#0284C7', linewidth=2.2)

    # B. Secondary Diagonal Spar: OD 6mm carbon tube from (0, 45) to (420, 145)
    diag_p1 = to_canvas(0, 45)
    diag_p2 = to_canvas(420, 145)
    ax.plot([diag_p1[0], diag_p2[0]], [diag_p1[1], diag_p2[1]], color='#0284C7', linewidth=1.5, linestyle='-')

    # C. Flexible Trailing Edge Batten: OD 1.5mm rod
    te_pts = [to_canvas(y, 300 - (85 * y / 700)) for y in np.linspace(0, 700, 40)]
    te_x = [p[0] for p in te_pts]
    te_y = [p[1] for p in te_pts]
    ax.plot(te_x, te_y, color='#475569', linewidth=1.2)

    # 4. Internal Structural Ribs (6 Main Ribs)
    ribs_data = [
        # (idx, Y, Chord, LE_X, TE_X, thick, name)
        (1, 0.0, 300.0, 0.0, 300.0, 19.5, "RIB 1 (ROOT)"),
        (2, 140.0, 272.0, 11.0, 283.0, 17.7, "RIB 2"),
        (3, 280.0, 244.0, 22.0, 266.0, 15.9, "RIB 3"),
        (4, 420.0, 216.0, 33.0, 249.0, 14.0, "RIB 4 (TORSION JOINT)"),
        (5, 560.0, 188.0, 44.0, 232.0, 12.2, "RIB 5"),
        (6, 700.0, 160.0, 55.0, 215.0, 10.4, "RIB 6 (TIP)")
    ]

    for idx, ry, chord, lex, tex, thick, name in ribs_data:
        p_le = to_canvas(ry, lex)
        p_te = to_canvas(ry, tex)
        # Rib centerline
        ax.plot([p_le[0], p_te[0]], [p_le[1], p_te[1]], color='#1E293B', linewidth=1.2)
        # Spar hole markers
        sp_hole = to_canvas(ry, lex + 16.0)
        ax.add_patch(patches.Circle(sp_hole, 1.8, facecolor='#BAE6FD', edgecolor='#0284C7', linewidth=0.8))
        # Rib text callout
        ax.text(p_te[0], p_te[1] - 3.5, f"R{idx}\n(c={chord:.0f})", fontsize=5.5, fontweight='bold', color='#334155', ha='center', va='top')

    # Intermediate Battens (at Y = 70, 210, 350, 490, 630)
    for iby in [70, 210, 350, 490, 630]:
        span_f = iby / 700.0
        ible = 0 + 55 * span_f
        ibte = 300 - 85 * span_f
        p_ib_le = to_canvas(iby, ible + 25)
        p_ib_te = to_canvas(iby, ibte)
        ax.plot([p_ib_le[0], p_ib_te[0]], [p_ib_le[1], p_ib_te[1]], color='#94A3B8', linewidth=0.8, linestyle=':')

    # 5. Wing Root Flapping Hinge Clevis & Rocker Horn Detail
    h_pivot = to_canvas(0, 45)
    ax.add_patch(patches.Circle(h_pivot, 3.0, facecolor='#DC2626', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))
    # Rocker Horn Arm extending downward (inboard)
    horn_end = (h_pivot[0] - 12.0, h_pivot[1] - 10.0)
    ax.plot([h_pivot[0], horn_end[0]], [h_pivot[1], horn_end[1]], color='#DC2626', linewidth=2.0)
    ax.add_patch(patches.Circle(horn_end, 2.0, facecolor='#FFF', edgecolor='#DC2626', linewidth=1.0))
    ax.text(horn_end[0] - 2, horn_end[1], "FLAPPING HORN\n(L = 42.0 mm)", fontsize=5, fontweight='bold', color='#DC2626', ha='right', va='center')

    # 6. Mean Aerodynamic Chord (MAC = 240.0 mm at Y = 314.5 mm)
    mac_y = 314.5
    mac_lex = 55.0 * (mac_y / 700.0)
    mac_tex = mac_lex + 240.0
    p_mac_le = to_canvas(mac_y, mac_lex)
    p_mac_te = to_canvas(mac_y, mac_tex)
    ax.plot([p_mac_le[0], p_mac_te[0]], [p_mac_le[1], p_mac_te[1]], color='#D97706', linewidth=1.8, linestyle='--')
    ax.text(p_mac_le[0] + 3, (p_mac_le[1] + p_mac_te[1]) / 2,
            "MEAN AERODYNAMIC CHORD (MAC)\nCHORD = 240.0 mm\nSPAN STATION Y = 314.5 mm",
            fontsize=5.5, fontweight='bold', color='#B45309', va='center', ha='left',
            bbox=dict(boxstyle='square,pad=0.2', fc='#FEF3C7', ec='#F59E0B'))

    # -------------------------------------------------------------------------
    # DIMENSION LINES (WING PLANFORM)
    # -------------------------------------------------------------------------
    # A. Moving Span: 700.0 mm (top dimension)
    p_r_le = to_canvas(0, 0)
    p_t_le = to_canvas(700, 55)
    dim_y_span = cy0 + 18.0
    du.draw_dim_h(ax, p_r_le[0], to_canvas(700, 0)[0], dim_y_span, "INDIVIDUAL MOVING WING SPAN 700.0 mm",
                  ext_y1=p_r_le[1], ext_y2=p_t_le[1], text_offset=2.5, fontsize=7.5)

    # Rib Pitch Sub-Dimensions: 5 x 140.0 mm = 700.0 mm
    dim_y_ribs = dim_y_span - 8.0
    for i in range(5):
        y_a = i * 140.0
        y_b = (i + 1) * 140.0
        du.draw_dim_h(ax, to_canvas(y_a, 0)[0], to_canvas(y_b, 0)[0], dim_y_ribs, "140.0",
                      ext_y1=dim_y_span - 2, ext_y2=dim_y_span - 2, text_offset=2.0, fontsize=5.5)

    # B. Root Chord: 300.0 mm (left dimension)
    p_r_te = to_canvas(0, 300)
    dim_x_rchord = cx0 - 18.0
    du.draw_dim_v(ax, p_r_te[1], p_r_le[1], dim_x_rchord, "ROOT CHORD 300.0 mm",
                  ext_x1=p_r_le[0], ext_x2=p_r_te[0], text_offset=-2.5, fontsize=6.5)

    # Hinge Pivot Location: X = 45.0 mm from RLE
    dim_x_hloc = cx0 - 8.0
    du.draw_dim_v(ax, h_pivot[1], p_r_le[1], dim_x_hloc, "45.0",
                  ext_x1=p_r_le[0], ext_x2=h_pivot[0], text_offset=-2.0, fontsize=5.5, color='#DC2626')

    # C. Tip Chord: 160.0 mm (right dimension)
    p_t_te = to_canvas(700, 215)
    dim_x_tchord = to_canvas(700, 0)[0] + 18.0
    du.draw_dim_v(ax, p_t_te[1], p_t_le[1], dim_x_tchord, "TIP CHORD 160.0 mm",
                  ext_x1=p_t_le[0], ext_x2=p_t_te[0], text_offset=2.5, fontsize=6.5)

    # D. Leading Edge Sweep: 55.0 mm
    dim_x_sweep = to_canvas(700, 0)[0] + 8.0
    du.draw_dim_v(ax, p_t_le[1], p_r_le[1], dim_x_sweep, "55.0 LE SWEEP (4.5°)",
                  ext_x1=p_r_le[0], ext_x2=p_t_le[0], text_offset=2.0, fontsize=5.5)

    # Callouts
    du.draw_callout(ax, sp1_mid[0], sp1_mid[1], sp1_mid[0] + 25, sp1_mid[1] + 15,
                    "PRIMARY CARBON D-SPAR\nØ10mm OD x 1.0mm (Y=0 to 500)\nSTEPPED TO Ø8mm (Y=500 to 700)", balloon=1)
    du.draw_callout(ax, diag_p2[0] - 30, diag_p2[1], diag_p2[0] - 15, diag_p2[1] - 25,
                    "DIAGONAL BRACING SPAR\nØ6.0mm OD x 0.8mm CARBON TUBE\nTRANSFERS TORSION TO HINGE", balloon=2)
    du.draw_callout(ax, to_canvas(750, 100)[0], to_canvas(750, 100)[1], to_canvas(750, 100)[0] + 15, to_canvas(750, 100)[1] - 20,
                    "EMARGINATED PRIMARY FEATHERS\nP10, P9, P8, P7 SLOTTED TIPS\nINDUCED DRAG REDUCTION", balloon=3)

    # 7. Rib Station Engineering Table (Lower Left)
    tbl_x = x0 + 10.0
    tbl_y = y0 + 72.0
    ax.text(tbl_x, tbl_y + 4, "WING RIB STATIONS DIMENSIONAL SCHEDULE:", fontsize=6.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    headers = ["RIB ID", "SPAN Y [mm]", "CHORD [mm]", "LE X [mm]", "TE X [mm]", "THICKNESS [mm]", "SPAR BORE"]
    col_w = [14, 20, 20, 18, 18, 22, 22]
    table_rows = [
        ["RIB 1 (ROOT)", "0.0", "300.0", "0.0", "300.0", "19.5 (6.5%)", "Ø10.1 mm H8"],
        ["RIB 2", "140.0", "272.0", "11.0", "283.0", "17.7 (6.5%)", "Ø10.1 mm H8"],
        ["RIB 3", "280.0", "244.0", "22.0", "266.0", "15.9 (6.5%)", "Ø10.1 mm H8"],
        ["RIB 4 (JOINT)", "420.0", "216.0", "33.0", "249.0", "14.0 (6.5%)", "Ø10.1 + Ø6.1"],
        ["RIB 5", "560.0", "188.0", "44.0", "232.0", "12.2 (6.5%)", "Ø8.1 mm H8"],
        ["RIB 6 (TIP)", "700.0", "160.0", "55.0", "215.0", "10.4 (6.5%)", "Ø8.1 mm H8"]
    ]

    # Draw Table
    tx_curr = tbl_x
    row_h = 3.6
    # Headers
    for c_idx, h_text in enumerate(headers):
        ax.add_patch(patches.Rectangle((tx_curr, tbl_y - row_h), col_w[c_idx], row_h, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_THIN, linewidth=0.5))
        ax.text(tx_curr + col_w[c_idx]/2, tbl_y - row_h/2, h_text, fontsize=4.8, fontweight='bold', ha='center', va='center')
        tx_curr += col_w[c_idx]

    # Rows
    for r_idx, r_data in enumerate(table_rows):
        ry_pos = tbl_y - (r_idx + 2) * row_h
        tx_curr = tbl_x
        bg_col = '#F8FAFC' if r_idx % 2 == 0 else '#FFFFFF'
        for c_idx, val in enumerate(r_data):
            ax.add_patch(patches.Rectangle((tx_curr, ry_pos), col_w[c_idx], row_h, facecolor=bg_col, edgecolor=du.COLOR_LINE_THIN, linewidth=0.4))
            ax.text(tx_curr + col_w[c_idx]/2, ry_pos + row_h/2, val, fontsize=4.8, ha='center', va='center')
            tx_curr += col_w[c_idx]

    # Notes Block
    notes = [
        "WING MEMBRANE: 40D RIPSTOP NYLON / MYLAR FILM (48 g/m²) WITH SILICONE BONDING.",
        "PRIMARY LEADING EDGE SPAR: HIGH MODULUS 3K CARBON ROLL-WRAPPED TUBE.",
        "AEROELASTIC PASSIVE WASHOUT: -8.0° NOSE-DOWN TWIST AT RIB 6 DURING DOWNSTROKE.",
        "ALL RIBS CNC-ROUTED FROM 3.0 mm ROHACELL 51 IG FOAM WITH CARBON CAP STRIPS.",
        "TRAILING EDGE BATTEN ANCHORED VIA REINFORCED DACRON HEM SLEEVES."
    ]
    du.draw_notes_block(ax, x0 + 150.0, y0 + 65.0, notes, title="WING STRUCTURAL NOTES:")

    out_path = os.path.join(OUTPUT_DIR, "Wing_Dimensions.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated: {out_path}")


# -------------------------------------------------------------------------
# DRAWING 5: WING CROSS SECTION & AIRFOIL DETAIL (DWG-EO-2026-005)
# -------------------------------------------------------------------------
def generate_wing_cross_section():
    fig, ax = du.create_cad_figure(figsize=(17, 11), dpi=300)
    x0, y0, w, h = du.draw_sheet_border(ax)
    du.draw_title_block(ax, x0, y0, w, h,
                        title="WING AIRFOIL CROSS-SECTIONS & INTERNAL CONSTRUCTION",
                        dwg_no="DWG-EO-2026-005",
                        scale="1:1 & 1:2", rev="A.1", sheet="5 OF 9")

    # Airfoil generation function (Biomimetic cambered thin eagle airfoil)
    def generate_airfoil_points(chord, max_t=0.065, max_c=0.045, n_pts=80):
        # x/c distribution with cosine clustering
        beta = np.linspace(0, np.pi, n_pts)
        xc = 0.5 * (1 - np.cos(beta))
        # Camber line: max camber at xc = 0.30
        yc = np.where(xc < 0.3,
                      max_c / (0.3**2) * (2 * 0.3 * xc - xc**2),
                      max_c / ((1 - 0.3)**2) * ((1 - 2 * 0.3) + 2 * 0.3 * xc - xc**2))
        # Thickness distribution (thin 6.5% reflexed section)
        yt = 5 * max_t * (0.2969 * np.sqrt(xc) - 0.1260 * xc - 0.3516 * xc**2 + 0.2843 * xc**3 - 0.1015 * xc**4)
        xu = xc * chord
        yu = (yc + yt/2) * chord
        xl = xc * chord
        yl = (yc - yt/2) * chord
        return xu, yu, xl, yl

    # 1. SECTION A-A: ROOT AIRFOIL (FULL SCALE 1:1, CHORD = 300 mm)
    # Canvas origin for Section A-A:
    sec_a_x0 = x0 + 25.0
    sec_a_y0 = y0 + h - 75.0
    scale_a = 0.88  # 1 mm = 0.88 mm canvas (fits 300 mm chord into ~264 mm width)

    c_root = 300.0
    xu, yu, xl, yl = generate_airfoil_points(c_root, max_t=0.065, max_c=0.045)

    poly_a = [(sec_a_x0 + x * scale_a, sec_a_y0 + y * scale_a) for x, y in zip(xu, yu)] + \
             [(sec_a_x0 + x * scale_a, sec_a_y0 + y * scale_a) for x, y in reversed(list(zip(xl, yl)))]
    ax.add_patch(patches.Polygon(poly_a, closed=True, facecolor='#F1F5F9', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.8))

    # Chord reference line (X-axis)
    ax.plot([sec_a_x0, sec_a_x0 + c_root * scale_a], [sec_a_y0, sec_a_y0], color=du.COLOR_CENTER, linewidth=0.7, linestyle='-.')
    ax.text(sec_a_x0 - 3, sec_a_y0, "CHORD LINE", fontsize=5.5, color=du.COLOR_CENTER, ha='right', va='center')

    # Internal Structural Elements in Root Section A-A:
    # A. Leading Edge Carbon D-Spar Tube: Ø10.0 mm at X = 18.0 mm
    spar_cx = sec_a_x0 + 18.0 * scale_a
    spar_cy = sec_a_y0 + 6.5 * scale_a
    spar_r = 5.0 * scale_a
    ax.add_patch(patches.Circle((spar_cx, spar_cy), spar_r, facecolor='#0284C7', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.2))
    ax.add_patch(patches.Circle((spar_cx, spar_cy), spar_r * 0.8, facecolor='#FFFFFF', edgecolor='#0284C7', linewidth=0.8)) # ID 8mm

    # B. Wing Root Flapping Hinge Clevis Bushing at X = 45.0 mm
    h_cx = sec_a_x0 + 45.0 * scale_a
    h_cy = sec_a_y0 + 0.0 * scale_a
    ax.add_patch(patches.Circle((h_cx, h_cy), 3.5 * scale_a, facecolor='#DC2626', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))
    ax.add_patch(patches.Circle((h_cx, h_cy), 2.5 * scale_a, facecolor='#FFFFFF', edgecolor='#DC2626', linewidth=0.8)) # Pin Ø5mm

    # C. Rocker Horn Moment Arm (extending downward 42.0 mm)
    horn_tip_x = h_cx - 10.0 * scale_a
    horn_tip_y = h_cy - 42.0 * scale_a
    ax.plot([h_cx, horn_tip_x], [h_cy, horn_tip_y], color='#DC2626', linewidth=2.4)
    ax.add_patch(patches.Circle((horn_tip_x, horn_tip_y), 3.0 * scale_a, facecolor='#FEE2E2', edgecolor='#DC2626', linewidth=1.2))
    ax.add_patch(patches.Circle((horn_tip_x, horn_tip_y), 1.5 * scale_a, facecolor='#FFFFFF', edgecolor='#DC2626', linewidth=0.8)) # M4 Heim

    # D. Diagonal Spar Socket at X = 68.0 mm (Ø6.0 mm)
    diag_cx = sec_a_x0 + 68.0 * scale_a
    diag_cy = sec_a_y0 + 4.5 * scale_a
    ax.add_patch(patches.Circle((diag_cx, diag_cy), 3.0 * scale_a, facecolor='#38BDF8', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))

    # E. Lightweight Truss Pockets (Rohacell core cutouts)
    for px, pw, ph in [(100.0, 30.0, 10.0), (145.0, 35.0, 9.0), (195.0, 35.0, 7.5), (245.0, 28.0, 5.0)]:
        p_box_x = sec_a_x0 + px * scale_a
        p_box_y = sec_a_y0 + 2.0 * scale_a
        ax.add_patch(patches.Rectangle((p_box_x, p_box_y), pw * scale_a, ph * scale_a,
                                       facecolor='#FFFFFF', edgecolor='#94A3B8', linewidth=0.7, linestyle='--'))

    # F. Trailing Edge Carbon Batten Rod (Ø1.5 mm) at X = 300.0 mm
    te_cx = sec_a_x0 + 298.5 * scale_a
    te_cy = sec_a_y0 + 0.0 * scale_a
    ax.add_patch(patches.Circle((te_cx, te_cy), 1.2 * scale_a, facecolor='#334155', edgecolor=du.COLOR_LINE_HEAVY, linewidth=0.8))

    # Dimensions for Section A-A
    # Chord: 300.0 mm
    du.draw_dim_h(ax, sec_a_x0, sec_a_x0 + c_root * scale_a, sec_a_y0 + 26.0 * scale_a, "ROOT CHORD = 300.0 mm",
                  ext_y1=sec_a_y0, ext_y2=sec_a_y0, text_offset=2.5, fontsize=7.0)
    # Hinge Location: 45.0 mm
    du.draw_dim_h(ax, sec_a_x0, h_cx, sec_a_y0 + 17.0 * scale_a, "45.0 HINGE",
                  ext_y1=sec_a_y0, ext_y2=h_cy, text_offset=2.0, fontsize=5.5, color='#DC2626')
    # Max Thickness: 19.5 mm at 28% chord (X = 84 mm)
    t_max_x = sec_a_x0 + 84.0 * scale_a
    t_top = sec_a_y0 + 15.5 * scale_a
    t_bot = sec_a_y0 - 4.0 * scale_a
    du.draw_dim_v(ax, t_bot, t_top, t_max_x + 12.0 * scale_a, "19.5 mm (6.5%)",
                  ext_x1=t_max_x, ext_x2=t_max_x, text_offset=2.0, fontsize=5.5)
    # Horn Length: 42.0 mm
    du.draw_dim_v(ax, horn_tip_y, h_cy, h_cx + 10.0 * scale_a, "42.0 mm MOMENT ARM",
                  ext_x1=h_cx, ext_x2=horn_tip_x, text_offset=2.2, fontsize=5.5, color='#DC2626')

    # Section A-A Title & Callouts
    ax.text(sec_a_x0, sec_a_y0 + 34.0 * scale_a, "SECTION A-A: ROOT AIRFOIL (FULL SCALE 1:1)",
            fontsize=8.0, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    du.draw_callout(ax, spar_cx, spar_cy + spar_r, spar_cx - 10, spar_cy + 25 * scale_a,
                    "PRIMARY D-TUBE SPAR\nØ10.0mm OD x 1.0mm 3K CARBON", balloon=1)
    du.draw_callout(ax, h_cx, h_cy, h_cx + 25 * scale_a, h_cy + 25 * scale_a,
                    "WING HINGE BEARING BORE\nØ7.0mm H7 WITH IGUS FLANGED PEEK BUSHING\nPIVOT AXIS FOR Ø5mm Ti PIN", balloon=2)
    du.draw_callout(ax, horn_tip_x, horn_tip_y, horn_tip_x - 15, horn_tip_y - 10,
                    "FLAPPING ROCKER LEVER\n7075-T6 CNC BILLET ARM\nM4 SPHERICAL ROD END (HEIM)", balloon=3)
    du.draw_callout(ax, te_cx, te_cy, te_cx - 15, te_cy - 18 * scale_a,
                    "TRAILING EDGE BATTEN\nØ1.5mm CARBON ROD IN DACRON POCKET", balloon=4)

    # -------------------------------------------------------------------------
    # 2. SECTION B-B: MAC AIRFOIL (SCALE 1:2, CHORD = 240 mm at Y = 314.5 mm)
    # -------------------------------------------------------------------------
    sec_b_x0 = x0 + 25.0
    sec_b_y0 = y0 + 105.0
    scale_b = 0.55  # 1 mm = 0.55 mm canvas

    c_mac = 240.0
    xu_b, yu_b, xl_b, yl_b = generate_airfoil_points(c_mac, max_t=0.065, max_c=0.042)
    poly_b = [(sec_b_x0 + x * scale_b, sec_b_y0 + y * scale_b) for x, y in zip(xu_b, yu_b)] + \
             [(sec_b_x0 + x * scale_b, sec_b_y0 + y * scale_b) for x, y in reversed(list(zip(xl_b, yl_b)))]
    ax.add_patch(patches.Polygon(poly_b, closed=True, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.4))
    ax.plot([sec_b_x0, sec_b_x0 + c_mac * scale_b], [sec_b_y0, sec_b_y0], color=du.COLOR_CENTER, linewidth=0.6, linestyle='-.')

    # Primary Spar at MAC
    sp_b_cx = sec_b_x0 + 15.0 * scale_b
    sp_b_cy = sec_b_y0 + 5.2 * scale_b
    ax.add_patch(patches.Circle((sp_b_cx, sp_b_cy), 5.0 * scale_b, facecolor='#0284C7', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))
    # Dimensions MAC
    du.draw_dim_h(ax, sec_b_x0, sec_b_x0 + c_mac * scale_b, sec_b_y0 + 18.0 * scale_b, "MAC CHORD = 240.0 mm (Y = 314.5)",
                  ext_y1=sec_b_y0, ext_y2=sec_b_y0, text_offset=2.0, fontsize=6.0)
    ax.text(sec_b_x0, sec_b_y0 + 24.0 * scale_b, "SECTION B-B: MEAN AERODYNAMIC CHORD (SCALE 1:2)",
            fontsize=7.0, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    # -------------------------------------------------------------------------
    # 3. SECTION C-C: TIP AIRFOIL (SCALE 1:2, CHORD = 160 mm at Y = 700 mm)
    # -------------------------------------------------------------------------
    sec_c_x0 = x0 + 185.0
    sec_c_y0 = y0 + 105.0
    scale_c = 0.55

    c_tip = 160.0
    xu_c, yu_c, xl_c, yl_c = generate_airfoil_points(c_tip, max_t=0.065, max_c=0.038)
    poly_c = [(sec_c_x0 + x * scale_c, sec_c_y0 + y * scale_c) for x, y in zip(xu_c, yu_c)] + \
             [(sec_c_x0 + x * scale_c, sec_c_y0 + y * scale_c) for x, y in reversed(list(zip(xl_c, yl_c)))]
    ax.add_patch(patches.Polygon(poly_c, closed=True, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.4))
    ax.plot([sec_c_x0, sec_c_x0 + c_tip * scale_c], [sec_c_y0, sec_c_y0], color=du.COLOR_CENTER, linewidth=0.6, linestyle='-.')

    # Stepped spar at tip (Ø8.0 mm)
    sp_c_cx = sec_c_x0 + 12.0 * scale_c
    sp_c_cy = sec_c_y0 + 3.8 * scale_c
    ax.add_patch(patches.Circle((sp_c_cx, sp_c_cy), 4.0 * scale_c, facecolor='#0284C7', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))

    du.draw_dim_h(ax, sec_c_x0, sec_c_x0 + c_tip * scale_c, sec_c_y0 + 18.0 * scale_c, "TIP CHORD = 160.0 mm (Y = 700.0)",
                  ext_y1=sec_c_y0, ext_y2=sec_c_y0, text_offset=2.0, fontsize=6.0)
    ax.text(sec_c_x0, sec_c_y0 + 24.0 * scale_c, "SECTION C-C: TIP AIRFOIL (SCALE 1:2)",
            fontsize=7.0, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    # 4. Normalized Airfoil Coordinates Table (Lower Left)
    tbl_x = x0 + 10.0
    tbl_y = y0 + 68.0
    ax.text(tbl_x, tbl_y + 4, "NORMALIZED AIRFOIL PROFILE COORDINATES (AERO-EAGLE-6.5%):", fontsize=6.0, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    headers = ["STATION %c", "X/c", "Yu/c (UPPER)", "Yl/c (LOWER)", "CAMBER Yc/c", "THICKNESS t/c"]
    col_w = [18, 16, 22, 22, 22, 22]
    coord_data = [
        ["0.0% (LE)", "0.000", "0.0000", "0.0000", "0.0000", "0.0000"],
        ["2.5%", "0.025", "+0.0284", "-0.0122", "+0.0081", "0.0406"],
        ["5.0%", "0.050", "+0.0385", "-0.0151", "+0.0117", "0.0536"],
        ["10.0%", "0.100", "+0.0512", "-0.0172", "+0.0170", "0.0684"],
        ["20.0%", "0.200", "+0.0635", "-0.0154", "+0.0240", "0.0789"],
        ["30.0% (MAX)", "0.300", "+0.0675", "-0.0025", "+0.0325", "0.0650"],
        ["40.0%", "0.400", "+0.0620", "+0.0050", "+0.0335", "0.0570"],
        ["60.0%", "0.600", "+0.0450", "+0.0110", "+0.0280", "0.0340"],
        ["80.0%", "0.800", "+0.0240", "+0.0080", "+0.0160", "0.0160"],
        ["100.0% (TE)", "1.000", "+0.0020", "-0.0020", "0.0000", "0.0040"]
    ]

    tx_curr = tbl_x
    row_h = 3.2
    for c_idx, h_text in enumerate(headers):
        ax.add_patch(patches.Rectangle((tx_curr, tbl_y - row_h), col_w[c_idx], row_h, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_THIN, linewidth=0.5))
        ax.text(tx_curr + col_w[c_idx]/2, tbl_y - row_h/2, h_text, fontsize=4.5, fontweight='bold', ha='center', va='center')
        tx_curr += col_w[c_idx]

    for r_idx, r_data in enumerate(coord_data):
        ry_pos = tbl_y - (r_idx + 2) * row_h
        tx_curr = tbl_x
        bg_col = '#F8FAFC' if r_idx % 2 == 0 else '#FFFFFF'
        for c_idx, val in enumerate(r_data):
            ax.add_patch(patches.Rectangle((tx_curr, ry_pos), col_w[c_idx], row_h, facecolor=bg_col, edgecolor=du.COLOR_LINE_THIN, linewidth=0.4))
            ax.text(tx_curr + col_w[c_idx]/2, ry_pos + row_h/2, val, fontsize=4.5, ha='center', va='center')
            tx_curr += col_w[c_idx]

    # Notes Block
    notes = [
        "AIRFOIL DESIGNATION: AERO-EAGLE-6.5-CAMBER4.5 BIOMIMETIC SECTION.",
        "MAX THICKNESS: 6.5% AT 28% CHORD; MAX CAMBER: 4.5% AT 30% CHORD.",
        "RIBS FABRICATED FROM CNC CLOSED-CELL ROHACELL FOAM WITH UNI-CARBON CAPS.",
        "PASSIVE TORSIONAL FLEXIBILITY CONFIGURED VIA UN-BONDED LOWER AFT MEMBRANE.",
        "TRAILING EDGE SPAR ANCHOR BONDED USING FLEXIBLE CYANOACRYLATE/SILICONE."
    ]
    du.draw_notes_block(ax, x0 + 135.0, y0 + 65.0, notes, title="AIRFOIL & MATERIAL NOTES:")

    out_path = os.path.join(OUTPUT_DIR, "Wing_Cross_Section.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated: {out_path}")


# -------------------------------------------------------------------------
# DRAWING 6: WING HINGE & MECHANISM DETAIL (DWG-EO-2026-006)
# -------------------------------------------------------------------------
def generate_wing_hinge_detail():
    fig, ax = du.create_cad_figure(figsize=(17, 11), dpi=300)
    x0, y0, w, h = du.draw_sheet_border(ax)
    du.draw_title_block(ax, x0, y0, w, h,
                        title="WING FLAPPING HINGE & 4-BAR MECHANISM DETAIL",
                        dwg_no="DWG-EO-2026-006",
                        scale="2:1 & 1:1", rev="A.1", sheet="6 OF 9")

    # Layout:
    # Top-Left: View 1 - Front Elevation of Hinge & Rocker Assembly (Scale 2:1)
    # Top-Right: View 2 - Side Elevation of 4-Bar Flapping Kinematic Linkage (Scale 1:1)
    # Bottom-Left: View 3 - CNC Machined Clevis Bracket Component Detail (Scale 2:1)
    # Bottom-Center: Kinematic stroke table & ISO fit schedule

    # -------------------------------------------------------------------------
    # VIEW 1: FRONT ELEVATION OF HINGE ASSEMBLY (SCALE 2:1)
    # -------------------------------------------------------------------------
    v1_cx = x0 + 85.0
    v1_cy = y0 + h - 65.0
    s1 = 1.8  # Scale 2:1 factor

    # Fuselage Chassis Side Plate (2.0 mm Carbon Plate at Y = 46 mm)
    plate_x = v1_cx - 15.0 * s1
    plate_w = 2.0 * s1
    plate_h = 50.0 * s1
    ax.add_patch(patches.Rectangle((plate_x, v1_cy - 25.0 * s1), plate_w, plate_h, facecolor='#1E293B', edgecolor='#000', linewidth=1.0))
    ax.text(plate_x - 3, v1_cy + 15 * s1, "FUSELAGE SIDE PLATE\n(2.0mm CARBON TWILL)", fontsize=5, ha='right', va='center')

    # 7075-T6 Clevis Bracket (Fork width 12.0 mm, Prong thickness 6.0 mm each)
    # Base bolted to plate: width 8mm, prongs extend rightward
    base_x = plate_x + plate_w
    base_w = 6.0 * s1
    ax.add_patch(patches.Rectangle((base_x, v1_cy - 18.0 * s1), base_w, 36.0 * s1, facecolor='#CBD5E1', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.2))

    # Clevis Prongs (Top & Bottom forks)
    fork_len = 16.0 * s1
    prong_thick = 6.0 * s1
    fork_gap = 12.0 * s1
    # Top prong
    ax.add_patch(patches.Rectangle((base_x + base_w, v1_cy + fork_gap/2), fork_len, prong_thick, facecolor='#94A3B8', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.2))
    # Bottom prong
    ax.add_patch(patches.Rectangle((base_x + base_w, v1_cy - fork_gap/2 - prong_thick), fork_len, prong_thick, facecolor='#94A3B8', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.2))

    # Wing Hinge Tongue / Rocker Horn Hub (fits in 12mm fork gap, tongue width 11.8 mm)
    hub_w = 11.8 * s1
    hub_x = base_x + base_w + 3.0 * s1
    ax.add_patch(patches.Rectangle((hub_x, v1_cy - hub_w/2), 10.0 * s1, hub_w, facecolor='#FCA5A5', edgecolor='#DC2626', linewidth=1.2))

    # Wing Spar Socket (OD 10mm tube extending rightward)
    spar_ext_x = hub_x + 10.0 * s1
    ax.add_patch(patches.Rectangle((spar_ext_x, v1_cy - 5.0 * s1), 25.0 * s1, 10.0 * s1, facecolor='#38BDF8', edgecolor='#0284C7', linewidth=1.2))
    ax.text(spar_ext_x + 12.0 * s1, v1_cy, "Ø10mm D-SPAR", fontsize=5.5, fontweight='bold', color='#0369A1', ha='center', va='center')

    # Titanium Hinge Pin (Ø5.0 mm Ti-6Al-4V through prongs and hub)
    pin_cx = hub_x + 5.0 * s1
    pin_r = 2.5 * s1
    ax.add_patch(patches.Rectangle((pin_cx - pin_r, v1_cy - fork_gap/2 - prong_thick - 3.0 * s1),
                                   5.0 * s1, fork_gap + 2 * prong_thick + 6.0 * s1,
                                   facecolor='#FDE047', edgecolor='#B45309', linewidth=1.2))
    # Pin head and locknut
    ax.add_patch(patches.Rectangle((pin_cx - 4.0 * s1, v1_cy + fork_gap/2 + prong_thick + 1.0 * s1), 8.0 * s1, 3.0 * s1, facecolor='#B45309'))
    ax.add_patch(patches.Rectangle((pin_cx - 3.5 * s1, v1_cy - fork_gap/2 - prong_thick - 4.5 * s1), 7.0 * s1, 3.0 * s1, facecolor='#B45309'))

    # Rocker Horn Arm extending downward (L = 42.0 mm)
    horn_w = 6.0 * s1
    horn_h = 42.0 * s1
    horn_x = hub_x + 2.0 * s1
    ax.add_patch(patches.Rectangle((horn_x, v1_cy - horn_h), horn_w, horn_h, facecolor='#EF4444', edgecolor='#991B1B', linewidth=1.2))
    # Ball Link at tip
    ax.add_patch(patches.Circle((horn_x + horn_w/2, v1_cy - horn_h), 4.0 * s1, facecolor='#FEE2E2', edgecolor='#DC2626', linewidth=1.2))
    ax.add_patch(patches.Circle((horn_x + horn_w/2, v1_cy - horn_h), 2.0 * s1, facecolor='#FFFFFF', edgecolor='#DC2626', linewidth=0.8)) # M4

    # Pushrod Dogbone Connecting Rod
    rod_tip_x = horn_x + horn_w/2
    rod_tip_y = v1_cy - horn_h
    ax.plot([rod_tip_x, rod_tip_x - 18.0 * s1], [rod_tip_y, rod_tip_y - 15.0 * s1], color='#334155', linewidth=3.0)
    ax.text(rod_tip_x - 10 * s1, rod_tip_y - 12 * s1, "CONNECTING ROD\n(7075-T6 DOGBONE)", fontsize=5, ha='right', va='center')

    # Dimensions for View 1
    # Fork Gap: 12.0 mm
    du.draw_dim_v(ax, v1_cy - fork_gap/2, v1_cy + fork_gap/2, base_x + base_w + fork_len + 5.0 * s1, "12.00 +0.10/-0.00",
                  ext_x1=base_x + base_w + fork_len, ext_x2=base_x + base_w + fork_len, text_offset=2.2, fontsize=5.5)
    # Prong Thickness: 6.0 mm
    du.draw_dim_v(ax, v1_cy + fork_gap/2, v1_cy + fork_gap/2 + prong_thick, base_x + base_w + fork_len + 5.0 * s1, "6.0",
                  ext_x1=base_x + base_w + fork_len, ext_x2=base_x + base_w + fork_len, text_offset=2.0, fontsize=5.0)
    # Pin Diameter: Ø5.0 mm g6
    du.draw_dim_h(ax, pin_cx - pin_r, pin_cx + pin_r, v1_cy + fork_gap/2 + prong_thick + 7.0 * s1, "Ø5.0 g6",
                  ext_y1=v1_cy, ext_y2=v1_cy, text_offset=2.0, fontsize=5.5, color='#B45309')
    # Rocker Length: 42.0 mm
    du.draw_dim_v(ax, v1_cy - horn_h, v1_cy, horn_x - 8.0 * s1, "42.00 ±0.05 MOMENT ARM",
                  ext_x1=horn_x, ext_x2=pin_cx, text_offset=-2.5, fontsize=6.0, color='#DC2626')

    ax.text(v1_cx - 15.0 * s1, v1_cy + 25.0 * s1, "VIEW 1: FRONT ELEVATION - FLAPPING HINGE (SCALE 2:1)",
            fontsize=7.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    # -------------------------------------------------------------------------
    # VIEW 2: 4-BAR FLAPPING MECHANISM KINEMATICS (SIDE VIEW, SCALE 1:1)
    # -------------------------------------------------------------------------
    v2_cx = x0 + 260.0
    v2_cy = y0 + h - 65.0
    s2 = 1.1

    # Crank Center: (0, 0) in mechanism relative frame
    crank_ox = v2_cx
    crank_oy = v2_cy - 15.0 * s2
    crank_r = 18.0 * s2  # Crank Radius = 18.0 mm
    ax.add_patch(patches.Circle((crank_ox, crank_oy), crank_r, fill=False, edgecolor='#B91C1C', linewidth=1.2, linestyle='--'))
    ax.plot([crank_ox - crank_r - 4, crank_ox + crank_r + 4], [crank_oy, crank_oy], color=du.COLOR_CENTER, linewidth=0.6, linestyle='-.')
    ax.plot([crank_ox, crank_ox], [crank_oy - crank_r - 4, crank_oy + crank_r + 4], color=du.COLOR_CENTER, linewidth=0.6, linestyle='-.')
    ax.text(crank_ox, crank_oy - crank_r - 5, "CRANK WHEEL (r = 18.0 mm)", fontsize=5.5, fontweight='bold', color='#B91C1C', ha='center', va='top')

    # Fixed Frame Pivot (Wing Hinge Axis): (X = 45 mm, Z = 0 mm)
    # Let relative distance be dx = 0, dz = +38 mm
    hinge_ox = crank_ox
    hinge_oy = crank_oy + 38.0 * s2
    ax.add_patch(patches.Circle((hinge_ox, hinge_oy), 3.0 * s2, facecolor='#DC2626', edgecolor=du.COLOR_LINE_HEAVY, linewidth=1.0))
    ax.text(hinge_ox + 5, hinge_oy, "WING HINGE PIVOT (Z = 0.0)", fontsize=5.5, fontweight='bold', color='#DC2626', va='center')

    # Linkage in 2 Positions:
    # Position A: Crank at Top Dead Center (Wing at Max Downstroke -20°)
    c_pin_a = (crank_ox, crank_oy + crank_r)
    # Position B: Crank at Bottom Dead Center (Wing at Max Upstroke +35°)
    c_pin_b = (crank_ox, crank_oy - crank_r)

    # Connecting Rod (L = 65.0 mm)
    rod_len = 65.0 * s2
    horn_r = 42.0 * s2

    # Draw kinematic schematic
    ax.plot([crank_ox, c_pin_a[0]], [crank_oy, c_pin_a[1]], color='#B91C1C', linewidth=2.0)
    ax.add_patch(patches.Circle(c_pin_a, 2.0 * s2, facecolor='#F87171'))

    # Rocker arm A (downstroke)
    horn_a = (hinge_ox - horn_r * math.cos(math.radians(20)), hinge_oy - horn_r * math.sin(math.radians(20)))
    ax.plot([c_pin_a[0], horn_a[0]], [c_pin_a[1], horn_a[1]], color='#2563EB', linewidth=1.8, linestyle='--')
    ax.plot([hinge_ox, horn_a[0]], [hinge_oy, horn_a[1]], color='#DC2626', linewidth=2.0)

    # Rocker arm B (upstroke)
    horn_b = (hinge_ox - horn_r * math.cos(math.radians(-35)), hinge_oy - horn_r * math.sin(math.radians(-35)))
    ax.plot([c_pin_b[0], horn_b[0]], [c_pin_b[1], horn_b[1]], color='#16A34A', linewidth=1.8, linestyle=':')
    ax.plot([hinge_ox, horn_b[0]], [hinge_oy, horn_b[1]], color='#DC2626', linewidth=2.0)

    # Kinematic labels
    ax.text(horn_a[0] - 5, horn_a[1], "-20.0° DOWNSTROKE", fontsize=5.5, fontweight='bold', color='#2563EB', ha='right', va='center')
    ax.text(horn_b[0] - 5, horn_b[1], "+35.0° UPSTROKE", fontsize=5.5, fontweight='bold', color='#16A34A', ha='right', va='center')

    # Dimensions for View 2
    du.draw_dim_v(ax, crank_oy - crank_r, crank_oy + crank_r, crank_ox + crank_r + 10.0 * s2, "36.0 mm TRAVEL (2r)",
                  ext_x1=crank_ox, ext_x2=crank_ox, text_offset=2.5, fontsize=6.0, color='#B91C1C')
    du.draw_dim_v(ax, crank_oy, hinge_oy, crank_ox - crank_r - 12.0 * s2, "38.0 mm CENTER DISTANCE",
                  ext_x1=crank_ox, ext_x2=hinge_ox, text_offset=-2.5, fontsize=5.5)

    ax.text(v2_cx - 20, v2_cy + 25.0 * s2, "VIEW 2: 4-BAR KINEMATIC STROKE DIAGRAM (SCALE 1:1)",
            fontsize=7.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    # -------------------------------------------------------------------------
    # VIEW 3: CNC CLEVIS BRACKET DETAILED COMPONENT DRAWING (SCALE 2:1)
    # -------------------------------------------------------------------------
    v3_cx = x0 + 10.0
    v3_cy = y0 + 68.0

    ax.text(v3_cx, v3_cy + 4, "CLEVIS BRACKET CNC MACHINING SPECIFICATIONS (7075-T6 BILLET):", fontsize=6.5, fontweight='bold', color=du.COLOR_LINE_HEAVY)

    # Detail specs table
    headers_c = ["FEATURE", "NOMINAL SIZE", "TOLERANCE", "FIT / STANDARD", "SURFACE FINISH"]
    col_wc = [25, 25, 25, 30, 25]
    clevis_specs = [
        ["PIN PIVOT BORE", "Ø 7.000 mm", "+0.015 / 0.000", "ISO H7 (PRESS FIT)", "Ra 0.4 µm (GROUND)"],
        ["CLEVIS FORK GAP", "12.000 mm", "+0.080 / +0.020", "SLIP FIT (F8)", "Ra 0.8 µm (MILLED)"],
        ["PRONG THICKNESS", "6.000 mm", "±0.050 mm", "ISO 2768-m", "Ra 1.6 µm"],
        ["BASE LENGTH", "40.000 mm", "±0.100 mm", "ISO 2768-m", "Ra 1.6 µm"],
        ["MOUNTING HOLES (4x)", "Ø 3.200 mm (M3)", "+0.100 / 0.000", "CLEARANCE FIT", "COUNTERSUNK 90°"]
    ]

    tx_curr = v3_cx
    row_h = 3.6
    for c_idx, h_text in enumerate(headers_c):
        ax.add_patch(patches.Rectangle((tx_curr, v3_cy - row_h), col_wc[c_idx], row_h, facecolor='#E2E8F0', edgecolor=du.COLOR_LINE_THIN, linewidth=0.5))
        ax.text(tx_curr + col_wc[c_idx]/2, v3_cy - row_h/2, h_text, fontsize=5.0, fontweight='bold', ha='center', va='center')
        tx_curr += col_wc[c_idx]

    for r_idx, r_data in enumerate(clevis_specs):
        ry_pos = v3_cy - (r_idx + 2) * row_h
        tx_curr = v3_cx
        bg_col = '#F8FAFC' if r_idx % 2 == 0 else '#FFFFFF'
        for c_idx, val in enumerate(r_data):
            ax.add_patch(patches.Rectangle((tx_curr, ry_pos), col_wc[c_idx], row_h, facecolor=bg_col, edgecolor=du.COLOR_LINE_THIN, linewidth=0.4))
            ax.text(tx_curr + col_wc[c_idx]/2, ry_pos + row_h/2, val, fontsize=5.0, ha='center', va='center')
            tx_curr += col_wc[c_idx]

    # Notes Block
    notes = [
        "MATERIAL: 7075-T651 AEROSPACE ALUMINUM ALLOY (TENSILE STRENGTH 572 MPa).",
        "HINGE PIN: TITANIUM Ti-6Al-4V GRADE 5 GROUND PIN, HARD CHROME / DLC COATED.",
        "BEARINGS: IGUS IGLIDUR J FLANGED SLEEVE BUSHINGS (MAINTENANCE-FREE DRY OPERATION).",
        "CRANK & CONNECTING ROD BEARINGS: DUAL SHIELDED ABEC-5 CHROME STEEL BALL BEARINGS.",
        "FASTENERS: GRADE 10.9 TORX BUTTON HEAD SCREWS WITH MEDIUM LOCTITE 243."
    ]
    du.draw_notes_block(ax, x0 + 145.0, y0 + 65.0, notes, title="MECHANISM FABRICATION NOTES:")

    out_path = os.path.join(OUTPUT_DIR, "Wing_Hinge_Detail.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated: {out_path}")

if __name__ == '__main__':
    generate_wing_dimensions()
    generate_wing_cross_section()
    generate_wing_hinge_detail()
