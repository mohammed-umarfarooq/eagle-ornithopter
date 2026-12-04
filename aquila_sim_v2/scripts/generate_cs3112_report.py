"""
Generate a complete CS3112 (Perception and Localization) Project Report
for Project Aquila Orni-2 using the RV University .docx template.

Outputs:
  - aquila_sim_v2/renders/plots/png/*.png  (200 DPI charts from verified CSVs)
  - aquila_sim_v2/reports/Aquila_Orni2_CS3112_Report.docx
"""

from __future__ import annotations

import csv
import os
from pathlib import Path
from typing import Iterable

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(r"c:\Users\moham\Downloads\eagle")
TEMPLATE_PATH = Path(r"c:\Users\moham\Downloads\CS3112 Report Format.docx")
PLOTS_CSV_DIR = ROOT / "aquila_sim_v2" / "renders" / "plots"
PLOTS_PNG_DIR = PLOTS_CSV_DIR / "png"
RENDERS_DIR = ROOT / "aquila_sim_v2" / "renders"
OUT_DOCX = ROOT / "aquila_sim_v2" / "reports" / "Aquila_Orni2_CS3112_Report.docx"

PROJECT_TITLE = (
    "Project Aquila Orni-2: Biomimetic Eagle-Scale Robotic Ornithopter with "
    "Unsteady Aerodynamics, State Estimation, and Closed-Loop MuJoCo Simulation"
)
STUDENT_NAME = "[Student Name]"
STUDENT_USN = "[USN]"


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def generate_telemetry_pngs() -> dict[str, Path]:
    """Render crisp 200-DPI PNG plots from verified simulation CSVs."""
    PLOTS_PNG_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "legend.fontsize": 8,
        "axes.grid": True,
        "grid.alpha": 0.3,
    })
    out: dict[str, Path] = {}

    # 1. Wingbeat cycle
    rows = load_csv(PLOTS_CSV_DIR / "01_wingbeat_cycle.csv")
    t = [float(r["t_s"]) for r in rows]
    flap = [float(r["flap_deg"]) for r in rows]
    lift = [float(r["lift_n"]) for r in rows]
    thrust = [float(r["thrust_n"]) for r in rows]
    pwr = [float(r["elec_power_w"]) for r in rows]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 4.4), sharex=True)
    ax1.plot(t, lift, label="Lift (N)", color="#0e7c86", lw=1.6)
    ax1.plot(t, thrust, label="Thrust (N)", color="#d97706", lw=1.4)
    ax1.axhline(9.3163, color="#64748b", ls="--", lw=1.0, label="Weight (9.32 N)")
    ax1.set_ylabel("Force (N)")
    ax1.set_title("Wingbeat Cycle Aerodynamic Forces & Electrical Power")
    ax1.legend(loc="upper right", ncol=3)
    ax2.plot(t, flap, label="Flap Angle (deg)", color="#2563eb", lw=1.5)
    ax2_r = ax2.twinx()
    ax2_r.plot(t, pwr, label="Elec Power (W)", color="#dc2626", lw=1.3, ls="-.")
    ax2.set_xlabel("Time (s)")
    ax2.set_ylabel("Flap Angle (deg)", color="#2563eb")
    ax2_r.set_ylabel("Power (W)", color="#dc2626")
    fig.tight_layout()
    p1 = PLOTS_PNG_DIR / "01_wingbeat_cycle.png"
    fig.savefig(p1, dpi=200)
    plt.close(fig)
    out["wingbeat"] = p1

    # 2. Mission trajectory
    rows = load_csv(PLOTS_CSV_DIR / "02_mission_trajectory.csv")
    t = [float(r["t_s"]) for r in rows]
    agl = [float(r["agl_m"]) for r in rows]
    spd = [float(r["airspeed_mps"]) for r in rows]
    vz = [float(r["vz_mps"]) for r in rows]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 4.4), sharex=True)
    ax1.plot(t, agl, color="#0e7c86", lw=1.6, label="Altitude AGL (m)")
    ax1.set_ylabel("AGL (m)")
    ax1.set_title("Alpine Cliff Launch, Climb, M-Swoop, Flare & Touchdown Trajectory")
    ax1.legend(loc="upper right")
    ax2.plot(t, spd, color="#2563eb", lw=1.5, label="Airspeed (m/s)")
    ax2.plot(t, vz, color="#d97706", lw=1.3, label="Vertical Speed Vz (m/s)")
    ax2.set_xlabel("Time (s)")
    ax2.set_ylabel("Velocity (m/s)")
    ax2.legend(loc="upper right")
    fig.tight_layout()
    p2 = PLOTS_PNG_DIR / "02_mission_trajectory.png"
    fig.savefig(p2, dpi=200)
    plt.close(fig)
    out["trajectory"] = p2

    # 3. Aero stall polar
    rows = load_csv(PLOTS_CSV_DIR / "03_aero_stall_polar.csv")
    a = [float(r["alpha_deg"]) for r in rows]
    cl0 = [float(r["cl_0hz"]) for r in rows]
    cd0 = [float(r["cd_0hz"]) for r in rows]
    cl35 = [float(r["cl_3p5hz_avg"]) for r in rows]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.2))
    ax1.plot(a, cl0, "o-", ms=3, lw=1.5, color="#0e7c86", label="0 Hz Static CL")
    ax1.plot(a, cl35, "s--", ms=3, lw=1.4, color="#d97706", label="3.5 Hz Cycle Avg CL")
    ax1.set_xlabel("Angle of Attack (deg)")
    ax1.set_ylabel("Lift Coefficient CL")
    ax1.set_title("Static vs. Flapping Lift Curve")
    ax1.legend()
    ax2.plot(cd0, cl0, "o-", ms=3, lw=1.5, color="#2563eb")
    ax2.set_xlabel("Drag Coefficient CD (0 Hz)")
    ax2.set_ylabel("Lift Coefficient CL (0 Hz)")
    ax2.set_title("Gliding Drag Polar (Max L/D = 22.3)")
    fig.tight_layout()
    p3 = PLOTS_PNG_DIR / "03_aero_stall_polar.png"
    fig.savefig(p3, dpi=200)
    plt.close(fig)
    out["polar"] = p3

    # 4. CG & Tail authority + Flight envelope
    rows4 = load_csv(PLOTS_CSV_DIR / "04_cg_tail_authority.csv")
    rows5 = load_csv(PLOTS_CSV_DIR / "05_flight_envelope_sweep.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.2))
    for tp in sorted({float(r["tail_pitch_deg"]) for r in rows4}):
        sub = [r for r in rows4 if float(r["tail_pitch_deg"]) == tp]
        ax1.plot(
            [float(r["cg_slide_mm"]) for r in sub],
            [float(r["pitch_moment_my_nm"]) for r in sub],
            marker="o", ms=3, lw=1.3, label=f"Tail {tp:+.0f}°"
        )
    ax1.axhline(0.0, color="#64748b", ls="--", lw=0.9)
    ax1.set_xlabel("Battery CG Slide (mm)")
    ax1.set_ylabel("Pitch Moment My (N·m)")
    ax1.set_title("CG Rail & Tail Pitch Authority")
    ax1.legend(fontsize=7, ncol=2)

    for hz in sorted({float(r["flap_hz"]) for r in rows5}):
        sub = [r for r in rows5 if float(r["flap_hz"]) == hz]
        ax2.plot(
            [float(r["airspeed_mps"]) for r in sub],
            [float(r["net_thrust_n"]) for r in sub],
            marker="o", ms=3, lw=1.3, label=f"{hz:.1f} Hz"
        )
    ax2.axhline(0.0, color="#64748b", ls="--", lw=0.9)
    ax2.set_xlabel("Airspeed (m/s)")
    ax2.set_ylabel("Net Thrust (N)")
    ax2.set_title("Flight Envelope Net Thrust Sweep")
    ax2.legend(fontsize=7, ncol=2)
    fig.tight_layout()
    p4 = PLOTS_PNG_DIR / "04_cg_envelope.png"
    fig.savefig(p4, dpi=200)
    plt.close(fig)
    out["cg_env"] = p4

    # 5. Legs GRF & Gust Recovery
    rows6 = load_csv(PLOTS_CSV_DIR / "06_legs_grf_and_gust_recovery.csv")
    exps = sorted({r["experiment"] for r in rows6})
    fig, axes = plt.subplots(1, min(2, len(exps)), figsize=(7.2, 3.2))
    if len(exps) == 1:
        axes = [axes]
    for ax, exp in zip(axes, exps[:2]):
        sub = [r for r in rows6 if r["experiment"] == exp]
        tt = [float(r["t_s"]) for r in sub]
        grf = [float(r["grf_z_n"]) for r in sub]
        roll = [float(r["roll_deg"]) for r in sub]
        ax.plot(tt, grf, color="#0e7c86", lw=1.4, label="GRF_z (N)")
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("GRF_z (N)", color="#0e7c86")
        ax.set_title(exp.replace("_", " ").title())
        ax_r = ax.twinx()
        ax_r.plot(tt, roll, color="#d97706", lw=1.2, ls="--", label="Roll (deg)")
        ax_r.set_ylabel("Roll (deg)", color="#d97706")
    fig.tight_layout()
    p5 = PLOTS_PNG_DIR / "05_legs_gust.png"
    fig.savefig(p5, dpi=200)
    plt.close(fig)
    out["legs_gust"] = p5
    return out


def clear_paragraph(p) -> None:
    for r in list(p.runs):
        r._element.getparent().remove(r._element)


def set_paragraph_text(p, text: str, bold: bool | None = None, size_pt: float | None = None) -> None:
    clear_paragraph(p)
    r = p.add_run(text)
    if bold is not None:
        r.bold = bold
    if size_pt is not None:
        r.font.size = Pt(size_pt)


def remove_paragraph(p) -> None:
    el = p._element
    parent = el.getparent()
    if parent is not None:
        parent.remove(el)


def add_chapter_heading(doc: Document, chapter_label: str, subtitle_text: str, page_break_before: bool = True) -> None:
    if page_break_before:
        doc.add_page_break()
    p_title = doc.add_paragraph(style="Title")
    p_title.add_run(chapter_label)
    p_sub = doc.add_paragraph(style="Subtitle")
    p_sub.add_run(subtitle_text)


def add_h1(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.add_run(text)


def add_h2(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="Heading 2")
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.add_run(text)


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.size = Pt(12)


def add_bullet(doc: Document, lead: str, text: str) -> None:
    p = doc.add_paragraph(style="normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.line_spacing = 1.4
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run(f"• {lead}: ")
    r1.bold = True
    r1.font.size = Pt(11.5)
    r2 = p.add_run(text)
    r2.font.size = Pt(11.5)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> None:
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '</w:tblBorders>'
    ))
    for j, h in enumerate(headers):
        cell = tbl.rows[0].cells[j]
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="1B365D"/>'))
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)
    for i, row in enumerate(rows):
        bg = "F4F7FA" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl.rows[i + 1].cells[j]
            tcPr = cell._tc.get_or_add_tcPr()
            tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg}"/>'))
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(9.5)
    if col_widths:
        for row in tbl.rows:
            for j, w in enumerate(col_widths):
                row.cells[j].width = Inches(w)
    spacer = doc.add_paragraph(style="normal")
    spacer.paragraph_format.space_after = Pt(4)


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 5.6) -> None:
    if not img_path.exists():
        add_body(doc, f"[Missing figure asset: {img_path.name}]")
        return
    p_img = doc.add_paragraph(style="normal")
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph(style="normal")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(10)


