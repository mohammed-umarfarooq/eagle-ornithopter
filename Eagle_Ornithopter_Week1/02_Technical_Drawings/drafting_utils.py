"""
Project Aquila: Eagle-Inspired Robotic Ornithopter
Technical Drawing Generator Module
Generates 9 high-resolution professional engineering drawings conforming to ISO/ASME standards.
"""

import os
import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.path import Path
import matplotlib.patheffects as patheffects

# Output directory
OUTPUT_DIR = r"c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\02_Technical_Drawings"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Drafting Style Constants
COLOR_LINE_HEAVY = '#0F172A'    # Main visible outlines (black/navy)
COLOR_LINE_MEDIUM = '#1E293B'   # Secondary outlines
COLOR_LINE_THIN = '#475569'     # Dimension & extension lines
COLOR_HIDDEN = '#64748B'        # Hidden dashed lines
COLOR_CENTER = '#DC2626'        # Centerlines (red)
COLOR_DATUM = '#2563EB'         # Datum lines & markers (blue)
COLOR_HATCH = '#94A3B8'         # Crosshatching
COLOR_BG = '#FFFFFF'            # Crisp drawing paper
COLOR_ACCENT = '#D97706'        # Biomimetic accent / highlight
COLOR_CG = '#000000'            # Center of gravity marker

def create_cad_figure(figsize=(17, 11), dpi=300):
    """Creates a standardized CAD drafting canvas."""
    fig = plt.figure(figsize=figsize, dpi=dpi, facecolor=COLOR_BG)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=COLOR_BG)
    ax.set_aspect('equal')
    return fig, ax

def draw_sheet_border(ax, width=431.8, height=279.4, zones_h=6, zones_v=4):
    """Draws ISO standard drawing frame with zone reference border."""
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis('off')

    # Margins: Left = 20 mm (binding), Top = 10 mm, Right = 10 mm, Bottom = 10 mm
    m_left, m_right, m_bottom, m_top = 20.0, 10.0, 10.0, 10.0
    x0, y0 = m_left, m_bottom
    w, h = width - m_left - m_right, height - m_bottom - m_top

    # Outer border
    ax.add_patch(patches.Rectangle((5, 5), width - 10, height - 10,
                                   fill=False, edgecolor=COLOR_LINE_HEAVY, linewidth=0.8))
    # Inner border (thick)
    ax.add_patch(patches.Rectangle((x0, y0), w, h,
                                   fill=False, edgecolor=COLOR_LINE_HEAVY, linewidth=1.8))

    # Zone marks along horizontal borders (1 to zones_h)
    dx = w / zones_h
    for i in range(zones_h):
        zx = x0 + i * dx
        ax.plot([zx, zx], [height - m_top, height - 5], color=COLOR_LINE_MEDIUM, linewidth=0.6)
        ax.plot([zx, zx], [5, m_bottom], color=COLOR_LINE_MEDIUM, linewidth=0.6)
        lbl = str(i + 1)
        ax.text(zx + dx / 2, height - 7.5, lbl, ha='center', va='center', fontsize=7, fontweight='bold', color=COLOR_LINE_THIN)
        ax.text(zx + dx / 2, 7.5, lbl, ha='center', va='center', fontsize=7, fontweight='bold', color=COLOR_LINE_THIN)

    # Zone marks along vertical borders (A to D)
    dy = h / zones_v
    for j in range(zones_v):
        zy = y0 + j * dy
        ax.plot([5, m_left], [zy, zy], color=COLOR_LINE_MEDIUM, linewidth=0.6)
        ax.plot([width - m_right, width - 5], [zy, zy], color=COLOR_LINE_MEDIUM, linewidth=0.6)
        lbl = chr(65 + zones_v - 1 - j)
        ax.text(12.5, zy + dy / 2, lbl, ha='center', va='center', fontsize=7, fontweight='bold', color=COLOR_LINE_THIN)
        ax.text(width - 7.5, zy + dy / 2, lbl, ha='center', va='center', fontsize=7, fontweight='bold', color=COLOR_LINE_THIN)

    return x0, y0, w, h

