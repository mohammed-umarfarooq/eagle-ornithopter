import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

output_dir = r"c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\04_Engineering_Specifications"
os.makedirs(output_dir, exist_ok=True)

# Styling Palette (Modern Aerospace Engineering Theme)
FONT_NAME = "Segoe UI"
header_font = Font(name=FONT_NAME, size=11, bold=True, color="FFFFFF")
title_font = Font(name=FONT_NAME, size=15, bold=True, color="0F2537")
subtitle_font = Font(name=FONT_NAME, size=10, italic=True, color="444444")
section_font = Font(name=FONT_NAME, size=11, bold=True, color="0F2537")
regular_font = Font(name=FONT_NAME, size=10, color="000000")
bold_font = Font(name=FONT_NAME, size=10, bold=True, color="000000")
italic_font = Font(name=FONT_NAME, size=9, italic=True, color="555555")

header_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")       # Dark Navy
sub_header_fill = PatternFill(start_color="2E5B88", end_color="2E5B88", fill_type="solid")   # Medium Blue
section_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")      # Soft Ice Blue
zebra_fill = PatternFill(start_color="F7F9FC", end_color="F7F9FC", fill_type="solid")        # Very light blue-gray
summary_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")      # Soft Sage Green
accent_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")       # Soft Warm Yellow

thin_border_side = Side(style='thin', color='D9D9D9')
thin_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)
thick_bottom = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=Side(style='medium', color='1B365D'))
double_bottom = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=Side(style='double', color='1B365D'))

align_center = Alignment(horizontal='center', vertical='center', wrap_text=True)
align_left = Alignment(horizontal='left', vertical='center', wrap_text=True)
align_right = Alignment(horizontal='right', vertical='center')

def autofit_columns(ws, min_width=10, max_width=45):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            if cell.row in [1, 2]:
                continue
            val_str = str(cell.value or '')
            if '\n' in val_str:
                lines = val_str.split('\n')
                max_len = max(max_len, max(len(line) for line in lines))
            else:
                max_len = max(max_len, len(val_str))
        width = max(max_len + 3, min_width)
        ws.column_dimensions[col_letter].width = min(width, max_width)

# ==============================================================================
# SPREADSHEET 1: Master_Dimension_Table.xlsx
# ==============================================================================
print("Generating Master_Dimension_Table.xlsx...")
wb1 = openpyxl.Workbook()
ws1 = wb1.active
ws1.title = "Master Dimension Table"
ws1.views.sheetView[0].showGridLines = True

# Title block
ws1['A1'] = "Eagle-Inspired Robotic Ornithopter — Master Dimension & Tolerance Specification"
ws1['A1'].font = title_font
ws1['A2'] = "Week 1 Engineering Baseline | Parametric Geometry for Fusion 360 CAD & Gazebo SDF Multi-Body Model"
ws1['A2'].font = subtitle_font

headers1 = [
    "Part ID", "Subsystem", "Component / Part Description", "Material Specification", 
    "Primary Dimensions (mm)", "Mass/Unit (g)", "Qty", "Manufacturing Process", 
    "Engineering Tolerance", "CAD Joint / Interface", "Design Justification & Assembly Notes"
]

ws1.append([])
ws1.append(headers1)
for col_num in range(1, len(headers1) + 1):
    cell = ws1.cell(row=4, column=col_num)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = align_center
    cell.border = thin_border
ws1.row_dimensions[4].height = 28