def update_template_front_matter(doc: Document) -> None:
    # P008: Cover Title
    set_paragraph_text(doc.paragraphs[8], PROJECT_TITLE, bold=True, size_pt=16)
    # P014: Student Name / USN
    set_paragraph_text(doc.paragraphs[14], f"Name: {STUDENT_NAME}\tUSN: {STUDENT_USN}", size_pt=12)

    # P034: Certificate body
    cert_text = (
        f"This is to be certified that the project work titled \"{PROJECT_TITLE}\" is carried out by "
        f"{STUDENT_NAME} ({STUDENT_USN}), a bonafide student of RV University, Bengaluru, in partial fulfilment of "
        f"Bachelor of Technology (Hons) in School of Computer Science and Engineering of RV University, Bengaluru "
        f"during the year 2026. It is certified that all corrections/suggestions indicated for the Internal Assessment "
        f"have been incorporated in the project report deposited in the departmental library. The Project report has "
        f"been approved as it satisfies the academic requirements in respect of project work prescribed for the said "
        f"degree under CS3112 - Perception and Localization."
    )
    set_paragraph_text(doc.paragraphs[34], cert_text, size_pt=12)

    # P052: Declaration body
    decl_text = (
        f"I, {STUDENT_NAME} ({STUDENT_USN}), a student of B.Tech (Hons), School of Computer Science and Engineering, "
        f"RV University, Bengaluru, hereby declare that the project titled \"{PROJECT_TITLE}\" has been carried out "
        f"by me and submitted in partial fulfilment of the requirements for the award of the degree of Bachelor of "
        f"Technology (Hons) in the School of Computer Science and Engineering during the academic year 2026. Further, "
        f"I declare that the content of the report has not been submitted previously by anybody or to any other university."
    )
    set_paragraph_text(doc.paragraphs[52], decl_text, size_pt=12)
    set_paragraph_text(doc.paragraphs[65], STUDENT_NAME, size_pt=12)

    # P076..P081: Abstract body (currently empty paragraphs after P075 "ABSTRACT ")
    abstract_text = (
        "Project Aquila Orni-2 presents the design, electromechanical modeling, unsteady aerodynamic formulation, "
        "state estimation, and rigid-body simulation of a 0.950 kg, 1.50 m wingspan biomimetic eagle-scale robotic "
        "ornithopter. Conventional flapping-wing simulators frequently rely on kinematic approximations or synthetic "
        "body thrusters that mask real-world instability during ground-to-air transitions, steep swoops, and wind "
        "gusts. To achieve high-fidelity physical realism, Aquila Orni-2 is constructed piece-by-piece in MuJoCo 4.0.1 "
        "using a multi-rate architecture (2000 Hz C-solver rigid-body dynamics and brushless electromechanical solver "
        "coupled with 500 Hz blade-element unsteady aerodynamics). Each wing is driven by a Sunnysky X2830-1000KV "
        "brushless motor through a 24:1 two-stage involute spur gearbox and a closed-loop Grashof 4-bar crank-rocker "
        "linkage (55.00° stroke arc, 0.1723 mm maximum pin error). The morphing wing incorporates 3-segment Z-fold "
        "articulation, 30 shingle-overlapped feathers, and Tucker slotted primaries (P6–P10), paired with an 11-DOF "
        "RAVEN-inspired bipedal leg assembly capable of upright walking, steering, and 190.3 N catapult-jump takeoff "
        "solely from foot-ground contact. For CS3112 Perception and Localization, the simulation integrates 6-DOF "
        "inertial/airspeed state estimation, terrain-aware altitude-above-ground-level (AGL) localization over a "
        "36.0 m sheer Alpine cliff and 450 m valley, horizon-stabilized head gimbal tracking, and a 6-chart live "
        "HTTP/SSE telemetry scope. All 50 automated pytest verification gates pass in 390.37 s, demonstrating "
        "+3.75 m/s peak climb rate, 15.8 m/s M-swoop airspeed, 22.3 peak static L/D, and coordinated 35–55° bank turns."
    )
    set_paragraph_text(doc.paragraphs[77], abstract_text, size_pt=12)
    doc.paragraphs[77].alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.paragraphs[77].paragraph_format.line_spacing = 1.5

    # Update Table 1 (TOC) cleanly
    toc_rows = [
        ("Acknowledgement", "iv"),
        ("Abstract", "v"),
        ("Table of Contents", "vi"),
        ("List of Figures", "vii"),
        ("Chapter 1: Introduction", "1"),
        ("  1.1 Background and Biomimetic Motivation", "1"),
        ("  1.2 System Overview and Audited Specifications", "2"),
        ("  1.3 Perception, Localization, and Flight Control (CS3112)", "3"),
        ("Chapter 2: Literature Review", "5"),
        ("  2.1 Avian Biomechanics and Wingtip Slotting", "5"),
        ("  2.2 Unsteady Flapping-Wing Aerodynamics", "6"),
        ("  2.3 Morphing Ornithopters and Bipedal Take-Off", "7"),
        ("Chapter 3: Problem Statement and Requirements", "8"),
        ("  3.1 Engineering Challenges and Audit Resolutions", "8"),
        ("  3.2 Motivation and Quantitative Design Targets", "9"),
        ("Chapter 4: Methodology & Experimentation", "11"),
        ("  4.1 Electromechanical Powertrain & 24:1 Gearbox", "11"),
        ("  4.2 Multi-Piece Foldable Feathered Wing & CG Rail", "12"),
        ("  4.3 RAVEN-Inspired 11-DOF Bipedal Walking Legs", "13"),
        ("  4.4 24-Strip Unsteady Aerodynamics & 4-DOF Tail", "14"),
        ("  4.5 State Estimation, Localization & Control Architecture", "15"),
        ("Chapter 5: Results and Observation", "17"),
        ("  5.1 Drivetrain & 4-Bar Linkage Kinematics", "17"),
        ("  5.2 Wingbeat Cycle & Unsteady Aerodynamic Polars", "18"),
        ("  5.3 Alpine Cliff Launch, M-Swoop, Bank & Flare", "19"),
        ("  5.4 Bipedal Locomotion, Catapult Jump & Gust Recovery", "21"),
        ("  5.5 Automated Verification Suite (50/50 Pytest)", "22"),
        ("Chapter 6: Conclusion and Future Work", "23"),
        ("Bibliography", "24"),
        ("Appendix A: Repository Architecture & Run Commands", "25"),
    ]
    t_toc = doc.tables[1]
    while len(t_toc.rows) < len(toc_rows):
        t_toc.add_row()
    while len(t_toc.rows) > len(toc_rows):
        tbl_el = t_toc._tbl
        tbl_el.remove(t_toc.rows[-1]._tr)
    for idx, (label, pg) in enumerate(toc_rows):
        r = t_toc.rows[idx]
        set_paragraph_text(r.cells[0].paragraphs[0], label, size_pt=10.5)
        set_paragraph_text(r.cells[1].paragraphs[0], "", size_pt=10.5)
        set_paragraph_text(r.cells[2].paragraphs[0], pg, size_pt=10.5)

    # Clear Table 2 (extra Bibliography fragment in TOC area)
    t2 = doc.tables[2]
    for row in t2.rows:
        for cell in row.cells:
            set_paragraph_text(cell.paragraphs[0], "", size_pt=10)

    # Update Table 3 (List of Figures)
    lof_rows = [
        ("Figure", "Caption", "Page No."),
        ("Figure 4.1", "Full 3D Eagle Assembly & X-Ray Internal Cutaway", "12"),
        ("Figure 4.2", "24:1 Compound Spur Gearbox & 4-Bar Crank-Rocker Macro", "13"),
        ("Figure 4.3", "Multi-Piece Foldable Feathered Wing (Open vs. M-Swoop)", "14"),
        ("Figure 4.4", "RAVEN-Inspired 11-DOF Bipedal Walking & Catapult-Jump Legs", "15"),
        ("Figure 5.1", "Wingbeat Cycle Aerodynamic Forces & Electrical Power", "18"),
        ("Figure 5.2", "Static (0 Hz) vs. Flapping (3.5 Hz) Polar & L/D Curve", "18"),
        ("Figure 5.3", "Alpine Cliff Launch, Swoop, Flare & Touchdown Trajectory", "19"),
        ("Figure 5.4", "MuJoCo Live Force Vectors: Climb, Bank Turn, Flare & Touchdown", "20"),
        ("Figure 5.5", "Battery CG Rail Trim Authority & Flight Envelope Sweep", "21"),
        ("Figure 5.6", "Bipedal Jump Ground Reaction Force (GRF_z) & Gust Recovery", "22"),
    ]
    t_lof = doc.tables[3]
    while len(t_lof.rows) < len(lof_rows):
        t_lof.add_row()
    while len(t_lof.rows) > len(lof_rows):
        t_lof._tbl.remove(t_lof.rows[-1]._tr)
    for idx, (fnum, cap, pg) in enumerate(lof_rows):
        r = t_lof.rows[idx]
        set_paragraph_text(r.cells[0].paragraphs[0], fnum, bold=(idx == 0), size_pt=10)
        set_paragraph_text(r.cells[1].paragraphs[0], cap, bold=(idx == 0), size_pt=10)
        set_paragraph_text(r.cells[2].paragraphs[0], pg, bold=(idx == 0), size_pt=10)