def draw_title_block(ax, x0, y0, w, h, title, dwg_no, scale="1:5", rev="A.1", sheet="1 OF 9"):
    """Draws an ASME / ISO compliant technical title block in the bottom-right corner."""
    tb_w = 155.0
    tb_h = 42.0
    bx = x0 + w - tb_w
    by = y0

    # Title block outer border
    ax.add_patch(patches.Rectangle((bx, by), tb_w, tb_h, fill=True, facecolor='#F8FAFC',
                                   edgecolor=COLOR_LINE_HEAVY, linewidth=1.5))

    # Horizontal divider lines
    ax.plot([bx, bx + tb_w], [by + 28, by + 28], color=COLOR_LINE_HEAVY, linewidth=1.0)
    ax.plot([bx, bx + tb_w], [by + 16, by + 16], color=COLOR_LINE_HEAVY, linewidth=0.8)
    ax.plot([bx, bx + tb_w], [by + 8, by + 8], color=COLOR_LINE_HEAVY, linewidth=0.6)

    # Vertical divider lines
    ax.plot([bx + 90, bx + 90], [by + 16, by + 42], color=COLOR_LINE_HEAVY, linewidth=0.8)
    ax.plot([bx + 45, bx + 45], [by, by + 16], color=COLOR_LINE_HEAVY, linewidth=0.6)
    ax.plot([bx + 85, bx + 85], [by, by + 16], color=COLOR_LINE_HEAVY, linewidth=0.6)
    ax.plot([bx + 120, bx + 120], [by, by + 16], color=COLOR_LINE_HEAVY, linewidth=0.6)

    # Row 1: Company / Project & Projection
    ax.text(bx + 3, by + 37, "PROJECT AQUILA | BIOMIMETIC AERO LAB", fontsize=7, fontweight='bold', color=COLOR_LINE_HEAVY)
    ax.text(bx + 3, by + 31.5, "EAGLE ORNITHOPTER MECHANICAL DESIGN", fontsize=6, color=COLOR_LINE_THIN)

    # 3rd Angle Projection Symbol in the top right of title block
    px, py = bx + 122, by + 34
    draw_projection_symbol(ax, px, py, s=4.5)
    ax.text(bx + 93, by + 30, "THIRD ANGLE PROJ.", fontsize=5, color=COLOR_LINE_THIN)

    # Row 2: Drawing Title
    ax.text(bx + 3, by + 23.5, "DRAWING TITLE:", fontsize=5, color=COLOR_LINE_THIN)
    ax.text(bx + 3, by + 18.5, title.upper(), fontsize=7.5, fontweight='bold', color=COLOR_LINE_HEAVY)
    ax.text(bx + 93, by + 23.5, "DWG NO:", fontsize=5, color=COLOR_LINE_THIN)
    ax.text(bx + 93, by + 18.5, dwg_no, fontsize=7.5, fontweight='bold', color=COLOR_DATUM)

    # Row 3 & 4: Metadata grid
    ax.text(bx + 3, by + 12, "SCALE:", fontsize=5, color=COLOR_LINE_THIN)
    ax.text(bx + 3, by + 9.5, scale, fontsize=6.5, fontweight='bold', color=COLOR_LINE_HEAVY)

    ax.text(bx + 48, by + 12, "UNITS:", fontsize=5, color=COLOR_LINE_THIN)
    ax.text(bx + 48, by + 9.5, "MILLIMETERS [mm]", fontsize=6, fontweight='bold', color=COLOR_LINE_HEAVY)

    ax.text(bx + 88, by + 12, "TOLERANCE:", fontsize=5, color=COLOR_LINE_THIN)
    ax.text(bx + 88, by + 9.5, "ISO 2768-m (±0.5)", fontsize=5.5, color=COLOR_LINE_HEAVY)

    ax.text(bx + 123, by + 12, "REVISION:", fontsize=5, color=COLOR_LINE_THIN)
    ax.text(bx + 123, by + 9.5, rev, fontsize=6.5, fontweight='bold', color='#B91C1C')

    # Bottom Row: Designer, Date, Status, Sheet
    ax.text(bx + 3, by + 4, "DRAWN: MECHANICAL DESIGN ENG.", fontsize=5, color=COLOR_LINE_THIN)
    ax.text(bx + 48, by + 4, "DATE: 2026-11-08", fontsize=5, color=COLOR_LINE_THIN)
    ax.text(bx + 88, by + 4, "STATUS: RELEASED", fontsize=5, fontweight='bold', color='#15803D')
    ax.text(bx + 123, by + 4, f"SHEET: {sheet}", fontsize=5.5, fontweight='bold', color=COLOR_LINE_HEAVY)