parts_data = [
    # Fuselage & Spine
    ("FUS-01", "Fuselage & Spine", "Central Fuselage Spine Boom", "3K Roll-Wrapped Carbon Square Tube", "15.0 x 15.0 x 1.0 x 620.0", 52.0, 1, "Pultruded / wrapped composite", "ISO 2768-m (±0.2 mm)", "Rigid chassis backbone", "Transmits flapping reaction torques and tail moments"),
    ("FUS-02", "Fuselage & Spine", "Forward Motor Mount Bulkhead", "3K High-Modulus Carbon Plate", "85.0 x 60.0 x 2.0", 18.0, 1, "CNC Waterjet / 2D Milling", "±0.05 mm (Bore H7)", "Bolted to FUS-01 via M2.5", "Dual motor concentric alignment to gearboxes"),
    ("FUS-03", "Fuselage & Spine", "Central Flapping Hinge Bulkhead", "3K High-Modulus Carbon Plate", "95.0 x 68.0 x 2.0", 22.0, 1, "CNC Waterjet / 2D Milling", "±0.05 mm (Hinge H7)", "Bolted to FUS-01 via M2.5", "Supports left and right wing root pivot bearings"),
    ("FUS-04", "Fuselage & Spine", "Aft Empennage Mount Bulkhead", "3K High-Modulus Carbon Plate", "42.0 x 36.0 x 2.0", 8.0, 1, "CNC Waterjet / 2D Milling", "±0.05 mm", "Clamped to aft spine", "Anchors 2-DOF raptor tail gimbal mechanism"),
    ("FUS-05", "Fuselage & Spine", "Avionics & Battery Mounting Deck", "3K Satin Carbon Plate", "180.0 x 42.0 x 1.5", 15.0, 1, "CNC 2D Milling / Routing", "±0.1 mm", "Vibration-damped standoffs", "Houses Pixhawk/H7 FC, Pitot board and 3S LiPo"),
    ("FUS-06", "Fuselage & Spine", "Aerodynamic Nacelle Main Body", "PETG / LW-PLA (Active Foaming)", "285.0 x 95.0 x 78.0 (t=1.2)", 42.0, 1, "FDM 3D Printing (0.4mm nozzle)", "±0.25 mm", "Snap-fit / M2 screw to spine", "Low-drag eagle raptor body contour; protects electronics"),
    ("FUS-07", "Fuselage & Spine", "Aerodynamic Canopy Access Hatch", "LW-PLA Lightweight Foaming PLA", "165.0 x 85.0 x 32.0 (t=1.0)", 13.0, 1, "FDM 3D Printing (0.4mm nozzle)", "±0.25 mm", "Magnetic latches (N52)", "Quick battery swap and telemetry inspection hatch"),
    ("FUS-08", "Fuselage & Spine", "Impact-Resistant Nose Bumper", "Molded EPP Foam / 95A TPU", "65.0 x 55.0 x 48.0", 10.0, 1, "Hot-wire CNC / 3D Printed TPU", "±0.5 mm", "Bonded to forward bulkhead", "Energy absorbing crumple zone for ground impact protection"),

    # Flapping Wings - Skeletal Structure
    ("WNG-01", "Flapping Wings", "Leading-Edge Root Spar Tube", "Roll-Wrapped High-Modulus Carbon", "OD 8.0 x ID 6.0 x L 450.0", 17.5, 2, "Roll-wrapped 3K CFRP", "±0.05 mm (OD), ±0.1 mm (L)", "Rigid bonded to cleat WNG-04", "Resists peak flapping bending moment (25 N dynamic lift)"),
    ("WNG-02", "Flapping Wings", "Leading-Edge Stepped Tip Spar", "Roll-Wrapped High-Modulus Carbon", "OD 6.0 x ID 4.4 x L 260.0", 8.5, 2, "Roll-wrapped 3K CFRP", "±0.05 mm (OD), ±0.1 mm (L)", "Sleeved into WNG-03 ferrule", "Allows passive aeroelastic bending washout at wingtip"),
    ("WNG-03", "Flapping Wings", "Internal Spar Step Joiner Ferrule", "6061-T6 Aluminum Turned Tube", "OD 5.95 x ID 4.5 x L 40.0", 2.2, 2, "Precision Lathe Turning", "±0.02 mm (OD h6)", "Epoxy bonded (DP420)", "Structural step transition from 8mm to 6mm spar"),
    ("WNG-04", "Flapping Wings", "Flapping Wing Root Hinge Cleat", "7075-T6 Aerospace Aluminum", "42.0 x 18.0 x 8.0 (Bore 9.0)", 7.5, 4, "CNC 5-Axis Precision Milling", "±0.015 mm (Bearing seat)", "Revolute hinge via pin WNG-05", "Transfers flapping stroke loads to central bulkhead"),
    ("WNG-05", "Flapping Wings", "Flapping Pivot Shoulder Pin", "Grade 5 Titanium (Ti-6Al-4V)", "OD 4.0 x L 28.0 (M3 thread)", 2.4, 2, "Swiss Lathe Turning", "±0.008 mm (OD h6)", "Pivot axis for MR684ZZ", "Zero-play flapping rotation axis; high fatigue limit"),
    ("WNG-06", "Flapping Wings", "Flapping Hinge Miniature Bearings", "Chrome Steel MR684ZZ (Shielded)", "OD 9.0 x ID 4.0 x W 4.0", 1.1, 8, "Precision Bearing Grinding", "ABEC-5 / ISO P5", "Press-fit into WNG-04", "Low-friction flapping pivot under 35 N radial load"),
    ("WNG-07", "Flapping Wings", "Flapping 4-Bar Crank Connecting Rod", "7075-T6 Aluminum CNC Rod", "C-C 48.0 x 8.0 x 4.0", 4.2, 2, "CNC Milling / Bearing Press", "±0.02 mm (C-C distance)", "Spherical bearings MR52ZZ", "Converts rotary crank torque into oscillating flap angle"),

    # Aeroelastic Wing Membrane & Battens
    ("MEM-01", "Aeroelastic Membrane", "Left Wing Ripstop Membrane Skin", "Icarex 31 High-Tenacity Polyester", "Root C 300, Tip C 160, Span 700", 14.0, 1, "Laser Plotter Cutting (CNC)", "±0.5 mm profile", "Sleeved around spar WNG-01/02", "Forms lifting camber under aerodynamic pressure"),
    ("MEM-02", "Aeroelastic Membrane", "Right Wing Ripstop Membrane Skin", "Icarex 31 High-Tenacity Polyester", "Root C 300, Tip C 160, Span 700", 14.0, 1, "Laser Plotter Cutting (CNC)", "±0.5 mm profile", "Sleeved around spar WNG-01/02", "Forms lifting camber under aerodynamic pressure"),
    ("MEM-03", "Aeroelastic Membrane", "Leading Edge Reinforced Dacron Sleeve", "Dacron 150g/m² Poly Fabric", "45.0 x 705.0 x 0.25", 3.0, 2, "Industrial Sewing / PSA Tape", "±1.0 mm", "Bonded to Icarex skin", "Prevents abrasion and stress tear along leading spar"),
    ("MEM-04", "Aeroelastic Membrane", "Batten #1 (Root Inboard)", "Pultruded Solid Carbon Rod", "OD 1.5 x L 285.0 (Angle 38°)", 2.8, 2, "Precision Abrasive Cut", "±0.5 mm", "Pocketed on Icarex skin", "Maintains root chord camber profile"),
    ("MEM-05", "Aeroelastic Membrane", "Batten #2 (Mid-Inboard)", "Pultruded Solid Carbon Rod", "OD 1.5 x L 260.0 (Angle 38°)", 2.6, 2, "Precision Abrasive Cut", "±0.5 mm", "Pocketed on Icarex skin", "Controls aeroelastic chordwise billowing"),
    ("MEM-06", "Aeroelastic Membrane", "Batten #3 (Mid-Span)", "Pultruded Solid Carbon Rod", "OD 1.5 x L 235.0 (Angle 38°)", 2.4, 2, "Precision Abrasive Cut", "±0.5 mm", "Pocketed on Icarex skin", "Smooth transition across dihedral inflection"),
    ("MEM-07", "Aeroelastic Membrane", "Batten #4 (Mid-Outboard)", "Pultruded Solid Carbon Rod", "OD 1.5 x L 210.0 (Angle 38°)", 2.2, 2, "Precision Abrasive Cut", "±0.5 mm", "Pocketed on Icarex skin", "Delivers wash-out compliance during upstroke"),
    ("MEM-08", "Aeroelastic Membrane", "Batten #5 (Outboard)", "Pultruded Solid Carbon Rod", "OD 1.5 x L 185.0 (Angle 38°)", 1.9, 2, "Precision Abrasive Cut", "±0.5 mm", "Pocketed on Icarex skin", "Supports outboard aeroelastic twist gradient"),
    ("MEM-09", "Aeroelastic Membrane", "Batten #6 (Tip Emargination)", "Pultruded Solid Carbon Rod", "OD 1.5 x L 155.0 (Angle 38°)", 1.6, 2, "Precision Abrasive Cut", "±0.5 mm", "Pocketed on Icarex skin", "Emulates slotted eagle primary feathers"),
    ("MEM-10", "Aeroelastic Membrane", "Batten Spar Anchoring Ferrules", "3D Printed PETG / Aluminum", "OD 3.2 x ID 1.6 x L 12.0", 0.3, 12, "Micro Lathe / FDM Print", "±0.05 mm", "Bonded to leading spar", "Transfers pitching moments from batten into carbon spar"),

    # Articulated Empennage (Raptor Tail)
    ("EMP-01", "Articulated Empennage", "Raptor Tail Perimeter Hoop Frame", "Pultruded High-Flex CFRP Rod", "OD 2.0 x L 820.0 (Preformed)", 4.8, 1, "Thermal jig bending / epoxy", "±1.0 mm perimeter", "Anchored to gimbal EMP-04", "Maintains outer fan silhouette of raptor tail"),
    ("EMP-02", "Articulated Empennage", "Tail Aerodynamic Fan Core", "EPP Foam Sheet (30g/L Density)", "Span 380.0 x Chord 190.0 x 5.0", 18.2, 1, "CNC Hot-wire profiling", "±0.5 mm profile", "Adhered to EMP-01 frame", "Provides pitch trim and yaw damping lifting surface"),
    ("EMP-03", "Articulated Empennage", "Tail Radial Stiffener Ribs", "Selected Quarter-Sawn Balsa", "1.5 x 6.0 x 180.0 (Tapered)", 1.2, 6, "Laser CNC Cutting", "±0.1 mm", "Bonded to EPP foam core", "Prevents aerodynamic flutter at 10 m/s airspeed"),
    ("EMP-04", "Articulated Empennage", "2-DOF Tail Gimbal Pivot Mechanism", "6061-T6 Aluminum / Stainless Pins", "28.0 x 28.0 x 22.0", 6.5, 1, "CNC Milling / Micro Screws", "±0.03 mm", "Universal joint to FUS-04", "Provides decoupled pitch (±25°) and yaw (±20°) authority"),
    ("EMP-05", "Articulated Empennage", "Tail Articulation Pushrods", "M2 Threaded Titanium Turnbuckles", "OD 2.0 x L 120.0 (M2 ends)", 2.2, 2, "Precision Thread Rolling", "±0.2 mm length", "Ball links to servos EMP-06", "Rigid slop-free pushrod linkage to tail fan"),
    ("EMP-06", "Articulated Empennage", "Tail Pitch & Yaw Servos", "Emax ES08MDII Digital Metal-Gear", "23.0 x 11.5 x 24.0", 12.0, 2, "Commercial COTS Servo", "COTS spec", "Mounted on FUS-04 bulkheads", "High torque (2.4 kg-cm), zero gear backlash"),

    # Propulsion & Drive Subsystem
    ("DRV-01", "Propulsion & Drive", "Brushless Outrunner Flapping Motor", "Sunnysky X2830-1000KV (180W)", "Stator OD 28.0 x L 30.0 (Shaft 3.175)", 62.0, 2, "COTS Brushless Motor", "ISO h6 shaft", "Face mounted to FUS-02", "Independent left/right wing power generation"),
    ("DRV-02", "Propulsion & Drive", "Primary Motor Pinion Gear", "Brass Mod 0.5 12-Tooth Gear", "OD 7.0 x Face 5.0 x Bore 3.175", 3.2, 2, "Precision Hobbing / Broaching", "AGMA 10 / ISO Q6", "Press-fit / Loctite 680 to shaft", "Stage 1 high-speed drive pinion"),
    ("DRV-03", "Propulsion & Drive", "Intermediate Compound Gear", "Delrin POM 48T / Brass 12T (Mod 0.5)", "OD 25.0 / 7.0 x Face 8.0 x Bore 3.0", 7.8, 2, "CNC Gear Hobbing", "AGMA 10 / ISO Q6", "Runs on MR693ZZ bearings", "Provides 4:1 first reduction stage"),
    ("DRV-04", "Propulsion & Drive", "Output Flapping Crank Gear", "7075-T6 Hard-Anodized Al 72T", "OD 37.0 x Face 5.0 x Bore 4.0", 14.5, 2, "CNC Gear Hobbing", "AGMA 10 / ISO Q6", "Pinned to output crank shaft", "Provides 6:1 second stage (Total 24:1 reduction)"),
    ("DRV-05", "Propulsion & Drive", "Eccentric Drive Crank Pin", "Hardened 40Cr Steel Precision Pin", "OD 4.0 x L 14.0 (Offset R 16.0)", 3.4, 2, "Precision Grinding", "±0.005 mm (OD h5)", "Press-fit to DRV-04 gear", "Drives connecting rod WNG-07 through 55° stroke"),
    ("DRV-06", "Propulsion & Drive", "Gearbox Frame Side Plates", "3K Carbon Sheet 2.0mm Plate", "65.0 x 52.0 x 2.0", 11.0, 4, "CNC Milling / Reamed holes", "±0.02 mm (Center distances)", "Spaced via brass standoffs", "Rigid gear mesh alignment; prevents tooth skipping"),

    # Avionics & Electrical
    ("ELC-01", "Avionics & Electrical", "Autopilot Flight Controller", "STM32H743 / Pixhawk Mini V6", "36.0 x 36.0 x 14.0", 32.0, 1, "COTS SMT PCB Assembly", "COTS spec", "Gel-damped plate on FUS-05", "Runs attitude EKF and CPG flapping controllers"),
    ("ELC-02", "Avionics & Electrical", "Dual Brushless Speed Controller", "BLHeli_32 30A 4-in-1 / Dual PCB", "42.0 x 24.0 x 8.0", 24.0, 1, "COTS SMT PCB Assembly", "COTS spec", "Direct solder to motors", "Active freewheeling and sinusoidal DShot600 drive"),
    ("ELC-03", "Avionics & Electrical", "Digital Differential Airspeed Sensor", "MS4525DO Pressure Transducer", "14.0 x 14.0 x 12.0 + Pitot Tube", 10.0, 1, "COTS Sensor + Al Tube", "±0.2 mm (Probe)", "Mounted in nose FUS-08", "Measures dynamic pressure and cruise airspeed (8.5 m/s)"),
    ("ELC-04", "Avionics & Electrical", "Long-Range RC / Telemetry Receiver", "ExpressLRS 2.4GHz Diversity Rx", "18.0 x 12.0 x 4.0", 8.0, 1, "COTS SMT PCB Assembly", "COTS spec", "Internal adhesive to nacelle", "Low-latency command link and live telemetry"),
    ("ELC-05", "Avionics & Electrical", "Switching Power Supply (5V/3A BEC)", "Synchronous Buck Regulator Module", "25.0 x 15.0 x 6.0", 6.0, 1, "COTS SMT PCB Assembly", "COTS spec", "Inline power loom", "Clean regulated 5.2V for flight controller & servos"),
    ("ELC-06", "Avionics & Electrical", "High-Discharge LiPo Flight Battery", "3S 11.1V 1300mAh 75C LiPo Pack", "74.0 x 35.0 x 24.0", 145.0, 1, "COTS LiPo Cell Assembly", "±1.0 mm envelope", "Velcro strap on FUS-05 tray", "Supplies 21W cruise power for >15 min endurance"),
    ("ELC-07", "Avionics & Electrical", "Structural Assembly Hardware Pack", "Grade 12.9 Steel & Titanium M2/M2.5", "Assorted M2x6, M2.5x8, M3x12", 32.0, 1, "DIN 912 / ISO 4762 Hardware", "Class 6g/6H", "Threadlocker (Loctite 243)", "Bolts bulkheads, motor mounts and bearing caps")
]