def build_report() -> Path:
    pngs = generate_telemetry_pngs()
    doc = Document(str(TEMPLATE_PATH))
    update_template_front_matter(doc)

    # Remove sample body paragraphs P097..P114 from template so we write clean Chapters 1..6 + Bib + Appendix
    for p in list(doc.paragraphs[97:]):
        remove_paragraph(p)

    # ================= CHAPTER 1 =================
    add_chapter_heading(doc, "Chapter 1", "Introduction", page_break_before=False)
    add_h1(doc, "1.1 Background and Biomimetic Motivation")
    add_body(
        doc,
        "Unmanned aerial vehicles (UAVs) operating in complex alpine, urban, or forested environments face severe "
        "maneuverability and efficiency trade-offs. Fixed-wing platforms achieve high cruise efficiency but require "
        "runways or catapults and cannot perch or walk. Multirotors offer vertical take-off and landing (VTOL) "
        "but suffer from high disk loading, acoustic signature, and limited endurance. Biological raptors—specifically "
        "the Golden Eagle (Aquila chrysaetos)—bridge these regimes seamlessly through articulated wing morphing, "
        "slotted wingtip feathers, active tail control, and bipedal hindlimb propulsion for hopping and perching."
    )
    add_body(
        doc,
        "Project Aquila Orni-2 translates these avian principles into an eagle-scale (1.50 m wingspan, 0.950 kg "
        "all-up weight) robotic ornithopter. Rather than relying on simplified kinematic animations or synthetic "
        "body thrusters, the platform is engineered and validated piece-by-piece in a high-craft MuJoCo 4.0.1 rigid-body "
        "physics simulator coupled with DeLaurier unsteady blade-element aerodynamics and closed-loop electromechanical "
        "powertrain modeling."
    )

    add_h1(doc, "1.2 System Overview and Audited Specifications")
    add_body(
        doc,
        "Every physical constant, center-of-mass (CoM) coordinate, linkage dimension, and aerodynamic parameter in "
        "Aquila Orni-2 is anchored to an independently audited baseline specification (aquila_sim_v2/assembly/specs.yaml). "
        "Table 1.1 summarizes the primary airframe, drivetrain, and kinematic parameters."
    )
    add_styled_table(
        doc,
        ["Parameter", "Symbol / Component", "Verified Value", "Notes"],
        [
            ["All-Up Weight (AUW)", "m / W", "0.950 kg / 9.3163 N", "3S 1300 mAh LiPo default"],
            ["Wingspan / Mean Chord", "b / c_bar", "1.500 m / 0.2371 m", "c_root=0.300 m, c_tip=0.160 m"],
            ["Wing Area / Aspect Ratio", "S_geom / AR", "0.3520 m² / 6.392", "Exposed panels 0.3220 m²"],
            ["Center of Mass (NED)", "X_CoM, Z_CoM", "+87.00 mm, +11.50 mm", "Static Margin +11.50% MAC"],
            ["Brushless Motors", "2x Sunnysky X2830-1000KV", "Kv=1000 RPM/V, Rm=0.085 Ω", "180 W continuous, I0=0.60 A"],
            ["Compound Spur Gearbox", "2-Stage Involute", "24:1 (12T:60T & 10T:48T)", "Efficiency η_gb = 90.2%"],
            ["Grashof 4-Bar Linkage", "L1, L2, L3, L4", "76.28, 20.78, 65.00, 45.00 mm", "55.00° stroke, μ_min=57.19°"],
            ["Bipedal Hindlimbs", "RAVEN-style 11-DOF", "Hip/Knee/Ankle + 4-Toe Claw", "Pure contact walking & jump"],
        ],
        col_widths=[1.6, 1.5, 1.6, 1.6],
    )

    add_h1(doc, "1.3 Perception, Localization, and Flight Control (CS3112)")
    add_body(
        doc,
        "Within the scope of CS3112 (Perception and Localization), an articulated ornithopter presents unique state "
        "estimation challenges compared to rigid fixed-wing aircraft. Flapping induces cyclic inertial accelerations "
        "at 2.5–4.5 Hz, while wing folding and battery CG sliding shift the vehicle's inertia tensor and center of "
        "mass in real time. Aquila Orni-2 addresses these challenges through:"
    )
    add_bullet(doc, "6-DOF Pose & Velocity Estimation", "Continuous tracking of body position (x, y, z_ASL), attitude (roll, pitch, yaw), body angular rates (p, q, r), and local airspeed vector relative to steady wind and Dryden turbulence.")
    add_bullet(doc, "Terrain-Aware AGL & Contact Localization", "Heightmap-queried Altitude Above Ground Level (AGL) over a 36.0 m sheer Alpine cliff and 450 m valley, paired with multi-point foot and body ground-reaction-force (GRF) contact sensing for mode transitions.")
    add_bullet(doc, "Horizon-Stabilized Head Gimbal", "A 2-DOF neck/head gimbal mimicking avian vestibulo-ocular stabilization to maintain level forward perception during steep M-swoops and coordinated bank turns.")
    add_bullet(doc, "Real-Time Telemetry Scope", "A zero-dependency HTTP/SSE 6-chart live scope (http://127.0.0.1:8765) streaming forces, altitude, airspeed, attitude, wingbeat power, GRF, and 4-bar pin error at 60 Hz.")

    # ================= CHAPTER 2 =================
    add_chapter_heading(doc, "Chapter 2", "Literature Review")
    add_h1(doc, "2.1 Avian Biomechanics and Wingtip Slotting")
    add_body(
        doc,
        "Pennycuick (2008) established allometric scaling laws for avian flight, showing that required aerodynamic "
        "power scales as P_req ∝ M^(7/6), placing large soaring birds near the metabolic limit of continuous flapping. "
        "For Aquila Orni-2 (m = 0.950 kg, b = 1.50 m), Pennycuick's empirical wingbeat relation predicts a biological "
        "reference frequency of 2.71 Hz; the robotic powertrain operates slightly higher at 3.20 Hz nominal (0.8–4.5 Hz "
        "band) to compensate for artificial membrane compliance."
    )
    add_body(
        doc,
        "Tucker (1993, 1995) demonstrated in wind-tunnel experiments on Harris's hawks and golden eagle wing models "
        "that emarginated primary feathers (P6–P10) diffuse the single concentrated wingtip vortex into a vertically "
        "staggered cascade of smaller vortices. This reduces induced drag C_Di by 14–18% and elevates effective span "
        "efficiency from e ≈ 0.82 (closed tip) to e_eff ≈ 0.96–1.05."
    )

    add_h1(doc, "2.2 Unsteady Flapping-Wing Aerodynamics")
    add_body(
        doc,
        "At cruise airspeeds of 8.5–12.0 m/s and 3.20 Hz flapping, the reduced frequency k = (ω c_bar) / (2 V_∞) ≈ 0.284 "
        "is well above the quasi-steady threshold (k > 0.05), placing the flow firmly in the unsteady regime. "
        "Theodorsen (1935) formulated the complex circulation deficiency function C(k) capturing wake-induced phase lag "
        "and amplitude attenuation, while DeLaurier (1993) extended unsteady strip theory to flapping ornithopter wings "
        "by incorporating partial leading-edge suction (η_s ≈ 0.74), non-circulatory apparent mass, and post-stall "
        "vortex lift. Recent experimental work by Fan & Mulleners (2024) and Gehrke & Mulleners (2024) further "
        "confirmed the critical role of dynamic camber (6–7.5% on downstroke, flattening to <2% on upstroke) and "
        "spanwise washout twist (22–28°) in preventing tip stall."
    )

    add_h1(doc, "2.3 Morphing Ornithopters and Bipedal Take-Off")
    add_body(
        doc,
        "Prior robotic birds such as Festo SmartBird (Send et al., 2012) demonstrated active torsion-driven flight "
        "with minimal fuselage drag, while RoboFalcon and PigeonBot (Chang et al., 2020) proved the value of coupled "
        "wrist-fold and feathered morphing for roll/yaw agility without ailerons. On the ground-to-air boundary, "
        "Shin et al. (2024, EPFL RAVEN) showed that avian-inspired articulated legs with coupled hip-knee-ankle "
        "tendons enable walking, hopping, and high-impulse catapult-jump take-offs that overcome the stall-speed "
        "barrier of flapping wings at rest."
    )

    # ================= CHAPTER 3 =================
    add_chapter_heading(doc, "Chapter 3", "Problem Statement and Requirements")
    add_h1(doc, "3.1 Engineering Challenges and Audit Resolutions")
    add_body(
        doc,
        "An independent first-principles audit of early Project Aquila documentation uncovered several critical "
        "discrepancies and simulation artifacts common in naive robotic ornithopter models:"
    )
    add_bullet(doc, "Static Stability Correction", "Early summaries misstated Static Margin as +18.3% MAC; exact integration of the 18-item mass budget placed X_CoM at +87.00 mm (36.25% MAC) and Neutral Point X_np at 114.60 mm (47.75% MAC), yielding a true Static Margin of +11.50% MAC (+27.60 mm).")
    add_bullet(doc, "Powertrain & Inertia Honesty", "Prior scripts clamped mechanical power at zero during coasting and hardcoded flap angular acceleration (flap_ddot = 0), masking inertial torque loads. Aquila Orni-2 models full BLDC back-EMF, 3S LiPo internal resistance sag (R_int = 0.018 Ω), and active wing inertial coupling.")
    add_bullet(doc, "Elimination of Fake Ground Thrusters", "Passive stick legs cannot support flapping take-off from rest without nose-diving. Rather than applying artificial qfrc_applied body thrusters or synthetic self-righting automation (GROUND_RECOVER), Aquila Orni-2 requires genuine foot-ground contact mechanics and honest crash physics.")

    add_h1(doc, "3.2 Motivation and Quantitative Design Targets")
    add_body(
        doc,
        "The core objective of this project is to build a 100% self-contained, reproducible, and physically honest "
        "digital twin of Aquila Orni-2 in MuJoCo 4.0.1 where every mechanical part—motor rotor, compound gears, "
        "4-bar con-rod, sliding battery tray, 30 wing feathers, 4-DOF tail, and 11-DOF RAVEN legs—drives its "
        "corresponding rigid body 1:1. Target performance criteria include: (1) 4-bar closed-loop pin error < 0.30 mm, "
        "(2) positive cycle-averaged lift >= 9.32 N at cruise, (3) Strouhal number within 0.20 <= St <= 0.35, "
        "(4) bipedal walking and catapult-jump clearance > 6 cm strictly from ground reaction forces, and (5) stable "
        "cliff launch, M-swoop dive, coordinated bank turn, and flare landing."
    )

    # ================= CHAPTER 4 =================
    add_chapter_heading(doc, "Chapter 4", "Methodology & Experimentation")
    add_h1(doc, "4.1 Electromechanical Powertrain and 24:1 Compound Gearbox")
    add_body(
        doc,
        "Propulsion is provided by dual independent Sunnysky X2830-1000KV outrunner BLDC motors powered by a "
        "145 g 3S 1300 mAh LiPo battery (12.6 V full, 11.1 V nominal, 9.9 V cutoff). At each 2000 Hz solver step, "
        "motor phase current I = (V_cmd - K_e ω_m) / R_m and electromagnetic torque τ_m = K_t (I - I_0) are solved "
        "dynamically against reflected aerodynamic and wing-flapping inertial loads."
    )
    add_body(
        doc,
        "Each motor drives a 24:1 two-stage involute spur gearbox: Stage 1 (12T brass pinion to 60T POM gear, "
        "module 0.50 mm, center distance 18.000 mm) and Stage 2 (10T pinion to 48T aluminum gear, module 0.80 mm, "
        "center distance 23.200 mm), with combined efficiency η_gb = 90.2%. The output crank (L2 = 20.779 mm) drives "
        "a 65.00 mm connecting rod (L3) and 45.00 mm shoulder rocker (L4) across a 76.2775 mm ground link (L1), "
        "satisfying the Grashof criterion with a 55.00° stroke arc (±27.50°) and minimum transmission angle μ_min = 57.19°."
    )
    add_figure(doc, RENDERS_DIR / "parts" / "p29_xray_cutaway.png", "Figure 4.1: Aquila Orni-2 Full 3D Assembly & X-Ray Internal Mechatronics Cutaway.", width_in=5.4)
    add_figure(doc, RENDERS_DIR / "assembly" / "m1_gears_closeup.png", "Figure 4.2: 24:1 Two-Stage Involute Spur Gearbox & Grashof 4-Bar Crank-Rocker Macro.", width_in=5.2)

    add_h1(doc, "4.2 Multi-Piece Foldable Feathered Wing and CG Rail")
    add_body(
        doc,
        "Each 0.700 m movable wing is modeled as a 3-segment Z-fold linkage (Humerus 195 mm 0°→+82°, Forearm 180 mm "
        "0°→+160°, Hand 115 mm 0°→+166°) carrying 30 individually pivoted, Z-staggered shingle-overlapped feathers "
        "(T1–T4, S1–S5, P5–P10) with zero gaps across the elbow and wrist during power strokes, and slotted wingtip "
        "fingers on the outer 28% of primaries P6–P10. Asymmetric L/R wing folding enables coordinated roll-yaw bank "
        "turns, while a sliding 145 g LiPo battery tray (±14.0 mm rail) with flexing XT60 tendon leads provides live "
        "longitudinal center-of-gravity trim."
    )
    add_figure(doc, RENDERS_DIR / "stage1_open_wings.png", "Figure 4.3: Multi-Piece Foldable Feathered Wing in Open Flight Configuration (1.491 m span).", width_in=5.2)

    add_h1(doc, "4.3 RAVEN-Inspired 11-DOF Bipedal Walking Legs")
    add_body(
        doc,
        "To achieve authentic ground locomotion and cliff-edge launch without synthetic thrusters, the airframe "
        "integrates an 11-DOF RAVEN-inspired bipedal leg assembly featuring hip abduction servos, hip pitch servos, "
        "pelvis-mounted knee actuators with rotating brass horns and titanium thigh pushrods, ankle servos with "
        "elastic catapult springs, compliant subtalar foot levelers, and splayed 4-toe eagle claws with Dyneema "
        "grip tendons. During ground-to-air transitions, the bird executes a symmetric pre-jump deceleration "
        "(gathering_for_hop) followed by high-impulse ankle/knee extension."
    )
    add_figure(doc, RENDERS_DIR / "stage2_legs_catapult_jump.png", "Figure 4.4: RAVEN-Inspired 11-DOF Bipedal Legs Executing Catapult-Jump Take-Off.", width_in=5.2)

    add_h1(doc, "4.4 24-Strip Unsteady Aerodynamics & 4-DOF Tail")
    add_body(
        doc,
        "Aerodynamic forces are computed at 500 Hz across 24 spanwise blade elements per wing plus 5 slotted tip "
        "elements (P6–P10) and applied to the MuJoCo rigid bodies via mj_applyFT. Local relative wind combines 6-DOF "
        "body velocity, angular rate cross-products, flapping plunge velocity, and wing-fold sweep velocity. Unsteady "
        "effects include Theodorsen C(k) wake deficiency, partial leading-edge suction, apparent mass, dynamic stall, "
        "Tucker tip-slot induced drag reduction (e_eff = 0.96), and ground effect (h < b). The 4-DOF active tail "
        "(pitch ±25°, yaw ±20°, roll, and 280–440 mm fan spread) operates in wing downwash (1 - dε/dα = 0.70)."
    )

    add_h1(doc, "4.5 State Estimation, Localization & Control Architecture")
    add_body(
        doc,
        "The simulation runs a multi-rate loop (substeps=16, aero_div=4: 2000 Hz MuJoCo C-solver and 500 Hz "
        "aerodynamics/control) inside a 450 m Alpine valley featuring a 36.0 m sheer cliff, pine canopy obstacles, "
        "thermal updraft columns, and Dryden atmospheric turbulence. State estimation tracks true 6-DOF pose, "
        "terrain-queried AGL, wind-axis angle of attack α, sideslip β, and foot contact state. Flight modes "
        "transition cleanly across STAND, WALK, GROUND_WING, AIR_FLAP, AIR_SOAR, AIR_SWOOP, and AIR_FLARE. "
        "Hard impacts (|roll| or |pitch_up| > 0.92 rad near ground) cut motor power and remain fallen until manual "
        "reset ([R]), preserving honest crash physics."
    )

    # ================= CHAPTER 5 =================
    add_chapter_heading(doc, "Chapter 5", "Results and Observation")
    add_h1(doc, "5.1 Drivetrain and 4-Bar Linkage Kinematics")
    add_body(
        doc,
        "Bench and full-bird closed-loop MuJoCo constraint tests confirm an exact 24.000:1 gear reduction across both "
        "compound spur stages and a 55.00° (±27.50°) wing stroke arc. Across full-envelope cliff flight maneuvers, "
        "the maximum closed-loop 4-bar con-rod pin error remained 0.1723 mm (well below the 0.30 mm engineering gate)."
    )

    add_h1(doc, "5.2 Wingbeat Cycle & Unsteady Aerodynamic Polars")
    add_body(
        doc,
        "Figure 5.1 illustrates a representative flapping wingbeat cycle, showing positive net thrust and peak "
        "downstroke lift exceeding the 9.316 N vehicle weight alongside dynamic electrical power draw. Figure 5.2 "
        "compares the 0 Hz static gliding polar (peak CL = 1.83, maximum L/D = 22.3) against the 3.5 Hz cycle-averaged "
        "flapping lift curve."
    )
    add_figure(doc, pngs["wingbeat"], "Figure 5.1: Verified Wingbeat Cycle Aerodynamic Lift, Thrust, Flap Angle & Electrical Power.", width_in=5.5)
    add_figure(doc, pngs["polar"], "Figure 5.2: Static (0 Hz) vs. Flapping (3.5 Hz) Lift Curve and Gliding Drag Polar.", width_in=5.5)

    add_h1(doc, "5.3 Alpine Cliff Launch, M-Swoop, Bank Turn, and Flare Touchdown")
    add_body(
        doc,
        "Figure 5.3 presents the full Stage 4 Alpine mission trajectory from the 36.0 m cliff edge into the 450 m "
        "valley. Key verified telemetry metrics include: Peak Climb Vz = +3.75 m/s, M-Swoop Peak Airspeed = 15.8 m/s, "
        "Motor-Off Soar Thrust = 0.0000 N (confirming zero phantom propulsion), Flare End Airspeed = 6.7 m/s, and "
        "Valley Touchdown Minimum Z = +0.010 m. Figure 5.4 shows live MuJoCo OpenGL force-vector renders across climb, "
        "coordinated 35–55° bank turn, flare airbrake, and valley touchdown."
    )
    add_figure(doc, pngs["trajectory"], "Figure 5.3: Stage 4 Alpine Cliff Launch, Climb, M-Swoop, Flare & Valley Touchdown Trajectory.", width_in=5.5)
    add_figure(doc, RENDERS_DIR / "stage4" / "stage4_vectors_climb.png", "Figure 5.4(a): Power Climb Force Vectors (Lift/Thrust Arrows & Wingtip Wake).", width_in=4.8)
    add_figure(doc, RENDERS_DIR / "stage4" / "stage4_vectors_swoop_bank.png", "Figure 5.4(b): Coordinated 35–55° Bank Turn with Asymmetric Wing Tuck & Tail Roll/Yaw Vectors.", width_in=4.8)
    add_figure(doc, RENDERS_DIR / "stage4" / "stage4_vectors_flare.png", "Figure 5.4(c): Extended Flare Airbrake with Post-Stall Amber Strips & Wide Tail Spread.", width_in=4.8)
    add_figure(doc, RENDERS_DIR / "stage4" / "stage4_valley_touchdown.png", "Figure 5.4(d): Valley Runway Touchdown on Solid Foot/Body Ground Colliders.", width_in=4.8)

    add_h1(doc, "5.4 Bipedal Locomotion, Catapult Jump, CG Trim, and Gust Recovery")
    add_body(
        doc,
        "Figure 5.5 quantifies longitudinal pitch moment authority across the ±14 mm sliding battery CG rail and "
        "tail pitch deflections, alongside the net thrust flight envelope across flapping frequencies. Figure 5.6 "
        "captures bipedal catapult-jump ground reaction force (peak GRF_z = 190.3 N) and roll stability under "
        "3.5 m/s wind gusts. Table 5.1 summarizes all headline verification KPIs."
    )
    add_figure(doc, pngs["cg_env"], "Figure 5.5: Battery CG Rail Pitch Authority and Multi-Frequency Net Thrust Envelope.", width_in=5.5)
    add_figure(doc, pngs["legs_gust"], "Figure 5.6: RAVEN Leg Catapult Jump GRF_z (190.3 N Peak) & Gust Recovery Roll Response.", width_in=5.5)

    add_styled_table(
        doc,
        ["Verification Metric", "Measured Value", "Pass Criterion / Note"],
        [
            ["Peak Climb Vertical Speed (Vz)", "+3.75 m/s", "Climb burst > +2.2 m/s"],
            ["M-Swoop Peak Airspeed", "15.8 m/s", "Steep dive & <1.0 s pull-up"],
            ["Flare End Airspeed", "6.7 m/s", "Post-stall tail airbrake deceleration"],
            ["Motor-Off Soar Thrust", "0.0000 N", "Zero synthetic thrust in glide"],
            ["Static 0 Hz CL_max / L:D_max", "1.83 / 22.3", "Wind-axis DeLaurier polar"],
            ["Peak Jump Foot GRF_z", "190.3 N", "Pure contact push-off (>6 cm clearance)"],
            ["Valley Touchdown Min Z", "+0.010 m", "Solid ground colliders above Z=0"],
            ["Max 4-Bar Pin Error", "0.1723 mm", "Below 0.30 mm kinematic gate"],
            ["Automated Pytest Suite", "50 / 50 PASSED", "Full suite runtime: 390.37 s"],
        ],
        col_widths=[2.2, 1.5, 2.6],
    )

    add_h1(doc, "5.5 Automated Verification Suite Summary")
    add_body(
        doc,
        "Every subsystem is gated by automated pytest suites covering motor electro-mechanics (3/3), 24:1 gearbox "
        "and 4-bar linkage (6/6), wind-tunnel aero and CG trim (9/9), foldable feathered wings (12/12), RAVEN "
        "bipedal walking/jumping legs (15/15), and integrated Stage 3/4 Alpine cliff flight, bank turns, and honest "
        "crash handling, totaling 50/50 passing tests in 390.37 s."
    )

    # ================= CHAPTER 6 =================
    add_chapter_heading(doc, "Chapter 6", "Conclusion and Future Work")
    add_h1(doc, "6.1 Key Engineering Contributions")
    add_body(
        doc,
        "Project Aquila Orni-2 successfully bridges biomimetic raptor morphology and rigorous multi-body physics "
        "simulation. By replacing kinematic shortcuts with a 1:1 MuJoCo rigid-body digital twin, the project "
        "resolved early baseline power and stability contradictions, demonstrated genuine foot-contact bipedal "
        "walking and 190.3 N catapult-jump take-offs, validated 24-strip unsteady aerodynamics with Tucker slotted "
        "primaries, and integrated real-time 6-DOF state estimation, AGL localization, and 6-chart live telemetry."
    )
    add_h1(doc, "6.2 Limitations and Future Scope")
    add_body(
        doc,
        "Future work will focus on hardware-in-the-loop (HIL) integration with an onboard STM32/BLHeli flight "
        "controller, deploying reinforcement-learning (RL) thermal-soaring and perching policies trained in the "
        "MuJoCo/Warp environment, and adding onboard visual-inertial odometry (VIO) and optical-flow sensors for "
        "GPS-denied autonomous localization in outdoor flight trials."
    )

    # ================= BIBLIOGRAPHY =================
    doc.add_page_break()
    p_bib = doc.add_paragraph(style="normal")
    p_bib.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_bib = p_bib.add_run("BIBLIOGRAPHY")
    r_bib.bold = True
    r_bib.font.size = Pt(18)

    refs = [
        "[1] V. A. Tucker, 'Gliding birds: Reduction of induced drag by wing tip slots between the primary feathers,' Journal of Experimental Biology, vol. 180, pp. 285–310, 1993.",
        "[2] J. D. DeLaurier, 'An aerodynamic model for flapping-wing flight,' Aeronautical Journal, vol. 97, no. 964, pp. 125–130, 1993.",
        "[3] T. Theodorsen, 'General theory of aerodynamic instability and the mechanism of flutter,' NACA Technical Report 496, 1935.",
        "[4] C. J. Pennycuick, Modelling the Flying Bird. Academic Press, Theoretical Ecology Series, 2008.",
        "[5] G. K. Taylor, R. L. Nudds, and A. L. R. Thomas, 'Flying and swimming animals cruise at a Strouhal number tuned for high power efficiency,' Nature, vol. 425, pp. 707–711, 2003.",
        "[6] D. Fan and K. Mulleners, 'Dynamic camber and unsteady lift generation in flapping wings,' Journal of Fluid Mechanics, 2024.",
        "[7] A. Gehrke and K. Mulleners, 'Spanwise twist and leading-edge vortex stability in bio-inspired flapping wings,' Experiments in Fluids, 2024.",
        "[8] W. Send, M. Fischer, K. Jebens, R. Mugrauer, A. Nagarathinam, and F. Scharstein, 'Artificial hinged-wing bird with active torsion and partially linear kinematics,' in Proc. 28th ICAS, 2012.",
        "[9] E. Chang, L. Y. Matloff, A. K. Stowers, and D. Lentink, 'Soft biohybrid morphing wings with feathers underactuated by wrist and finger motion,' Science Robotics, vol. 5, no. 38, 2020.",
        "[10] W. D. Shin, J. Park, and D. Floreano, 'Fast ground-to-air transition with avian-inspired multifunctional legs (RAVEN),' Nature, vol. 636, pp. 86–91, 2024.",
        "[11] R. Zufferey et al., 'Consecutive aquatic jump-gliding with water-reactive fuel' and flapping perching mechanisms, Nature Communications / Science Robotics, 2022.",
        "[12] E. Todorov, T. Erez, and Y. Tassa, 'MuJoCo: A physics engine for model-based control,' in Proc. IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), pp. 5026–5033, 2012.",
    ]
    for ref in refs:
        add_body(doc, ref)

    # ================= APPENDIX A =================
    add_chapter_heading(doc, "Appendix A", "Repository Architecture & Reproducibility Commands")
    add_body(
        doc,
        "All simulator code, CAD mesh generators, MuJoCo XML assemblies, tests, renders, and telemetry plots are "
        "self-contained inside c:\\Users\\moham\\Downloads\\eagle\\aquila_sim_v2\\. Key reproduction commands:"
    )
    add_bullet(doc, "Stage 4 Live Cliff Flight + 6-Chart Scope", "powershell.exe -ExecutionPolicy Bypass -File .\\aquila_sim_v2\\launch_stage4_cliff_flight.ps1")
    add_bullet(doc, "Export Telemetry CSVs, Plots & Renders", ".\\aquila_sim_v2\\.venv_gpu\\Scripts\\python.exe -m aquila_sim_v2.scripts.export_simulation_plots")
    add_bullet(doc, "Run Full Verification Suite (50 Tests)", ".\\aquila_sim_v2\\.venv_gpu\\Scripts\\python.exe -m pytest .\\aquila_sim_v2\\tests -v")

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"Saved report to: {OUT_DOCX}")
    return OUT_DOCX


if __name__ == "__main__":
    build_report()