def draw_projection_symbol(ax, x, y, s=5):
    """Draws standard Third Angle Projection conical frustum symbol."""
    # Frustum
    h = s * 0.9
    w1 = s * 0.5
    w2 = s * 1.0
    dx = s * 1.3
    ax.plot([x, x + dx], [y - w1/2, y - w2/2], color=COLOR_LINE_MEDIUM, linewidth=0.7)
    ax.plot([x, x + dx], [y + w1/2, y + w2/2], color=COLOR_LINE_MEDIUM, linewidth=0.7)
    ax.plot([x, x], [y - w1/2, y + w1/2], color=COLOR_LINE_MEDIUM, linewidth=0.7)
    ax.plot([x + dx, x + dx], [y - w2/2, y + w2/2], color=COLOR_LINE_MEDIUM, linewidth=0.7)
    ax.plot([x - 2, x + dx + 2], [y, y], color=COLOR_CENTER, linewidth=0.5, linestyle='-.')

    # Concentric circles
    cx = x + dx + s * 0.9
    ax.add_patch(patches.Circle((cx, y), w1/2, fill=False, edgecolor=COLOR_LINE_MEDIUM, linewidth=0.7))
    ax.add_patch(patches.Circle((cx, y), w2/2, fill=False, edgecolor=COLOR_LINE_MEDIUM, linewidth=0.7))
    ax.plot([cx - w2/2 - 2, cx + w2/2 + 2], [y, y], color=COLOR_CENTER, linewidth=0.5, linestyle='-.')
    ax.plot([cx, cx], [y - w2/2 - 2, y + w2/2 + 2], color=COLOR_CENTER, linewidth=0.5, linestyle='-.')

def draw_dim_h(ax, x1, x2, y, text, ext_y1=None, ext_y2=None, text_offset=2.5, fontsize=7, color=COLOR_LINE_HEAVY):
    """Draws a horizontal dimension line with extension lines, arrows, and centered text."""
    if x1 > x2:
        x1, x2 = x2, x1
    # Extension lines
    if ext_y1 is not None:
        ey_low = min(ext_y1, y)
        ey_high = max(ext_y1, y) + 2.0
        ax.plot([x1, x1], [ey_low, ey_high], color=COLOR_LINE_THIN, linewidth=0.5)
    if ext_y2 is not None:
        ey_low = min(ext_y2, y)
        ey_high = max(ext_y2, y) + 2.0
        ax.plot([x2, x2], [ey_low, ey_high], color=COLOR_LINE_THIN, linewidth=0.5)

    # Dimension line with arrows
    ax.annotate('', xy=(x1, y), xytext=(x2, y),
                arrowprops=dict(arrowstyle='<->, head_width=2.5, head_length=5',
                                color=color, lw=0.7, shrinkA=0, shrinkB=0))
    # Text
    tx = (x1 + x2) / 2
    ty = y + text_offset
    ax.text(tx, ty, text, ha='center', va='center', fontsize=fontsize, fontweight='bold', color=color,
            bbox=dict(boxstyle='square,pad=0.15', fc=COLOR_BG, ec='none'))

def draw_dim_v(ax, y1, y2, x, text, ext_x1=None, ext_x2=None, text_offset=2.5, fontsize=7, color=COLOR_LINE_HEAVY):
    """Draws a vertical dimension line with extension lines, arrows, and centered text."""
    if y1 > y2:
        y1, y2 = y2, y1
    # Extension lines
    if ext_x1 is not None:
        ex_low = min(ext_x1, x)
        ex_high = max(ext_x1, x) + 2.0
        ax.plot([ex_low, ex_high], [y1, y1], color=COLOR_LINE_THIN, linewidth=0.5)
    if ext_x2 is not None:
        ex_low = min(ext_x2, x)
        ex_high = max(ext_x2, x) + 2.0
        ax.plot([ex_low, ex_high], [y2, y2], color=COLOR_LINE_THIN, linewidth=0.5)

    # Dimension line with arrows
    ax.annotate('', xy=(x, y1), xytext=(x, y2),
                arrowprops=dict(arrowstyle='<->, head_width=2.5, head_length=5',
                                color=color, lw=0.7, shrinkA=0, shrinkB=0))
    # Text
    tx = x + text_offset
    ty = (y1 + y2) / 2
    ax.text(tx, ty, text, ha='center', va='center', fontsize=fontsize, fontweight='bold', color=color,
            rotation=90, bbox=dict(boxstyle='square,pad=0.15', fc=COLOR_BG, ec='none'))