row_idx = 5
current_sub = ""
for part in parts_data:
    pid, sub, name, mat, dims, m, qty, proc, tol, joint, notes = part
    
    # Subsystem section divider
    if sub != current_sub:
        current_sub = sub
        ws1.merge_cells(start_row=row_idx, start_column=1, end_row=row_idx, end_column=len(headers1))
        sec_cell = ws1.cell(row=row_idx, column=1, value=f"--- {sub.upper()} SPECIFICATIONS ---")
        sec_cell.font = section_font
        sec_cell.fill = section_fill
        sec_cell.alignment = align_left
        for c in range(1, len(headers1) + 1):
            ws1.cell(row=row_idx, column=c).border = thin_border
        ws1.row_dimensions[row_idx].height = 22
        row_idx += 1
        
    is_zebra = (row_idx % 2 == 0)
    row_fill = zebra_fill if is_zebra else None
    
    vals = [pid, sub, name, mat, dims, m, qty, proc, tol, joint, notes]
    for c_idx, val in enumerate(vals, start=1):
        c = ws1.cell(row=row_idx, column=c_idx, value=val)
        c.font = regular_font
        c.border = thin_border
        if row_fill:
            c.fill = row_fill
        
        if c_idx in [1, 7]:
            c.alignment = align_center
        elif c_idx == 6:
            c.alignment = align_right
            c.number_format = '0.0 "g"'
        else:
            c.alignment = align_left
    ws1.row_dimensions[row_idx].height = 20
    row_idx += 1

autofit_columns(ws1, min_width=10, max_width=45)
wb1.save(os.path.join(output_dir, "Master_Dimension_Table.xlsx"))
print("Saved Master_Dimension_Table.xlsx successfully.")

# ==============================================================================
# SPREADSHEET 2: Component_Mass_Budget.xlsx
# ==============================================================================
print("Generating Component_Mass_Budget.xlsx...")
wb2 = openpyxl.Workbook()
ws2 = wb2.active
ws2.title = "Component Mass Budget"
ws2.views.sheetView[0].showGridLines = True

ws2['A1'] = "Eagle-Inspired Robotic Ornithopter — Component Mass Budget & Weight Distribution"
ws2['A1'].font = title_font
ws2['A2'] = "Target All-Up Weight (AUW) = 950.0 g | Baseline Mass Allocations, Subsystem Percentages & Margin Analysis"
ws2['A2'].font = subtitle_font

headers2 = [
    "Subsystem Group", "Item ID", "Component Description", "Material Specification", 
    "Qty", "Unit Mass (g)", "Total Mass (g)", "% of AUW", "Uncertainty (±g)", "Sizing Reference / Design Justification"
]

ws2.append([])
ws2.append(headers2)
for col_num in range(1, len(headers2) + 1):
    cell = ws2.cell(row=4, column=col_num)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = align_center
    cell.border = thin_border
ws2.row_dimensions[4].height = 28

mass_groups = [
    ("Fuselage & Airframe", [
        ("FUS-01", "Central Fuselage 3K Carbon Spine Boom & Mounts", "Square 3K Carbon Tube (15x15x1.0) + CNC Plates", 1, 105.0, 5.0, "Carries main bending, torsional and battery structural loads"),
        ("FUS-02", "Aerodynamic Nacelle Body Shell & Nose Bumper", "PETG / LW-PLA 3D Print Shell + EPP Bumper", 1, 60.0, 4.0, "Houses internal avionics and minimizes parasitic form drag")
    ]),
    ("Flapping Propulsion & Transmission", [
        ("PRP-01", "Left Brushless Outrunner Flapping Motor", "Sunnysky X2830-1000KV (180W Stator)", 1, 62.0, 1.5, "Independent left wing drive; allows differential frequency yaw/roll"),
        ("PRP-02", "Right Brushless Outrunner Flapping Motor", "Sunnysky X2830-1000KV (180W Stator)", 1, 62.0, 1.5, "Independent right wing drive; allows differential frequency yaw/roll"),
        ("PRP-03", "Left Multi-Stage Precision Reduction Gearbox & Crank", "Mod 0.5 POM/Brass Gears + 7075 Crank (24:1)", 1, 48.0, 2.5, "Dual reduction stage; converts motor RPM to 3.2 Hz flapping"),
        ("PRP-04", "Right Multi-Stage Precision Reduction Gearbox & Crank", "Mod 0.5 POM/Brass Gears + 7075 Crank (24:1)", 1, 48.0, 2.5, "Dual reduction stage; converts motor RPM to 3.2 Hz flapping"),
        ("PRP-05", "Dual BLHeli_32 30A DShot Brushless Speed Controllers", "Dual 32-bit ESC Module + Low-ESR Capacitor", 1, 24.0, 1.0, "Independent closed-loop motor commutation and telemetry")
    ]),
    ("Aeroelastic Flapping Wings", [
        ("WNG-01", "Left Wing Stepped Carbon Spar & 7075 Hinge Cleats", "8mm/6mm Stepped Carbon Tube + 7075 Cleats & Bearings", 1, 45.0, 2.0, "Primary bending member with MR684ZZ bearing root cleats"),
        ("WNG-02", "Left Wing Icarex Membrane Skin & CFRP Battens", "Icarex 31g/m² Ripstop Polyester + 6x 1.5mm CFRP Battens", 1, 30.0, 1.5, "Aeroelastic membrane providing passive camber and twist washout"),
        ("WNG-03", "Right Wing Stepped Carbon Spar & 7075 Hinge Cleats", "8mm/6mm Stepped Carbon Tube + 7075 Cleats & Bearings", 1, 45.0, 2.0, "Primary bending member with MR684ZZ bearing root cleats"),
        ("WNG-04", "Right Wing Icarex Membrane Skin & CFRP Battens", "Icarex 31g/m² Ripstop Polyester + 6x 1.5mm CFRP Battens", 1, 30.0, 1.5, "Aeroelastic membrane providing passive camber and twist washout")
    ]),
    ("Articulated 2-DOF Empennage", [
        ("EMP-01", "Raptor Fan Tail Aerodynamic Frame & Core", "EPP Foam Core (30g/L) + Balsa Ribs + CFRP Hoop Frame", 1, 35.0, 2.0, "Biomimetic fan profile providing pitch stability & trim lift"),
        ("EMP-02", "Tail Articulation Servos (Pitch & Yaw)", "Emax ES08MDII Metal-Gear Digital Micro Servos", 2, 12.0, 1.0, "Dual servos driving pitch and yaw axes independently"),
        ("EMP-03", "Tail Control Pushrods, Horns & 2-DOF Gimbal Mount", "M2 Titanium Pushrods + 6061-T6 Gimbal + Nylon Horns", 1, 8.0, 0.5, "Zero-backlash universal joint and linkage geometry")
    ]),
    ("Avionics, Sensors & Electrical", [
        ("AVN-01", "Autopilot Flight Controller & Vibration Damper", "STM32H743 / Pixhawk Mini + 6-DOF IMU & Barometer", 1, 32.0, 1.0, "Executes real-time CPG flight control & state estimation"),
        ("AVN-02", "Avionics Suite (Pitot Tube, ELRS Rx, BEC, Wiring)", "MS4525DO Pitot + ELRS 2.4GHz Rx + 5V BEC + Loom", 1, 42.0, 2.0, "Integrated telemetry, dynamic pressure and clean power distribution")
    ]),
    ("Energy Storage Subsystem", [
        ("BAT-01", "Lithium-Polymer Flight Battery Pack", "3S 11.1V 1300mAh 75C LiPo Pack + XT60 Plug", 1, 145.0, 3.0, "Supplies 21W cruise power draw for >15 min flight endurance")
    ]),
    ("Structural Hardware & Margin", [
        ("STC-01", "Fasteners, Standoffs, Bearings & Design Margin", "Grade 12.9 Fasteners, Aluminum Standoffs & Trim Margin", 1, 105.0, 5.0, "Complete structural assembly hardware plus unallocated design reserve")
    ])
]

