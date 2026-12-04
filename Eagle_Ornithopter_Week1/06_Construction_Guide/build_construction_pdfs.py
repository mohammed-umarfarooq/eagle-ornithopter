import os
import re
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Preformatted
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

# Directories
guide_dir = r"c:\Users\moham\Downloads\eagle\Eagle_Ornithopter_Week1\06_Construction_Guide"

# Color Palette (Corporate Aerospace Engineering)
PRIMARY = colors.HexColor("#1B365D")    # Dark Navy
SECONDARY = colors.HexColor("#2E5B88")  # Medium Blue
ACCENT = colors.HexColor("#D9E1F2")     # Soft Ice Blue
HIGHLIGHT = colors.HexColor("#C0392B")  # Deep Crimson / Warning
BG_LIGHT = colors.HexColor("#F7F9FC")   # Light Gray Background
BG_CALLOUT = colors.HexColor("#FFF8E7") # Warm Light Yellow
TEXT_DARK = colors.HexColor("#1A1A1A")  # Off-black
TEXT_MUTED = colors.HexColor("#555555") # Gray
BORDER_COLOR = colors.HexColor("#D9D9D9")

class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas for dynamic total page counting and running headers/footers."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        page_w, page_h = letter
        margin = 36 # 0.5 in

        # Header (Pages > 1)
        if self._pageNumber > 1:
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(SECONDARY)
            doc_title = getattr(self, '_doc_title', "Eagle-Inspired Robotic Ornithopter — Construction Guide")
            self.drawString(margin, page_h - 26, doc_title.upper())
            
            self.setFont("Helvetica", 8)
            self.setFillColor(TEXT_MUTED)
            self.drawRightString(page_w - margin, page_h - 26, "WEEK 1 ENGINEERING DELIVERABLE")
            
            self.setStrokeColor(BORDER_COLOR)
            self.setLineWidth(0.6)
            self.line(margin, page_h - 30, page_w - margin, page_h - 30)

        # Footer (All pages)
        self.setStrokeColor(BORDER_COLOR)
        self.setLineWidth(0.6)
        self.line(margin, 34, page_w - margin, 34)

        self.setFont("Helvetica", 8)
        self.setFillColor(TEXT_MUTED)
        self.drawString(margin, 22, "Confidential — Eagle Ornithopter Academic Model-Making & Lab Manual")
        
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(page_w - margin, 22, page_str)
        self.restoreState()

def create_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=PRIMARY,
        spaceAfter=4,
        alignment=0
    ))
    styles.add(ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=SECONDARY,
        spaceAfter=4,
        alignment=0
    ))
    styles.add(ParagraphStyle(
        'DocMeta',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=9,
        leading=12,
        textColor=TEXT_MUTED,
        spaceAfter=12
    ))
    styles.add(ParagraphStyle(
        'Heading1Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        'Heading2Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=SECONDARY,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        'Heading3Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=12.5,
        textColor=TEXT_DARK,
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        'BodyCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=TEXT_DARK,
        spaceAfter=5
    ))
    styles.add(ParagraphStyle(
        'BulletCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=TEXT_DARK,
        leftIndent=14,
        firstLineIndent=-10,
        spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=9.5,
        textColor=TEXT_DARK
    ))
    styles.add(ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.white,
        alignment=1
    ))
    styles.add(ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=9.5,
        textColor=TEXT_DARK
    ))
    styles.add(ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=9.5,
        textColor=TEXT_DARK
    ))
    styles.add(ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=TEXT_DARK
    ))
    styles.add(ParagraphStyle(
        'CalloutHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.0,
        leading=12.0,
        textColor=HIGHLIGHT
    ))
    return styles

def clean_inline_md(text):
    """Converts inline markdown formatting (**bold**, *italic*, math, code) to ReportLab XML tags."""
    # XML escape first
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    
    # Restore bold
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    # Italic
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    # Inline code
    text = re.sub(r'`(.*?)`', r'<font face="Courier" color="#1B365D"><b>\1</b></font>', text)
    # Math inline ($...$)
    text = re.sub(r'\$(.*?)\$', r'<i>\1</i>', text)
    # Links [text](url) -> underlined blue text
    text = re.sub(r'\[(.*?)\]\(.*?\)', r'<font color="#1B365D"><u>\1</u></font>', text)
    return text