def draw_callout(ax, target_x, target_y, text_x, text_y, text, balloon=None, fontsize=6.5):
    """Draws a leader line with elbow pointing to target_x, target_y."""
    elbow_x = text_x - 3.0 if text_x > target_x else text_x + 3.0
    ax.plot([target_x, elbow_x, text_x], [target_y, text_y, text_y], color=COLOR_LINE_THIN, linewidth=0.7)
    # Arrow at target
    ax.annotate('', xy=(target_x, target_y), xytext=(elbow_x, text_y),
                arrowprops=dict(arrowstyle='->, head_width=2.0, head_length=4',
                                color=COLOR_LINE_MEDIUM, lw=0.7, shrinkA=0, shrinkB=0))
    # Text or Balloon
    if balloon is not None:
        ax.add_patch(patches.Circle((text_x, text_y), 3.5, fill=True, facecolor='#FEF3C7',
                                    edgecolor=COLOR_LINE_HEAVY, linewidth=1.0))
        ax.text(text_x, text_y, str(balloon), ha='center', va='center', fontsize=7, fontweight='bold')
        ax.text(text_x + 5.0, text_y, text, ha='left', va='center', fontsize=fontsize, color=COLOR_LINE_HEAVY)
    else:
        align = 'left' if text_x > target_x else 'right'
        ax.text(text_x, text_y + 1.0, text, ha=align, va='bottom', fontsize=fontsize, color=COLOR_LINE_HEAVY,
                bbox=dict(boxstyle='square,pad=0.1', fc=COLOR_BG, ec='none'))

def draw_cg_marker(ax, x, y, label="CG", size=4.5):
    """Draws standard aeronautical Center of Gravity symbol (quartered circle)."""
    # Circle outline
    ax.add_patch(patches.Circle((x, y), size, fill=True, facecolor=COLOR_BG, edgecolor=COLOR_CG, linewidth=1.0))
    # Quadrant 1 (top-right) and Quadrant 3 (bottom-left) filled black
    q1 = patches.Wedge((x, y), size, 0, 90, facecolor=COLOR_CG, edgecolor=COLOR_CG, linewidth=0.5)
    q3 = patches.Wedge((x, y), size, 180, 270, facecolor=COLOR_CG, edgecolor=COLOR_CG, linewidth=0.5)
    ax.add_patch(q1)
    ax.add_patch(q3)
    # Center lines
    ax.plot([x - size - 2, x + size + 2], [y, y], color=COLOR_CG, linewidth=0.7)
    ax.plot([x, x], [y - size - 2, y + size + 2], color=COLOR_CG, linewidth=0.7)
    # Label
    ax.text(x + size + 2, y + size + 2, label, fontsize=6.5, fontweight='bold', color=COLOR_CG,
            bbox=dict(boxstyle='square,pad=0.1', fc=COLOR_BG, ec='none'))

def draw_notes_block(ax, x, y, notes, title="GENERAL ENGINEERING NOTES:"):
    """Draws a standardized engineering notes box."""
    lh = 3.5
    w = 110.0
    h = 6.0 + len(notes) * lh
    ax.add_patch(patches.Rectangle((x, y - h), w, h, fill=True, facecolor='#F8FAFC',
                                   edgecolor=COLOR_LINE_THIN, linewidth=0.6))
    ax.text(x + 2, y - 4, title, fontsize=6.5, fontweight='bold', color=COLOR_LINE_HEAVY)
    for i, note in enumerate(notes):
        ax.text(x + 2, y - 8 - i * lh, f"{i+1}. {note}", fontsize=5.5, color=COLOR_LINE_MEDIUM)

print("Drafting helper module successfully initialized.")