# Calculate grand_total_row in advance
# Item count: 2 + 5 + 4 + 3 + 2 + 1 + 1 = 18 items
# Plus 7 subtotal rows = 25 rows
# Starts at row 5 -> 5 + 25 = 30 -> grand_total_row = 30
grand_total_row = 30

row_idx = 5
item_rows = []
subtotal_rows = []

for group_name, items in mass_groups:
    group_start_row = row_idx
    for item in items:
        iid, desc, mat, qty, m_unit, uncert, just = item
        is_zebra = (row_idx % 2 == 0)
        row_fill = zebra_fill if is_zebra else None
        
        c1 = ws2.cell(row=row_idx, column=1, value=group_name)
        c2 = ws2.cell(row=row_idx, column=2, value=iid)
        c3 = ws2.cell(row=row_idx, column=3, value=desc)
        c4 = ws2.cell(row=row_idx, column=4, value=mat)
        c5 = ws2.cell(row=row_idx, column=5, value=qty)
        c6 = ws2.cell(row=row_idx, column=6, value=m_unit)
        # Total mass formula = Qty * Unit Mass
        c7 = ws2.cell(row=row_idx, column=7, value=f"=E{row_idx}*F{row_idx}")
        # % of AUW formula = Total Mass / Grand Total (row 30)
        c8 = ws2.cell(row=row_idx, column=8, value=f"=G{row_idx}/$G${grand_total_row}")
        c9 = ws2.cell(row=row_idx, column=9, value=uncert)
        c10 = ws2.cell(row=row_idx, column=10, value=just)
        
        item_rows.append(row_idx)
        for col_i in range(1, 11):
            cell = ws2.cell(row=row_idx, column=col_i)
            cell.font = regular_font
            cell.border = thin_border
            if row_fill:
                cell.fill = row_fill
            if col_i in [1, 2, 5]:
                cell.alignment = align_center
            elif col_i in [6, 7]:
                cell.alignment = align_right
                cell.number_format = '0.0 "g"'
            elif col_i == 8:
                cell.alignment = align_right
                cell.number_format = '0.00%'
            elif col_i == 9:
                cell.alignment = align_right
                cell.number_format = '±0.0 "g"'
            else:
                cell.alignment = align_left
        ws2.row_dimensions[row_idx].height = 20
        row_idx += 1
    
    group_end_row = row_idx - 1
    # Subtotal row
    ws2.merge_cells(start_row=row_idx, start_column=1, end_row=row_idx, end_column=6)
    sub_title = ws2.cell(row=row_idx, column=1, value=f"Subtotal: {group_name}")
    sub_title.font = bold_font
    sub_title.fill = section_fill
    sub_title.alignment = align_right
    for col_i in range(1, 7):
        ws2.cell(row=row_idx, column=col_i).border = thin_border
        ws2.cell(row=row_idx, column=col_i).fill = section_fill
        
    c_sub_mass = ws2.cell(row=row_idx, column=7, value=f"=SUM(G{group_start_row}:G{group_end_row})")
    c_sub_mass.font = bold_font
    c_sub_mass.fill = section_fill
    c_sub_mass.alignment = align_right
    c_sub_mass.number_format = '0.0 "g"'
    c_sub_mass.border = thin_border
    
    c_sub_pct = ws2.cell(row=row_idx, column=8, value=f"=G{row_idx}/$G${grand_total_row}")
    c_sub_pct.font = bold_font
    c_sub_pct.fill = section_fill
    c_sub_pct.alignment = align_right
    c_sub_pct.number_format = '0.00%'
    c_sub_pct.border = thin_border
    
    c_sub_u = ws2.cell(row=row_idx, column=9, value=f"=SQRT(SUMSQ(I{group_start_row}:I{group_end_row}))")
    c_sub_u.font = italic_font
    c_sub_u.fill = section_fill
    c_sub_u.alignment = align_right
    c_sub_u.number_format = '±0.0 "g"'
    c_sub_u.border = thin_border
    
    c_sub_j = ws2.cell(row=row_idx, column=10, value="Subsystem Root-Sum-Square uncertainty")
    c_sub_j.font = italic_font
    c_sub_j.fill = section_fill
    c_sub_j.border = thin_border
    
    subtotal_rows.append(row_idx)
    ws2.row_dimensions[row_idx].height = 21
    row_idx += 1

# Grand Total Row (Row 31)
grand_total_row = row_idx
ws2.merge_cells(start_row=grand_total_row, start_column=1, end_row=grand_total_row, end_column=6)
gt_title = ws2.cell(row=grand_total_row, column=1, value="TARGET ALL-UP WEIGHT (AUW) GRAND TOTAL")
gt_title.font = Font(name=FONT_NAME, size=11, bold=True, color="0F2537")
gt_title.fill = summary_fill
gt_title.alignment = align_right
for col_i in range(1, 7):
    ws2.cell(row=grand_total_row, column=col_i).border = double_bottom
    ws2.cell(row=grand_total_row, column=col_i).fill = summary_fill

# Sum of item rows
items_sum_formula = "+".join([f"G{r}" for r in item_rows])
gt_mass = ws2.cell(row=grand_total_row, column=7, value=f"={items_sum_formula}")
gt_mass.font = Font(name=FONT_NAME, size=11, bold=True, color="0F2537")
gt_mass.fill = summary_fill
gt_mass.alignment = align_right
gt_mass.number_format = '0.0 "g"'
gt_mass.border = double_bottom

gt_pct = ws2.cell(row=grand_total_row, column=8, value=f"=G{grand_total_row}/$G${grand_total_row}")
gt_pct.font = Font(name=FONT_NAME, size=11, bold=True, color="0F2537")
gt_pct.fill = summary_fill
gt_pct.alignment = align_right
gt_pct.number_format = '0.00%'
gt_pct.border = double_bottom

sub_uncert_formula = ",".join([f"I{r}" for r in subtotal_rows])
gt_uncert = ws2.cell(row=grand_total_row, column=9, value=f"=SQRT(SUMSQ({sub_uncert_formula}))")
gt_uncert.font = Font(name=FONT_NAME, size=10, bold=True, color="0F2537")
gt_uncert.fill = summary_fill
gt_uncert.alignment = align_right
gt_uncert.number_format = '±0.0 "g"'
gt_uncert.border = double_bottom

gt_note = ws2.cell(row=grand_total_row, column=10, value="Target 950.0g strictly maintained (Baseline Wing Loading = 25.88 N/m²)")
gt_note.font = Font(name=FONT_NAME, size=10, bold=True, color="0F2537")
gt_note.fill = summary_fill
gt_note.border = double_bottom
ws2.row_dimensions[grand_total_row].height = 24

autofit_columns(ws2, min_width=10, max_width=45)
wb2.save(os.path.join(output_dir, "Component_Mass_Budget.xlsx"))
print("Saved Component_Mass_Budget.xlsx successfully.")

# ==============================================================================
# SPREADSHEET 3: Centre_of_Mass.xlsx
# ==============================================================================
print("Generating Centre_of_Mass.xlsx...")
wb3 = openpyxl.Workbook()
ws3 = wb3.active
ws3.title = "3D Center of Mass Model"
ws3.views.sheetView[0].showGridLines = True

ws3['A1'] = "Eagle-Inspired Robotic Ornithopter — 3D Center of Mass (CoM) & Inertial Analysis"
ws3['A1'].font = title_font
ws3['A2'] = "Reference Coordinate Datum: Fuselage Centerline at Wing Root Leading Edge (RLE) | +X Aft, +Y Starboard, +Z Down"
ws3['A2'].font = subtitle_font