def parse_markdown_to_flowables(md_content, styles):
    flowables = []
    lines = md_content.split('\n')
    
    in_code_block = False
    code_lines = []
    
    in_table = False
    table_lines = []
    
    in_callout = False
    callout_lines = []
    callout_title = ""
    
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        stripped = line.strip()
        
        # Handle Code Block (```)
        if stripped.startswith('```'):
            if in_code_block:
                # End of code block
                in_code_block = False
                code_text = "\n".join(code_lines)
                
                # Wrap preformatted code in a soft light gray table box
                pre = Preformatted(code_text, styles['CodeStyle'])
                code_table = Table([[pre]], colWidths=[540])
                code_table.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,-1), BG_LIGHT),
                    ('BOX', (0,0), (-1,-1), 0.5, BORDER_COLOR),
                    ('TOPPADDING', (0,0), (-1,-1), 6),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                    ('LEFTPADDING', (0,0), (-1,-1), 8),
                    ('RIGHTPADDING', (0,0), (-1,-1), 8),
                ]))
                flowables.append(code_table)
                flowables.append(Spacer(1, 6))
                code_lines = []
            else:
                in_code_block = True
                code_lines = []
            idx += 1
            continue
            
        if in_code_block:
            code_lines.append(line)
            idx += 1
            continue
            
        # Handle Callout Box (> [!IMPORTANT] or > [!NOTE])
        if stripped.startswith('>'):
            callout_text = stripped[1:].strip()
            if '[!' in callout_text:
                m = re.search(r'\[!(.*?)\]', callout_text)
                if m:
                    callout_title = m.group(1).upper()
                    # Remove the [!...] part
                    callout_text = re.sub(r'\[!.*?\]', '', callout_text).strip()
            if not in_callout:
                in_callout = True
                callout_lines = []
            if callout_text:
                callout_lines.append(callout_text)
            idx += 1
            continue
        elif in_callout:
            # End of callout
            in_callout = False
            full_callout = " ".join(callout_lines)
            box_content = []
            if callout_title:
                box_content.append(Paragraph(f"<b>{callout_title}:</b>", styles['CalloutHeader']))
            box_content.append(Paragraph(clean_inline_md(full_callout), styles['CalloutText']))
            
            c_table = Table([[box_content]], colWidths=[540])
            c_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), BG_CALLOUT),
                ('BOX', (0,0), (-1,-1), 1.0, HIGHLIGHT if "IMPORTANT" in callout_title or "WARNING" in callout_title else SECONDARY),
                ('TOPPADDING', (0,0), (-1,-1), 6),
                ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                ('LEFTPADDING', (0,0), (-1,-1), 10),
                ('RIGHTPADDING', (0,0), (-1,-1), 10),
            ]))
            flowables.append(c_table)
            flowables.append(Spacer(1, 6))
            callout_lines = []
            callout_title = ""
            # Don't increment idx here; re-process current line!
            
        # Handle Tables (| col1 | col2 |)
        if stripped.startswith('|') and stripped.endswith('|'):
            if not in_table:
                in_table = True
                table_lines = []
            table_lines.append(stripped)
            idx += 1
            continue
        elif in_table:
            # End of table
            in_table = False
            # Parse table_lines
            raw_rows = []
            for t_line in table_lines:
                # Skip divider rows (|---|---|)
                if re.match(r'^\|[\s\-:]+(\|[\s\-:]+)+\|$', t_line):
                    continue
                # Split columns
                parts = [p.strip() for p in t_line.strip('|').split('|')]
                raw_rows.append(parts)
                
            if raw_rows:
                num_cols = len(raw_rows[0])
                total_w = 540.0
                col_w = total_w / num_cols
                
                # Check if first col is short (e.g., ID or Step)
                col_widths = [col_w] * num_cols
                if num_cols == 4:
                    col_widths = [45, 155, 140, 200]
                elif num_cols == 5:
                    col_widths = [60, 60, 150, 110, 160]
                elif num_cols == 7:
                    col_widths = [50, 80, 80, 70, 70, 90, 100]
                elif num_cols == 10:
                    col_widths = [54] * 10
                    
                table_data = []
                for r_idx, row in enumerate(raw_rows):
                    row_cells = []
                    for c_idx, cell_text in enumerate(row):
                        clean_t = clean_inline_md(cell_text)
                        if r_idx == 0:
                            p = Paragraph(clean_t, styles['TableHeader'])
                        else:
                            # If first column or short column, use bold
                            if c_idx == 0 and len(clean_t) < 15:
                                p = Paragraph(clean_t, styles['TableCellBold'])
                            else:
                                p = Paragraph(clean_t, styles['TableCell'])
                        row_cells.append(p)
                    table_data.append(row_cells)
                    
                t = Table(table_data, colWidths=col_widths, repeatRows=1)
                t_style = [
                    ('BACKGROUND', (0,0), (-1,0), PRIMARY),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                    ('ALIGN', (0,0), (-1,0), 'CENTER'),
                    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                    ('TOPPADDING', (0,0), (-1,-1), 4),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
                    ('LEFTPADDING', (0,0), (-1,-1), 4),
                    ('RIGHTPADDING', (0,0), (-1,-1), 4),
                    ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
                ]
                # Alternating row colors
                for r_i in range(1, len(table_data)):
                    if r_i % 2 == 0:
                        t_style.append(('BACKGROUND', (0, r_i), (-1, r_i), BG_LIGHT))
                t.setStyle(TableStyle(t_style))
                flowables.append(t)
                flowables.append(Spacer(1, 8))
            table_lines = []
            # Continue processing current line
            
        # Empty Line
        if not stripped:
            idx += 1
            continue
            
        # Horizontal Rule (---)
        if stripped in ['---', '***', '___']:
            flowables.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceBefore=6, spaceAfter=8))
            idx += 1
            continue
            
        # Document Title (# Title)
        if stripped.startswith('# '):
            flowables.append(Paragraph(clean_inline_md(stripped[2:]), styles['DocTitle']))
            idx += 1
            continue
            
        # Document Subtitle (## Subtitle)
        if stripped.startswith('## '):
            flowables.append(Paragraph(clean_inline_md(stripped[3:]), styles['DocSubTitle']))
            idx += 1
            continue
            
        # Section Heading (### Heading 1)
        if stripped.startswith('### '):
            flowables.append(Paragraph(clean_inline_md(stripped[4:]), styles['Heading1Custom']))
            flowables.append(HRFlowable(width="100%", thickness=0.8, color=SECONDARY, spaceBefore=2, spaceAfter=6))
            idx += 1
            continue
            
        # Subsection Heading (#### Heading 2)
        if stripped.startswith('#### '):
            flowables.append(Paragraph(clean_inline_md(stripped[5:]), styles['Heading2Custom']))
            idx += 1
            continue
            
        # Sub-subsection (##### Heading 3)
        if stripped.startswith('##### '):
            flowables.append(Paragraph(clean_inline_md(stripped[6:]), styles['Heading3Custom']))
            idx += 1
            continue
            
        # Bullet list (* or -)
        if stripped.startswith('* ') or stripped.startswith('- '):
            bullet_text = stripped[2:]
            flowables.append(Paragraph(f"&bull; {clean_inline_md(bullet_text)}", styles['BulletCustom']))
            idx += 1
            continue
            
        # Numbered list (1. or 2.)
        m_num = re.match(r'^(\d+\.|\d+\.\d+\.?)\s+(.*)$', stripped)
        if m_num:
            prefix = m_num.group(1)
            item_text = m_num.group(2)
            flowables.append(Paragraph(f"<b>{prefix}</b> {clean_inline_md(item_text)}", styles['BulletCustom']))
            idx += 1
            continue
            
        # Regular Body Paragraph
        flowables.append(Paragraph(clean_inline_md(stripped), styles['BodyCustom']))
        idx += 1
        
    return flowables