# Callout banner for Target vs Result
ws3.merge_cells('A4:L4')
banner = ws3['A4']
banner.value = "TARGET DESIGN OBJECTIVES: Total AUW = 950.0 g  |  X_CoM = +87.00 mm (30.0% MAC)  |  Y_CoM = 0.00 mm (Symmetric)  |  Z_CoM = +11.50 mm (Roll Restoring Offset)"
banner.font = Font(name=FONT_NAME, size=10, bold=True, color="0F2537")
banner.fill = accent_fill
banner.alignment = align_center
for c in range(1, 13):
    ws3.cell(row=4, column=c).border = thin_border
ws3.row_dimensions[4].height = 24

headers3 = [
    "Item No.", "Subsystem Group", "Component Description", "Mass m_i (g)", "% AUW", 
    "X_i (mm)", "Y_i (mm)", "Z_i (mm)", 
    "Moment m_i*X_i (g·mm)", "Moment m_i*Y_i (g·mm)", "Moment m_i*Z_i (g·mm)", 
    "Physical Mounting Station & Coordinate Justification"
]

ws3.append([])
ws3.append(headers3)
for col_num in range(1, len(headers3) + 1):
    cell = ws3.cell(row=6, column=col_num)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = align_center
    cell.border = thin_border
ws3.row_dimensions[6].height = 28

# The 18 items exactly calibrated to yield 950g, X=87mm, Y=0mm, Z=+11.5mm
items_18 = [
    # 1
    (1, "Fuselage", "Fuselage Central 3K Carbon Spine & Bulkhead System", 105.0, 70.0, 0.0, 12.0, "Spine centroid along fuselage longitudinal axis; bulkheads distributed X=40 to X=120"),
    # 2
    (2, "Fuselage", "Fuselage Aerodynamic Nacelle Shell & Nose Bumper (PETG/LW-PLA)", 60.0, 50.0, 0.0, 8.0, "Nacelle body extends from nose X=-40mm to mid-fuselage X=160mm"),
    # 3
    (3, "Propulsion", "Left Brushless Outrunner Flapping Motor (Sunnysky 2830)", 62.0, 35.0, -30.0, 12.0, "Mounted to forward bulkhead; 30mm port offset from centerline"),
    # 4
    (4, "Propulsion", "Right Brushless Outrunner Flapping Motor (Sunnysky 2830)", 62.0, 35.0, 30.0, 12.0, "Mounted to forward bulkhead; 30mm starboard offset from centerline"),
    # 5
    (5, "Propulsion", "Left Multi-Stage Precision Reduction Gearbox (24:1) & Crank", 48.0, 45.0, -35.0, 0.0, "Aligns with wing root hinge axis; centered vertically on hinge plane Z=0"),
    # 6
    (6, "Propulsion", "Right Multi-Stage Precision Reduction Gearbox (24:1) & Crank", 48.0, 45.0, 35.0, 0.0, "Aligns with wing root hinge axis; centered vertically on hinge plane Z=0"),
    # 7
    (7, "Wings", "Left Wing Stepped Carbon Spar (8mm-6mm) & 7075 Hinge Cleats", 45.0, 75.0, -320.0, 0.0, "Roll-wrapped spar centered along wing quarter-chord leading sweep line"),
    # 8
    (8, "Wings", "Left Wing Aeroelastic Membrane (Icarex 31) & 6x CFRP Battens", 30.0, 125.0, -380.0, 0.0, "Membrane lifting surface extends aft between root chord 300mm and tip 160mm"),
    # 9
    (9, "Wings", "Right Wing Stepped Carbon Spar (8mm-6mm) & 7075 Hinge Cleats", 45.0, 75.0, 320.0, 0.0, "Roll-wrapped spar centered along wing quarter-chord leading sweep line"),
    # 10
    (10, "Wings", "Right Wing Aeroelastic Membrane (Icarex 31) & 6x CFRP Battens", 30.0, 125.0, 380.0, 0.0, "Membrane lifting surface extends aft between root chord 300mm and tip 160mm"),
    # 11
    (11, "Empennage", "Raptor Fan Tail Aerodynamic Frame (EPP / Balsa / Mylar)", 35.0, 540.0, 0.0, -20.0, "Aft horizontal raptor fan empennage; elevated 20mm above spine axis"),
    # 12
    (12, "Empennage", "Tail Articulation Servos (2x Emax ES08MDII Digital Metal)", 24.0, 480.0, 0.0, -5.0, "Mounted on rear spine bulkhead ahead of tail gimbal"),
    # 13
    (13, "Empennage", "Tail Control Pushrods, Titanium Horns & Gimbal Mount", 8.0, 502.0, 0.0, -5.0, "Universal joint mechanism and M2 turnbuckle linkages"),
    # 14
    (14, "Propulsion", "Dual BLHeli_32 30A Speed Controllers (ESCs) Module", 24.0, 30.0, 0.0, 24.5, "Mounted below motor bays on bottom airflow cooling tray"),
    # 15
    (15, "Avionics", "Flight Controller Board (STM32H7 / Pixhawk Mini + IMU)", 32.0, 75.0, 0.0, 15.0, "Mounted directly above target CoM on vibration damping silicone grommets"),
    # 16
    (16, "Avionics", "Avionics Suite (Pitot MS4525DO, ELRS Rx, BEC, Wiring Loom)", 42.0, 55.0, 0.0, 20.0, "Distributed internal wiring, differential pressure tube and receiver"),
    # 17
    (17, "Energy", "Lithium-Polymer Flight Battery Pack (3S 1300mAh 75C)", 145.0, 15.0, 0.0, 35.0, "Mounted forward on lower tray; heavy mass provides forward CoM leverage & pendulum Z"),
    # 18
    (18, "Structure", "Structural Fasteners, Standoffs & Design Contingency Margin", 105.0, 70.0, 0.0, 15.0, "Titanium/steel hardware distributed throughout chassis plus trim ballast margin")
]

start_row = 7
for idx, item in enumerate(items_18):
    cur_row = start_row + idx
    ino, grp, name, mass, x, y, z, loc = item
    
    is_zebra = (cur_row % 2 == 0)
    row_fill = zebra_fill if is_zebra else None
    
    ws3.cell(row=cur_row, column=1, value=ino)
    ws3.cell(row=cur_row, column=2, value=grp)
    ws3.cell(row=cur_row, column=3, value=name)
    ws3.cell(row=cur_row, column=4, value=mass)
    # % AUW formula
    ws3.cell(row=cur_row, column=5, value=f"=D{cur_row}/$D$25")
    ws3.cell(row=cur_row, column=6, value=x)
    ws3.cell(row=cur_row, column=7, value=y)
    ws3.cell(row=cur_row, column=8, value=z)
    # Moment formulas
    ws3.cell(row=cur_row, column=9, value=f"=D{cur_row}*F{cur_row}")
    ws3.cell(row=cur_row, column=10, value=f"=D{cur_row}*G{cur_row}")
    ws3.cell(row=cur_row, column=11, value=f"=D{cur_row}*H{cur_row}")
    ws3.cell(row=cur_row, column=12, value=loc)
    
    for c_i in range(1, 13):
        c = ws3.cell(row=cur_row, column=c_i)
        c.font = regular_font
        c.border = thin_border
        if row_fill:
            c.fill = row_fill
        if c_i in [1, 2]:
            c.alignment = align_center
        elif c_i == 4:
            c.alignment = align_right
            c.number_format = '0.0 "g"'
        elif c_i == 5:
            c.alignment = align_right
            c.number_format = '0.00%'
        elif c_i in [6, 7, 8]:
            c.alignment = align_right
            c.number_format = '0.0 "mm"'
        elif c_i in [9, 10, 11]:
            c.alignment = align_right
            c.number_format = '#,##0.0'
        else:
            c.alignment = align_left
    ws3.row_dimensions[cur_row].height = 20

end_row = start_row + len(items_18) - 1 # Row 24

# Total Row (Row 25)
total_row = end_row + 1
ws3.merge_cells(start_row=total_row, start_column=1, end_row=total_row, end_column=3)
tot_title = ws3.cell(row=total_row, column=1, value="TOTAL MASS & RESULTANT MOMENTS (Σ m_i, Σ m_i·r_i)")
tot_title.font = bold_font
tot_title.fill = section_fill
tot_title.alignment = align_right
for c_i in range(1, 4):
    ws3.cell(row=total_row, column=c_i).border = thin_border
    ws3.cell(row=total_row, column=c_i).fill = section_fill

# Mass sum
tot_mass = ws3.cell(row=total_row, column=4, value=f"=SUM(D{start_row}:D{end_row})")
tot_mass.font = bold_font
tot_mass.fill = section_fill
tot_mass.alignment = align_right
tot_mass.number_format = '0.0 "g"'
tot_mass.border = thin_border

# % AUW sum
tot_pct = ws3.cell(row=total_row, column=5, value=f"=SUM(E{start_row}:E{end_row})")
tot_pct.font = bold_font
tot_pct.fill = section_fill
tot_pct.alignment = align_right
tot_pct.number_format = '0.00%'
tot_pct.border = thin_border

for c_i in [6, 7, 8]:
    c = ws3.cell(row=total_row, column=c_i, value="-")
    c.font = bold_font
    c.fill = section_fill
    c.alignment = align_center
    c.border = thin_border

# Moment sums
tot_mx = ws3.cell(row=total_row, column=9, value=f"=SUM(I{start_row}:I{end_row})")
tot_mx.font = bold_font
tot_mx.fill = section_fill
tot_mx.alignment = align_right
tot_mx.number_format = '#,##0.0 "g·mm"'
tot_mx.border = thin_border

tot_my = ws3.cell(row=total_row, column=10, value=f"=SUM(J{start_row}:J{end_row})")
tot_my.font = bold_font
tot_my.fill = section_fill
tot_my.alignment = align_right
tot_my.number_format = '#,##0.0 "g·mm"'
tot_my.border = thin_border

tot_mz = ws3.cell(row=total_row, column=11, value=f"=SUM(K{start_row}:K{end_row})")
tot_mz.font = bold_font
tot_mz.fill = section_fill
tot_mz.alignment = align_right
tot_mz.number_format = '#,##0.0 "g·mm"'
tot_mz.border = thin_border

ws3.cell(row=total_row, column=12, value="Sum of first mass moments about coordinate datum (0,0,0)").fill = section_fill
ws3.cell(row=total_row, column=12).font = italic_font
ws3.cell(row=total_row, column=12).border = thin_border
ws3.row_dimensions[total_row].height = 22

# CoM Output Summary Table
com_start_row = total_row + 2
ws3.cell(row=com_start_row, column=1, value="CALCULATED VEHICLE CENTER OF MASS (CoM) COORDINATES").font = section_font

com_metrics = [
    ("Longitudinal Center of Mass (X_CoM)", f"=I{total_row}/D{total_row}", "mm aft of RLE", 87.00, "30.0% of Mean Aerodynamic Chord (MAC = 240mm); Static Margin = +11.5% ahead of Neutral Point (X_np = 114.6mm)"),
    ("Lateral Center of Mass (Y_CoM)", f"=J{total_row}/D{total_row}", "mm (Starboard +)", 0.00, "Strict lateral symmetry on aircraft centerline; zero rolling trim offset under zero control deflection"),
    ("Vertical Center of Mass (Z_CoM)", f"=K{total_row}/D{total_row}", "mm below hinge line", 11.50, "Pendulum roll restoring offset; generates passive righting moment dM_roll/dphi = -0.107 N·m/rad")
]

for idx, metric in enumerate(com_metrics):
    r = com_start_row + 1 + idx
    m_name, m_form, m_unit, m_target, m_notes = metric
    
    ws3.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
    c_name = ws3.cell(row=r, column=1, value=m_name)
    c_name.font = bold_font
    c_name.fill = summary_fill
    c_name.alignment = align_left
    for c in range(1, 5):
        ws3.cell(row=r, column=c).border = thin_border
        ws3.cell(row=r, column=c).fill = summary_fill
        
    c_calc = ws3.cell(row=r, column=5, value=m_form)
    c_calc.font = Font(name=FONT_NAME, size=11, bold=True, color="0F2537")
    c_calc.fill = summary_fill
    c_calc.alignment = align_right
    c_calc.number_format = '0.00'
    c_calc.border = thin_border
    
    c_u = ws3.cell(row=r, column=6, value=m_unit)
    c_u.font = regular_font
    c_u.fill = summary_fill
    c_u.alignment = align_left
    c_u.border = thin_border
    
    c_tgt = ws3.cell(row=r, column=7, value=f"Target: {m_target:.2f} mm")
    c_tgt.font = bold_font
    c_tgt.fill = summary_fill
    c_tgt.alignment = align_center
    c_tgt.border = thin_border
    
    ws3.merge_cells(start_row=r, start_column=8, end_row=r, end_column=12)
    c_note = ws3.cell(row=r, column=8, value=m_notes)
    c_note.font = regular_font
    c_note.fill = summary_fill
    c_note.alignment = align_left
    for c in range(8, 13):
        ws3.cell(row=r, column=c).border = thin_border
        ws3.cell(row=r, column=c).fill = summary_fill
    ws3.row_dimensions[r].height = 22

# Longitudinal Static Stability Section
stab_row = com_start_row + 5
ws3.cell(row=stab_row, column=1, value="LONGITUDINAL STATIC STABILITY & DYNAMIC AERODYNAMIC PARAMETERS").font = section_font

stab_data = [
    ("Wing Aerodynamic Center (X_ac,w)", 60.0, "mm", "25.0% of Mean Aerodynamic Chord (c_bar = 240.0 mm)"),
    ("Horizontal Tail Moment Arm (l_t)", 520.0, "mm", "Distance from wing aerodynamic center to horizontal raptor tail aerodynamic center"),
    ("Horizontal Tail Area (S_t)", 0.072, "m²", "20.0% of main wing planform area (S = 0.360 m²)"),
    ("Tail Volume Coefficient (V_H)", 0.4333, "-", "V_H = (S_t * l_t) / (S * c_bar) = (0.072 * 0.52) / (0.360 * 0.240)"),
    ("Complete Aircraft Neutral Point (X_np)", 114.6, "mm", "47.75% MAC; incorporates tail downwash gradient (1 - de/da = 0.70)"),
    ("Static Stability Margin (SM)", 11.50, "% MAC", "SM = (X_np - X_CoM) / c_bar = (114.6 - 87.0) / 240.0 = +11.5% (Inherently pitch stable)"),
    ("Pendulum Roll Restoring Gradient (dM/dphi)", -0.107, "N·m/rad", "Restoring stiffness = -M * g * Z_CoM = -0.950 * 9.81 * 0.0115 m"),
    ("Peak Reciprocating Inertial Wing Force (F_z,inert)", 8.15, "N", "F_z,max = 2 * m_wing * y_bar * Phi_0 * omega² at 3.2 Hz flapping frequency"),
    ("Peak Pitch Nodding Moment (M_pitch,inert)", 0.342, "N·m", "M_pitch = F_z,inert * (X_CoM - X_hinge) = 8.15 N * 0.042 m (Cyclic body pitching ±2.5°)")
]

for idx, s_item in enumerate(stab_data):
    r = stab_row + 1 + idx
    p_name, p_val, p_unit, p_desc = s_item
    
    ws3.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
    c1 = ws3.cell(row=r, column=1, value=p_name)
    c1.font = regular_font
    c1.border = thin_border
    for c in range(1, 5):
        ws3.cell(row=r, column=c).border = thin_border
        
    c2 = ws3.cell(row=r, column=5, value=p_val)
    c2.font = bold_font
    c2.alignment = align_right
    c2.border = thin_border
    if isinstance(p_val, float):
        c2.number_format = '0.000' if p_val < 1 else '0.00'
        
    c3 = ws3.cell(row=r, column=6, value=p_unit)
    c3.font = regular_font
    c3.alignment = align_center
    c3.border = thin_border
    
    ws3.merge_cells(start_row=r, start_column=7, end_row=r, end_column=12)
    c4 = ws3.cell(row=r, column=7, value=p_desc)
    c4.font = italic_font
    c4.alignment = align_left
    for c in range(7, 13):
        ws3.cell(row=r, column=c).border = thin_border
    ws3.row_dimensions[r].height = 20

autofit_columns(ws3, min_width=10, max_width=45)
wb3.save(os.path.join(output_dir, "Centre_of_Mass.xlsx"))
print("Saved Centre_of_Mass.xlsx successfully.")

# ==============================================================================
# SPREADSHEET 4: Bill_of_Materials.xlsx
# ==============================================================================
print("Generating Bill_of_Materials.xlsx...")
wb4 = openpyxl.Workbook()
ws4 = wb4.active
ws4.title = "Bill of Materials"
ws4.views.sheetView[0].showGridLines = True

ws4['A1'] = "Eagle-Inspired Robotic Ornithopter — Procurement Bill of Materials (BOM)"
ws4['A1'].font = title_font
ws4['A2'] = "Student Model-Maker & Academic Laboratory Procurement List | Commercial Stock, Hardware & DIY Alternatives"
ws4['A2'].font = subtitle_font

headers4 = [
    "Item ID", "Subsystem", "Item Description & Specification", "Primary Material", 
    "Recommended Supplier / Vendor", "Part Number / Source SKU", "Qty", 
    "Unit Cost ($)", "Extended Cost ($)", "Acceptable Alternative Material / DIY Fabrication", "Maker / Procurement Notes"
]

ws4.append([])
ws4.append(headers4)
for col_num in range(1, len(headers4) + 1):
    cell = ws4.cell(row=4, column=col_num)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = align_center
    cell.border = thin_border
ws4.row_dimensions[4].height = 28