def build_pdf_document(md_filename, pdf_filename, doc_title):
    md_path = os.path.join(guide_dir, md_filename)
    pdf_path = os.path.join(guide_dir, pdf_filename)
    
    print(f"Compiling {md_filename} -> {pdf_filename}...")
    with open(md_path, 'r', encoding='utf-8') as f:
        md_text = f.read()
        
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    
    styles = create_styles()
    flowables = parse_markdown_to_flowables(md_text, styles)
    
    # Store title on custom canvas class
    NumberedCanvas._doc_title = doc_title
    
    doc.build(flowables, canvasmaker=NumberedCanvas)
    print(f"Successfully generated {pdf_filename} ({os.path.getsize(pdf_path)} bytes).")

if __name__ == "__main__":
    docs = [
        ("MODEL_ASSEMBLY_GUIDE.md", "Model_Assembly_Guide.pdf", "Eagle Ornithopter — Model Assembly Guide"),
        ("COMPONENT_IDENTIFICATION.md", "Component_Identification.pdf", "Eagle Ornithopter — Component Identification Catalog"),
        ("CONSTRUCTION_SEQUENCE.md", "Construction_Sequence.pdf", "Eagle Ornithopter — Construction Sequence Guide"),
    ]
    for md, pdf, title in docs:
        build_pdf_document(md, pdf, title)
    print("All construction guides successfully compiled to PDF!")