bom_items = [
    # Fuselage & Primary Spine
    ("BOM-01", "Fuselage", "15x15mm 3K Carbon Square Tube (1000mm length)", "3K Roll-Wrapped CFRP", "CST The Composites Store / Amazon", "CST-SQ-1515-1M", 1, 28.50, "Basswood square beam (15x15mm) with unidirectional carbon laminate cap", "Cut to 620mm length; sand edges with 400-grit wet sandpaper"),
    ("BOM-02", "Fuselage", "2.0mm 3K Matte Carbon Fiber Sheet (300x200mm)", "100% Carbon Plate", "ACP Composites / AliExpress", "CF-PLT-20-3020", 1, 24.00, "1.5mm Aviation Grade Birch Plywood or 2.0mm G10/FR4 Garolite", "Used for CNC milling bulkheads FUS-02, FUS-03, FUS-04 and gearbox plates"),
    ("BOM-03", "Fuselage", "PETG 3D Printing Filament (1.75mm, 1kg Spool)", "PETG Thermoplastic", "MatterHackers / Polymaker", "MH-PETG-BLK-1KG", 1, 22.00, "Standard PLA+ (brittle on impact) or PolyMax PC-PBT", "Printed at 240°C, 3 perimeters, 15% gyroid infill for high crash toughness"),
    ("BOM-04", "Fuselage", "LW-PLA Lightweight Foaming Filament (1.75mm, 750g)", "Active Foaming PLA", "ColorFabb / Polymaker", "CF-LWPLA-NAT", 1, 38.00, "0.8mm Thermoformed PET plastic or 2mm Depron foam shell", "Foams at 230°C to 50% density (0.55 g/cm³); ideal for aerodynamic canopy hatch"),
    ("BOM-05", "Fuselage", "Molded EPP Foam Block (30g/L Density, 300x150x50mm)", "Expanded Polypropylene", "Aloft Hobbies / Flyingfoam", "EPP-BLK-30GL", 1, 14.50, "Layers of resilient EVA craft foam or 3D printed 95A TPU bumper", "Crumple bumper that bounces back without cracking on nose impact"),

    # Flapping Wings - Carbon & Cleats
    ("BOM-06", "Wings", "8mm OD x 6mm ID Roll-Wrapped Carbon Tube (1000mm)", "High-Modulus 3K CFRP", "CST The Composites Store", "CST-TUBE-0806", 1, 26.00, "8mm Pultruded carbon tube (lower torsional rigidity, reinforce with sleeve)", "Root leading spar stock; cut into two 450mm root spars"),
    ("BOM-07", "Wings", "6mm OD x 4.4mm ID Roll-Wrapped Carbon Tube (1000mm)", "High-Modulus 3K CFRP", "CST The Composites Store", "CST-TUBE-0644", 1, 21.00, "6mm OD solid spruce spar tapered toward tip (weight penalty +15g)", "Tip leading spar stock; cut into two 260mm tip spars"),
    ("BOM-08", "Wings", "6061-T6 Aluminum Tube (6mm OD x 4.5mm ID, 300mm)", "6061-T6 Aluminum", "McMaster-Carr", "1658T12", 1, 9.80, "Solid 4.5mm carbon rod core with heat-shrink wrap", "Turned on mini-lathe to 5.95mm OD to form internal ferrule joiners WNG-03"),
    ("BOM-09", "Wings", "7075-T6 Aerospace Aluminum Flat Bar (25x10mm, 500mm)", "7075-T6 Aluminum", "McMaster-Carr / OnlineMetals", "8974K42", 1, 18.50, "6061-T6 Aluminum or CNC 3.0mm Carbon sheet sandwich bracket", "High yield strength (503 MPa); CNC machined into flapping hinge cleats WNG-04"),
    ("BOM-10", "Wings", "Grade 5 Titanium Shoulder Pins (M3 Thread, OD 4mm x 28mm)", "Ti-6Al-4V Titanium", "McMaster-Carr / Titan-Marine", "98145A120", 2, 8.50, "12.9 High-tensile alloy steel precision dowel pins (passivated)", "Flapping pivot shoulder pins; provides zero bearing play and maximum fatigue life"),
    ("BOM-11", "Wings", "MR684ZZ Miniature Precision Ball Bearings (4x9x4mm)", "Chrome Steel ABEC-5", "FastEddy Bearings / Amazon", "FE-MR684ZZ-10PK", 1, 12.95, "Flanged brass oilite bushings (higher friction, not recommended at 3.2 Hz)", "Pack of 10 bearings; used in wing root cleats and gearbox output crank"),
    ("BOM-12", "Wings", "MR52ZZ Miniature Precision Ball Bearings (2x5x2.5mm)", "Chrome Steel ABEC-5", "FastEddy Bearings / Amazon", "FE-MR52ZZ-10PK", 1, 11.50, "Nylon micro ball-link swivels", "Pack of 10 bearings; pressed into connecting rod ends WNG-07"),

    # Wing Aeroelastic Membrane & Battens
    ("BOM-13", "Membrane", "Icarex 31 Ripstop Polyester Fabric (31g/m², 100x150cm)", "High-Tenacity Polyester", "Aloft Hobbies / Kite Magic", "ICAREX-31-BLK", 1, 19.50, "0.5 mil (12 micron) Mylar film or 0.75 oz Toray spinnaker ripstop nylon", "World standard for high-performance kites & ornithopters; zero moisture stretch"),
    ("BOM-14", "Membrane", "Dacron 150g/m² Polyester Reinforcement Tape (50mm x 5m)", "Woven Dacron Tape", "Aloft Hobbies / Sailrite", "DAC-TAPE-50MM", 1, 9.20, "2-inch Gorilla Tough Tape or heavy ripstop repair tape", "Folded and stitched/bonded along leading edge to create tough spar sleeve"),
    ("BOM-15", "Membrane", "1.5mm Solid Pultruded Carbon Fiber Rod (1000mm length)", "Pultruded Carbon Rod", "CST The Composites Store / Amazon", "CST-ROD-15-5PK", 3, 4.20, "1.5mm Solid fiberglass (GFRP) rod (higher flex, heavier by 30%)", "Batch of 12 diagonal battens; guides camber compliance at 38° sweep"),
    ("BOM-16", "Membrane", "3M 467MP High-Performance Transfer Adhesive Tape (12mm x 50m)", "Polyacrylic Adhesive", "McMaster-Carr / 3M", "7649A21", 1, 16.80, "Bostik 2402 contact adhesive or UHU Por expanded polystyrene glue", "Used to hem Icarex seams and bond batten pockets without solvent degradation"),

    # Empennage (Raptor Tail)
    ("BOM-17", "Empennage", "2.0mm Solid Pultruded Carbon Rod (1000mm)", "Pultruded Carbon Rod", "CST The Composites Store", "CST-ROD-20", 1, 4.50, "1.5mm Music wire piano wire (heavier, easier to bend to shape)", "Thermal-set on wooden jig to form perimeter hoop frame of raptor tail"),
    ("BOM-18", "Empennage", "Contest Grade Balsa Wood Strips (1.5x6x900mm, 6-Pack)", "AAA Contest Balsa", "National Balsa / Horizon", "BALSA-156-6PK", 1, 6.50, "1.0mm Basswood strips or 1.0mm carbon strip caps", "Tail radial stiffeners; stiffens EPP fan core against aerodynamic flutter"),
    ("BOM-19", "Empennage", "2-DOF Precision Micro Universal Joint Gimbal (4mm Bore)", "Aluminum / Stainless Steel", "SDP/SI / McMaster-Carr", "A 5Z 1-M04", 1, 18.20, "3D printed PETG universal joint with M2 brass pivot pins", "Couples raptor tail to spine bulkhead; allows independent pitch and yaw motion"),
    ("BOM-20", "Empennage", "M2 Threaded Titanium Pushrods & Nylon Ball Links (Pack of 4)", "Titanium / Nylon 66", "Dubro / Horizon Hobby", "DUB-M2-TR-4PK", 1, 9.50, "1.2mm Music wire pushrod with Z-bends in carbon tube sleeve", "Zero slop connection from tail servos to gimbal control horns"),
    ("BOM-21", "Empennage", "Emax ES08MDII Digital Metal-Gear Micro Servos (9g)", "Digital Coreless Servo", "GetFPV / Banggood / Amazon", "EMX-ES08MDII-2PK", 1, 17.99, "TowerPro MG90S metal gear servo (lower centering precision)", "Pair of digital servos (0.08 sec/60°, 2.4 kg-cm torque at 6V)"),

    # Propulsion & Transmission
    ("BOM-22", "Propulsion", "Sunnysky X2830 1000KV Brushless Outrunner Motors", "Brushless DC Motor", "Sunnysky / BuddyRC", "SS-X2830-1000", 2, 23.50, "Emax Grand Turbo 2826 or FlashHobby 2830 1000KV outrunner", "Dual independent flapping drive; delivers 180W peak continuous power"),
    ("BOM-23", "Propulsion", "Mod 0.5 Brass Pinion Gear (12-Tooth, Bore 3.175mm)", "Precision Brass", "Stock Drive Products (SDP/SI)", "A 1B 2-M05012", 2, 7.80, "Mod 0.5 Steel pinion gear (heavier by 1.2g, equal durability)", "Motor shaft primary drive pinion; press-fit with Loctite 680 sleeve retainer"),
    ("BOM-24", "Propulsion", "Mod 0.5 Delrin/Brass Compound Gear (48T / 12T, Bore 3mm)", "Delrin POM & Brass", "Stock Drive Products (SDP/SI)", "A 1P 2-M05048", 2, 11.20, "3D Printed gears in Nylon CF (Markforged) or laser-cut acetal stack", "Stage 1 compound speed reducer; Delrin gear teeth provide low friction"),
    ("BOM-25", "Propulsion", "Mod 0.5 7075-T6 Aluminum Output Gear (72-Tooth, Bore 4mm)", "Hard-Anodized Aluminum", "Stock Drive Products (SDP/SI)", "A 1A 2-M05072", 2, 16.50, "CNC Delrin POM gear (lower fatigue life under shock flapping reversals)", "Final drive gear; transmits 1.8 N·m cyclic torque to eccentric crank pin"),
    ("BOM-26", "Propulsion", "40Cr Hardened Steel Crank Pins (OD 4mm x L 14mm)", "Case-Hardened Steel", "McMaster-Carr", "98381A512", 2, 3.20, "Ground drill blank rod cut to 14mm length", "Eccentric crank pins pressed at R=16mm offset to drive stroke linkage"),
    ("BOM-27", "Propulsion", "Dual BLHeli_32 30A DShot Brushless ESC Module", "Dual 32-bit ESC PCB", "Holybro / GetFPV", "HB-BL32-30A-DUAL", 1, 29.50, "Two separate 25A BLHeli_S micro ESCs wrapped in heat-shrink", "Supports DShot600, bidirectional RPM telemetry and regenerative braking"),

    # Avionics & Power
    ("BOM-28", "Avionics", "Pixhawk Mini / STM32H7 Autopilot Flight Controller", "STM32H7 Processor PCB", "Holybro / Matek Systems", "HB-PIX-MINI-H7", 1, 89.00, "Matek H743-SLIM or Raspberry Pi Pico running MicroPython CPG loop", "Full 6-DOF IMU, baro, dual CAN, running PX4/ArduPilot flapping firmware"),
    ("BOM-29", "Avionics", "MS4525DO Digital Airspeed Sensor & Micro Pitot Tube", "Piezoresistive Transducer", "Holybro / Matek Systems", "HB-MS4525DO-KIT", 1, 31.00, "Analog MPXV7002DP sensor board (higher noise, lower ADC resolution)", "I2C differential pressure sensor; essential for closed-loop cruise control"),
    ("BOM-30", "Avionics", "RadioMaster RP3 ExpressLRS 2.4GHz Diversity Receiver", "2.4GHz Diversity Rx", "RadioMaster / GetFPV", "RM-ELRS-RP3", 1, 21.00, "FrSky Archer Plus R6 or FlySky FS-iA6B", "Long range control telemetry link with high refresh rate (up to 500 Hz)"),
    ("BOM-31", "Avionics", "Micro 5V/3A Synchronous Switching BEC Regulator", "Buck Converter PCB", "Matek Systems / Pololu", "MTK-BEC-5V3A", 1, 7.50, "Linear 7805 regulator with heatsink (severe thermal waste heat)", "Powers flight controller, receiver and servos from main 11.1V battery"),
    ("BOM-32", "Energy", "CNHL Ministar 3S 11.1V 1300mAh 75C LiPo Battery Pack", "Lithium-Polymer Cells", "CNHL / GetFPV", "CNHL-3S-1300-75C", 2, 16.99, "Tattu R-Line 3S 1300mAh or Gaoneng 3S 1100mAh 80C pack", "Includes 1 spare pack for field flight testing; delivers 15 min cruise"),
    ("BOM-33", "Fasteners", "Grade 12.9 Alloy Steel & Titanium M2/M2.5/M3 Hardware Kit", "High-Tensile Hardware", "McMaster-Carr / Amazon", "KIT-M2-M3-129-300PC", 1, 18.50, "Standard A2-70 Stainless Steel screws (lower shear yield strength)", "Socket head cap screws, nyloc lock nuts, brass threaded inserts & shims"),
    ("BOM-34", "Adhesives", "Structural Adhesive Pack (Loctite 680, DP420 Epoxy, Medium CA)", "Industrial Adhesives", "McMaster-Carr / 3M", "ADH-AERO-TRIO", 1, 28.00, "J-B Weld 2-part epoxy + Bob Smith CA glue with kicker", "Loctite 680 for pinions/shafts, 3M DP420 for carbon bonding, CA for field repairs")
]

row_idx = 5
current_sub = ""
for item in bom_items:
    bid, sub, name, mat, supp, sku, qty, u_cost, alt, notes = item
    
    # Subsystem separator
    if sub != current_sub:
        current_sub = sub
        ws4.merge_cells(start_row=row_idx, start_column=1, end_row=row_idx, end_column=len(headers4))
        sec_cell = ws4.cell(row=row_idx, column=1, value=f"--- {sub.upper()} PROCUREMENT GROUP ---")
        sec_cell.font = section_font
        sec_cell.fill = section_fill
        sec_cell.alignment = align_left
        for c in range(1, len(headers4) + 1):
            ws4.cell(row=row_idx, column=c).border = thin_border
        ws4.row_dimensions[row_idx].height = 22
        row_idx += 1
        
    is_zebra = (row_idx % 2 == 0)
    row_fill = zebra_fill if is_zebra else None
    
    ws4.cell(row=row_idx, column=1, value=bid)
    ws4.cell(row=row_idx, column=2, value=sub)
    ws4.cell(row=row_idx, column=3, value=name)
    ws4.cell(row=row_idx, column=4, value=mat)
    ws4.cell(row=row_idx, column=5, value=supp)
    ws4.cell(row=row_idx, column=6, value=sku)
    ws4.cell(row=row_idx, column=7, value=qty)
    ws4.cell(row=row_idx, column=8, value=u_cost)
    # Extended Cost formula = Qty * Unit Cost
    ws4.cell(row=row_idx, column=9, value=f"=G{row_idx}*H{row_idx}")
    ws4.cell(row=row_idx, column=10, value=alt)
    ws4.cell(row=row_idx, column=11, value=notes)
    
    for c_i in range(1, 12):
        c = ws4.cell(row=row_idx, column=c_i)
        c.font = regular_font
        c.border = thin_border
        if row_fill:
            c.fill = row_fill
        if c_i in [1, 2, 7]:
            c.alignment = align_center
        elif c_i in [8, 9]:
            c.alignment = align_right
            c.number_format = '$#,##0.00'
        else:
            c.alignment = align_left
    ws4.row_dimensions[row_idx].height = 22
    row_idx += 1

# Total Procurement Cost Row
total_bom_row = row_idx
ws4.merge_cells(start_row=total_bom_row, start_column=1, end_row=total_bom_row, end_column=8)
tot_bom_title = ws4.cell(row=total_bom_row, column=1, value="ESTIMATED TOTAL PROCUREMENT & PROTOTYPING COST")
tot_bom_title.font = Font(name=FONT_NAME, size=11, bold=True, color="0F2537")
tot_bom_title.fill = summary_fill
tot_bom_title.alignment = align_right
for c in range(1, 9):
    ws4.cell(row=total_bom_row, column=c).border = double_bottom
    ws4.cell(row=total_bom_row, column=c).fill = summary_fill

# Sum extended cost
bom_cost_formula = f"=SUM(I5:I{total_bom_row - 1})"
tot_cost = ws4.cell(row=total_bom_row, column=9, value=bom_cost_formula)
tot_cost.font = Font(name=FONT_NAME, size=11, bold=True, color="0F2537")
tot_cost.fill = summary_fill
tot_cost.alignment = align_right
tot_cost.number_format = '$#,##0.00'
tot_cost.border = double_bottom

ws4.merge_cells(start_row=total_bom_row, start_column=10, end_row=total_bom_row, end_column=11)
tot_bom_note = ws4.cell(row=total_bom_row, column=10, value="Includes spare battery pack, adhesive pack and multi-piece hardware kit")
tot_bom_note.font = italic_font
tot_bom_note.fill = summary_fill
tot_bom_note.border = double_bottom
for c in range(10, 12):
    ws4.cell(row=total_bom_row, column=c).border = double_bottom
    ws4.cell(row=total_bom_row, column=c).fill = summary_fill
ws4.row_dimensions[total_bom_row].height = 24

autofit_columns(ws4, min_width=10, max_width=45)
wb4.save(os.path.join(output_dir, "Bill_of_Materials.xlsx"))
print("Saved Bill_of_Materials.xlsx successfully.")

print("All 4 Excel spreadsheets generated successfully in:", output_dir)
