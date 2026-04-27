import streamlit as st
import google.generativeai as genai
import json
import io
import os
from datetime import datetime

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Testing Strategy Generator",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    #MainMenu, footer, header { visibility: hidden; }
    .stApp { background: #0D0D12; }
    section[data-testid="stSidebar"] { background: #14141C; border-right: 1px solid rgba(124,111,255,0.15); }
    .stButton > button { background: #7C6FFF; color: white; border: none; border-radius: 8px; font-weight: 700; padding: 10px 20px; width: 100%; transition: opacity .15s; }
    .stButton > button:hover { opacity: .88; background: #7C6FFF; color: white; }
    .stDownloadButton > button { border: 1px solid rgba(124,111,255,0.3); background: transparent; color: #9B95FF; border-radius: 8px; transition: all .15s; }
    .stDownloadButton > button:hover { background: rgba(124,111,255,0.1); color: #9B95FF; }
    .metric-card { background: #1A1A26; border: 1px solid rgba(124,111,255,0.15); border-radius: 10px; padding: 1rem; text-align: center; }
    .metric-val { font-size: 24px; font-weight: 800; color: #7C6FFF; }
    .metric-lbl { font-size: 11px; color: #8A87B0; text-transform: uppercase; letter-spacing: .06em; }
    div[data-testid="stExpander"] { border: 1px solid rgba(124,111,255,0.15) !important; border-radius: 10px !important; }
    .stTabs [data-baseweb="tab"] { font-weight: 600; }
    .stTabs [data-baseweb="tab-highlight"] { background: #7C6FFF; }
    .stAlert { border-radius: 8px; }
    .block-container { padding-top: 1.5rem; }
</style>
""", unsafe_allow_html=True)

# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are a senior QA architect with 20+ years of experience across all project types including web, API, mobile, data pipelines, and enterprise systems.

Generate a comprehensive, professional testing strategy as valid JSON. Return ONLY valid JSON with no markdown fences, no preamble, no explanation.

Use this exact schema:
{
  "projectTitle": "string",
  "version": "1.0",
  "date": "string like Q2 2026",
  "projectType": "string",
  "methodology": "string",
  "riskLevel": "string",
  "executiveSummary": "3 paragraph summary covering purpose, approach, and key risks",
  "scope": {
    "inScope": ["5-6 specific items"],
    "outOfScope": ["3-4 specific items"]
  },
  "testLevels": [
    {
      "name": "Unit Testing",
      "objective": "clear objective",
      "approach": "specific approach for this project",
      "tools": ["tool1", "tool2"],
      "coverage": "target like 80%",
      "responsible": "role"
    }
  ],
  "testTypes": [
    {
      "type": "string",
      "description": "specific description",
      "priority": "High|Medium|Low",
      "tools": ["tool1"],
      "approach": "specific approach"
    }
  ],
  "riskMatrix": [
    {
      "risk": "specific risk",
      "likelihood": "High|Medium|Low",
      "impact": "High|Medium|Low",
      "mitigation": "specific mitigation strategy"
    }
  ],
  "entryExitCriteria": {
    "entry": ["4-5 specific criteria"],
    "exit": ["4-5 specific criteria"]
  },
  "automationStrategy": {
    "approach": "detailed approach",
    "framework": "specific framework",
    "tools": ["tool1", "tool2", "tool3"],
    "scope": ["area1", "area2", "area3", "area4"],
    "coverage": "target percentage",
    "ciCd": "CI/CD integration approach"
  },
  "defectManagement": {
    "process": "defect lifecycle description",
    "severities": ["Critical: definition", "High: definition", "Medium: definition", "Low: definition"],
    "tools": ["tool1"],
    "sla": ["Critical: resolution time", "High: resolution time", "Medium: resolution time"]
  },
  "environments": [
    {"name": "DEV", "purpose": "string", "owner": "string", "refreshCycle": "string"},
    {"name": "QA", "purpose": "string", "owner": "string", "refreshCycle": "string"},
    {"name": "UAT", "purpose": "string", "owner": "string", "refreshCycle": "string"},
    {"name": "PROD", "purpose": "string", "owner": "string", "refreshCycle": "string"}
  ],
  "timeline": [
    {
      "phase": "Phase 1 — Planning & Setup",
      "duration": "1 week",
      "activities": ["activity1", "activity2", "activity3"],
      "deliverables": ["deliverable1", "deliverable2"]
    }
  ],
  "metrics": [
    {"metric": "Test Coverage", "target": "85%", "measurement": "how measured"},
    {"metric": "Defect Detection Rate", "target": "95%", "measurement": "how measured"},
    {"metric": "Automation Coverage", "target": "70%", "measurement": "how measured"},
    {"metric": "Test Pass Rate", "target": "98%", "measurement": "how measured"},
    {"metric": "Critical Defects in Production", "target": "0", "measurement": "how measured"},
    {"metric": "Mean Time to Detect", "target": "< 24hrs", "measurement": "how measured"}
  ],
  "recommendations": [
    "specific recommendation 1",
    "specific recommendation 2",
    "specific recommendation 3",
    "specific recommendation 4",
    "specific recommendation 5"
  ]
}

Be specific and practical. Use tools relevant to the actual tech stack mentioned. Tailor everything to the project type and risk level."""

# ── Helpers ───────────────────────────────────────────────────────────────────
def priority_emoji(p):
    return {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(p, "⚪")

def risk_color(r):
    return {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(r, "⚪")


# ── Generate strategy ─────────────────────────────────────────────────────────
def generate_strategy(prompt: str, api_key: str) -> dict:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        generation_config={
            "temperature": 0.3,
            "max_output_tokens": 4000,
            "response_mime_type": "application/json",
        }
    )
    full_prompt = f"{SYSTEM_PROMPT}\n\nNow generate the strategy for:\n\n{prompt}"
    response = model.generate_content(full_prompt)
    text = response.text.strip()
    text = text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)


# ── EXPORT: Real DOCX ────────────────────────────────────────────────────────
def export_docx(s: dict) -> bytes:
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1.2)
        section.right_margin = Inches(1.2)

    # Styles
    style = doc.styles['Normal']
    style.font.name = 'Arial'
    style.font.size = Pt(10.5)

    def h1(text):
        p = doc.add_heading(text, level=1)
        p.runs[0].font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)
        p.runs[0].font.size = Pt(18)
        return p

    def h2(text):
        p = doc.add_heading(text, level=2)
        p.runs[0].font.color.rgb = RGBColor(0x7C, 0x6F, 0xFF)
        p.runs[0].font.size = Pt(13)
        return p

    def h3(text):
        p = doc.add_heading(text, level=3)
        p.runs[0].font.size = Pt(11)
        return p

    def body(text):
        p = doc.add_paragraph(text)
        p.paragraph_format.space_after = Pt(6)
        return p

    def bullet(text):
        p = doc.add_paragraph(text, style='List Bullet')
        p.paragraph_format.space_after = Pt(3)
        return p

    def add_table(headers, rows, col_widths=None):
        table = doc.add_table(rows=1, cols=len(headers))
        table.style = 'Table Grid'
        hdr_row = table.rows[0]
        for i, h in enumerate(headers):
            cell = hdr_row.cells[i]
            cell.text = h
            cell.paragraphs[0].runs[0].font.bold = True
            cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            cell.paragraphs[0].runs[0].font.size = Pt(9)
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            shd = OxmlElement('w:shd')
            shd.set(qn('w:fill'), '7C6FFF')
            shd.set(qn('w:val'), 'clear')
            tcPr.append(shd)
        for row_data in rows:
            row = table.add_row()
            for i, val in enumerate(row_data):
                row.cells[i].text = str(val)
                row.cells[i].paragraphs[0].runs[0].font.size = Pt(9)
        doc.add_paragraph()
        return table

    # Cover
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(f"Testing Strategy Document\n{s.get('projectTitle','')}")
    run.font.size = Pt(22)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run(f"Version {s.get('version','1.0')}  |  {s.get('date','')}  |  Risk: {s.get('riskLevel','')}")
    meta.runs[0].font.color.rgb = RGBColor(0x7A, 0x78, 0xA0)
    doc.add_paragraph()

    # Executive Summary
    h2("Executive Summary")
    body(s.get('executiveSummary', ''))

    # Scope
    h2("Scope")
    h3("In Scope")
    for item in s.get('scope', {}).get('inScope', []):
        bullet(item)
    h3("Out of Scope")
    for item in s.get('scope', {}).get('outOfScope', []):
        bullet(item)

    # Test Levels
    h2("Test Levels")
    add_table(
        ["Level", "Objective", "Approach", "Tools", "Coverage", "Responsible"],
        [[l['name'], l.get('objective',''), l.get('approach',''), ', '.join(l.get('tools',[])), l.get('coverage',''), l.get('responsible','')] for l in s.get('testLevels', [])]
    )

    # Test Types
    h2("Test Types")
    add_table(
        ["Type", "Priority", "Description", "Tools"],
        [[t['type'], t.get('priority',''), t.get('description',''), ', '.join(t.get('tools',[]))] for t in s.get('testTypes', [])]
    )

    # Risk Matrix
    h2("Risk Matrix")
    add_table(
        ["Risk", "Likelihood", "Impact", "Mitigation"],
        [[r['risk'], r.get('likelihood',''), r.get('impact',''), r.get('mitigation','')] for r in s.get('riskMatrix', [])]
    )

    # Entry / Exit Criteria
    h2("Entry & Exit Criteria")
    h3("Entry Criteria")
    for c in s.get('entryExitCriteria', {}).get('entry', []):
        bullet(c)
    h3("Exit Criteria")
    for c in s.get('entryExitCriteria', {}).get('exit', []):
        bullet(c)

    # Automation
    h2("Automation Strategy")
    auto = s.get('automationStrategy', {})
    body(f"Framework: {auto.get('framework','')}")
    body(f"Coverage Target: {auto.get('coverage','')}")
    body(auto.get('approach',''))
    body(f"Tools: {', '.join(auto.get('tools',[]))}")
    body(f"CI/CD: {auto.get('ciCd','')}")
    h3("Automation Scope")
    for sc in auto.get('scope', []):
        bullet(sc)

    # Defect Management
    h2("Defect Management")
    dm = s.get('defectManagement', {})
    body(dm.get('process', ''))
    h3("Severity Levels")
    for sv in dm.get('severities', []):
        bullet(sv)
    h3("SLA")
    for sl in dm.get('sla', []):
        bullet(sl)

    # Environments
    h2("Test Environments")
    add_table(
        ["Environment", "Purpose", "Owner", "Refresh Cycle"],
        [[e['name'], e.get('purpose',''), e.get('owner',''), e.get('refreshCycle','')] for e in s.get('environments', [])]
    )

    # Timeline
    h2("Test Timeline")
    add_table(
        ["Phase", "Duration", "Activities", "Deliverables"],
        [[p['phase'], p['duration'], '\n'.join(p.get('activities',[])), '\n'.join(p.get('deliverables',[]))] for p in s.get('timeline', [])]
    )

    # Metrics
    h2("Quality Metrics")
    add_table(
        ["Metric", "Target", "How Measured"],
        [[m['metric'], m['target'], m.get('measurement','')] for m in s.get('metrics', [])]
    )

    # Recommendations
    h2("Recommendations")
    for i, r in enumerate(s.get('recommendations', []), 1):
        bullet(f"{i}. {r}")

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()


# ── EXPORT: Real XLSX ─────────────────────────────────────────────────────────
def export_xlsx(s: dict) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, GradientFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    wb.remove(wb.active)

    PURPLE = "7C6FFF"
    WHITE  = "FFFFFF"
    LIGHT  = "F0EEFF"
    DARK   = "1A1A2E"
    RED    = "FF6B6B"
    GREEN  = "3DD68C"
    AMBER  = "FFB347"

    thin = Side(style='thin', color='DDDDDD')
    borders = Border(left=thin, right=thin, top=thin, bottom=thin)

    def hdr_style(cell, bg=PURPLE, fg=WHITE):
        cell.fill = PatternFill("solid", fgColor=bg)
        cell.font = Font(bold=True, color=fg, name='Arial', size=9)
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = borders

    def data_style(cell, bold=False, color=None, align='left', wrap=False):
        cell.font = Font(bold=bold, color=color or "1A1A2E", name='Arial', size=9)
        cell.alignment = Alignment(horizontal=align, vertical='center', wrap_text=wrap)
        cell.border = borders
        cell.fill = PatternFill("solid", fgColor="FAFAFA")

    def alt_style(cell, bold=False):
        cell.font = Font(bold=bold, color="1A1A2E", name='Arial', size=9)
        cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        cell.border = borders
        cell.fill = PatternFill("solid", fgColor=LIGHT)

    def make_sheet(title, headers, rows, col_widths):
        ws = wb.create_sheet(title)
        # Title row
        ws.merge_cells(f'A1:{get_column_letter(len(headers))}1')
        ws['A1'] = title
        ws['A1'].font = Font(bold=True, size=12, color=WHITE, name='Arial')
        ws['A1'].fill = PatternFill("solid", fgColor=DARK)
        ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 28
        # Header row
        for ci, h in enumerate(headers, 1):
            cell = ws.cell(2, ci, h)
            hdr_style(cell)
        ws.row_dimensions[2].height = 22
        # Data rows
        for ri, row in enumerate(rows, 3):
            for ci, val in enumerate(row, 1):
                cell = ws.cell(ri, ci, str(val))
                if ri % 2 == 0:
                    alt_style(cell)
                else:
                    data_style(cell, wrap=True)
            ws.row_dimensions[ri].height = 40
        # Column widths
        for ci, w in enumerate(col_widths, 1):
            ws.column_dimensions[get_column_letter(ci)].width = w
        ws.freeze_panes = 'A3'
        return ws

    # Sheet 1: Overview
    ws0 = wb.create_sheet("Overview", 0)
    ws0.merge_cells('A1:D1')
    ws0['A1'] = f"Testing Strategy: {s.get('projectTitle','')}"
    ws0['A1'].font = Font(bold=True, size=16, color=WHITE, name='Arial')
    ws0['A1'].fill = PatternFill("solid", fgColor=DARK)
    ws0['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws0.row_dimensions[1].height = 36

    meta = [
        ("Project", s.get('projectTitle','')),
        ("Version", s.get('version','1.0')),
        ("Date", s.get('date','')),
        ("Type", s.get('projectType','')),
        ("Methodology", s.get('methodology','')),
        ("Risk Level", s.get('riskLevel','')),
    ]
    for ri, (k, v) in enumerate(meta, 2):
        ws0.cell(ri, 1, k).font = Font(bold=True, name='Arial', size=10)
        ws0.cell(ri, 1).fill = PatternFill("solid", fgColor=LIGHT)
        ws0.cell(ri, 2, v).font = Font(name='Arial', size=10)
        ws0.cell(ri, 2).alignment = Alignment(wrap_text=True)

    ws0.column_dimensions['A'].width = 22
    ws0.column_dimensions['B'].width = 50

    # Summary section
    ws0.cell(9, 1, "Executive Summary").font = Font(bold=True, size=11, color=PURPLE, name='Arial')
    ws0.merge_cells('A10:D16')
    ws0['A10'] = s.get('executiveSummary', '')
    ws0['A10'].font = Font(name='Arial', size=9)
    ws0['A10'].alignment = Alignment(wrap_text=True, vertical='top')

    # Metrics quick view
    ws0.cell(18, 1, "Key Metrics").font = Font(bold=True, size=11, color=PURPLE, name='Arial')
    for ri, m in enumerate(s.get('metrics', []), 19):
        ws0.cell(ri, 1, m['metric']).font = Font(name='Arial', size=9)
        ws0.cell(ri, 2, m['target']).font = Font(bold=True, color=PURPLE, name='Arial', size=10)

    ws0.column_dimensions['C'].width = 20
    ws0.column_dimensions['D'].width = 20

    # Sheet 2: Test Levels
    make_sheet("Test Levels",
        ["Level", "Objective", "Approach", "Tools", "Coverage", "Responsible"],
        [[l['name'], l.get('objective',''), l.get('approach',''), ', '.join(l.get('tools',[])), l.get('coverage',''), l.get('responsible','')] for l in s.get('testLevels',[])],
        [20, 35, 35, 25, 12, 18])

    # Sheet 3: Test Types
    make_sheet("Test Types",
        ["Test Type", "Priority", "Description", "Tools", "Approach"],
        [[t['type'], t.get('priority',''), t.get('description',''), ', '.join(t.get('tools',[])), t.get('approach','')] for t in s.get('testTypes',[])],
        [22, 12, 40, 25, 35])

    # Sheet 4: Risk Matrix
    ws_risk = make_sheet("Risk Matrix",
        ["Risk", "Likelihood", "Impact", "Mitigation"],
        [[r['risk'], r.get('likelihood',''), r.get('impact',''), r.get('mitigation','')] for r in s.get('riskMatrix',[])],
        [35, 14, 14, 45])

    # Colour risk cells
    risk_colors = {"High": RED, "Medium": AMBER, "Low": GREEN}
    for row in ws_risk.iter_rows(min_row=3, max_col=3):
        for cell in row[1:3]:
            val = str(cell.value or '')
            if val in risk_colors:
                cell.fill = PatternFill("solid", fgColor=risk_colors[val])
                cell.font = Font(bold=True, color=WHITE, name='Arial', size=9)

    # Sheet 5: Timeline
    make_sheet("Timeline",
        ["Phase", "Duration", "Activities", "Deliverables"],
        [[p['phase'], p['duration'], '\n'.join(p.get('activities',[])), '\n'.join(p.get('deliverables',[]))] for p in s.get('timeline',[])],
        [30, 12, 45, 35])

    # Sheet 6: Automation Strategy
    ws_auto = wb.create_sheet("Automation")
    ws_auto['A1'] = "Automation Strategy"
    ws_auto['A1'].font = Font(bold=True, size=14, color=WHITE, name='Arial')
    ws_auto['A1'].fill = PatternFill("solid", fgColor=DARK)
    auto = s.get('automationStrategy', {})
    fields = [("Framework", auto.get('framework','')), ("Coverage Target", auto.get('coverage','')), ("CI/CD", auto.get('ciCd','')), ("Approach", auto.get('approach',''))]
    for ri, (k, v) in enumerate(fields, 2):
        ws_auto.cell(ri, 1, k).font = Font(bold=True, name='Arial', size=10)
        ws_auto.cell(ri, 1).fill = PatternFill("solid", fgColor=LIGHT)
        ws_auto.cell(ri, 2, v).font = Font(name='Arial', size=9)
        ws_auto.cell(ri, 2).alignment = Alignment(wrap_text=True)
    ws_auto.cell(7, 1, "Tools").font = Font(bold=True, name='Arial', size=10)
    ws_auto.cell(7, 2, ', '.join(auto.get('tools',[]))).font = Font(name='Arial', size=9)
    ws_auto.cell(9, 1, "Automation Scope").font = Font(bold=True, size=11, color=PURPLE, name='Arial')
    for ri, sc in enumerate(auto.get('scope',[]), 10):
        ws_auto.cell(ri, 1, f"• {sc}").font = Font(name='Arial', size=9)
    ws_auto.column_dimensions['A'].width = 25
    ws_auto.column_dimensions['B'].width = 60

    # Sheet 7: Defect Management
    ws_def = wb.create_sheet("Defect Management")
    ws_def['A1'] = "Defect Management"
    ws_def['A1'].font = Font(bold=True, size=14, color=WHITE, name='Arial')
    ws_def['A1'].fill = PatternFill("solid", fgColor=DARK)
    dm = s.get('defectManagement', {})
    ws_def.cell(2, 1, "Process").font = Font(bold=True, name='Arial', size=10)
    ws_def.cell(2, 2, dm.get('process','')).font = Font(name='Arial', size=9)
    ws_def.cell(2, 2).alignment = Alignment(wrap_text=True)
    ws_def.cell(4, 1, "Severity Levels").font = Font(bold=True, size=11, color=PURPLE, name='Arial')
    for ri, sv in enumerate(dm.get('severities',[]), 5):
        ws_def.cell(ri, 1, sv).font = Font(name='Arial', size=9)
        ws_def.cell(ri, 1).alignment = Alignment(wrap_text=True)
    ws_def.cell(10, 1, "SLA").font = Font(bold=True, size=11, color=PURPLE, name='Arial')
    for ri, sl in enumerate(dm.get('sla',[]), 11):
        ws_def.cell(ri, 1, sl).font = Font(name='Arial', size=9)
    ws_def.column_dimensions['A'].width = 70

    # Sheet 8: Environments
    make_sheet("Environments",
        ["Environment", "Purpose", "Owner", "Refresh Cycle"],
        [[e['name'], e.get('purpose',''), e.get('owner',''), e.get('refreshCycle','')] for e in s.get('environments',[])],
        [18, 45, 22, 22])

    # Sheet 9: Metrics
    make_sheet("Quality Metrics",
        ["Metric", "Target", "How Measured"],
        [[m['metric'], m['target'], m.get('measurement','')] for m in s.get('metrics',[])],
        [30, 14, 50])

    # Sheet 10: Recommendations
    ws_rec = wb.create_sheet("Recommendations")
    ws_rec['A1'] = "Recommendations"
    ws_rec['A1'].font = Font(bold=True, size=14, color=WHITE, name='Arial')
    ws_rec['A1'].fill = PatternFill("solid", fgColor=DARK)
    for ri, r in enumerate(s.get('recommendations',[]), 2):
        ws_rec.cell(ri, 1, ri-1).font = Font(bold=True, color=PURPLE, name='Arial', size=10)
        ws_rec.cell(ri, 2, r).font = Font(name='Arial', size=10)
        ws_rec.cell(ri, 2).alignment = Alignment(wrap_text=True)
        ws_rec.row_dimensions[ri].height = 36
    ws_rec.column_dimensions['A'].width = 6
    ws_rec.column_dimensions['B'].width = 80

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()


# ── EXPORT: PDF via HTML ──────────────────────────────────────────────────────
def export_pdf_html(s: dict) -> bytes:
    """Generate a clean HTML that renders well when printed to PDF"""
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:Arial,sans-serif;font-size:10pt;color:#1a1a2e;padding:20mm 25mm}}
h1{{font-size:20pt;color:#1a1a2e;border-bottom:3px solid #7C6FFF;padding-bottom:8px;margin-bottom:6px}}
h2{{font-size:13pt;color:#7C6FFF;margin:20px 0 8px;border-left:4px solid #7C6FFF;padding-left:10px}}
h3{{font-size:11pt;margin:12px 0 5px}}
p{{font-size:10pt;line-height:1.6;margin-bottom:8px;color:#333}}
li{{font-size:10pt;line-height:1.6;color:#333;margin-bottom:3px}}
ul,ol{{padding-left:18px;margin-bottom:10px}}
table{{width:100%;border-collapse:collapse;margin:8px 0 16px;font-size:9pt;page-break-inside:avoid}}
th{{background:#7C6FFF;color:#fff;padding:7px 9px;text-align:left;font-weight:700}}
td{{padding:6px 9px;border:1px solid #ddd;vertical-align:top}}
tr:nth-child(even) td{{background:#f8f7ff}}
.cover{{text-align:center;padding:40px 0 30px;border-bottom:4px solid #7C6FFF;margin-bottom:28px;page-break-after:avoid}}
.badge{{background:#7C6FFF;color:#fff;font-size:9pt;padding:3px 12px;border-radius:20px;display:inline-block;margin-bottom:10px}}
.meta{{color:#666;font-size:10pt;margin-top:6px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:14px}}
.box{{background:#f8f7ff;border:1px solid #e0dcff;border-radius:6px;padding:10px 12px}}
.box-title{{font-size:9pt;font-weight:700;text-transform:uppercase;letter-spacing:.05em;margin-bottom:6px}}
.metrics-g{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:14px}}
.met-b{{background:#f8f7ff;border:1px solid #e0dcff;border-radius:6px;padding:10px;text-align:center}}
.met-v{{font-size:16pt;font-weight:800;color:#7C6FFF;display:block}}
.met-l{{font-size:9pt;display:block;margin-top:2px}}
@media print{{.no-print{{display:none}}}}
</style></head><body>
<div class="cover">
  <div class="badge">TESTING STRATEGY</div>
  <h1>{s.get('projectTitle','')}</h1>
  <div class="meta">Version {s.get('version','1.0')} &nbsp;·&nbsp; {s.get('date','')} &nbsp;·&nbsp; {s.get('projectType','')} &nbsp;·&nbsp; Risk: {s.get('riskLevel','')}</div>
</div>

<h2>Executive Summary</h2>
<p>{s.get('executiveSummary','').replace(chr(10),'</p><p>')}</p>

<h2>Scope</h2>
<div class="grid">
  <div class="box"><div class="box-title" style="color:#2e7d32">In Scope</div><ul>{''.join(f'<li>{i}</li>' for i in s.get('scope',{}).get('inScope',[]))}</ul></div>
  <div class="box"><div class="box-title" style="color:#c62828">Out of Scope</div><ul>{''.join(f'<li>{i}</li>' for i in s.get('scope',{}).get('outOfScope',[]))}</ul></div>
</div>

<h2>Test Levels</h2>
<table><tr><th>Level</th><th>Objective</th><th>Tools</th><th>Coverage</th><th>Responsible</th></tr>
{''.join(f"<tr><td><strong>{l['name']}</strong></td><td>{l.get('objective','')}</td><td>{', '.join(l.get('tools',[]))}</td><td>{l.get('coverage','')}</td><td>{l.get('responsible','')}</td></tr>" for l in s.get('testLevels',[]))}
</table>

<h2>Risk Matrix</h2>
<table><tr><th>Risk</th><th>Likelihood</th><th>Impact</th><th>Mitigation</th></tr>
{''.join(f"<tr><td>{r['risk']}</td><td>{r.get('likelihood','')}</td><td>{r.get('impact','')}</td><td>{r.get('mitigation','')}</td></tr>" for r in s.get('riskMatrix',[]))}
</table>

<h2>Quality Metrics</h2>
<div class="metrics-g">
{''.join(f'<div class="met-b"><span class="met-v">{m["target"]}</span><span class="met-l">{m["metric"]}</span></div>' for m in s.get('metrics',[]))}
</div>

<h2>Automation Strategy</h2>
<p><strong>Framework:</strong> {s.get('automationStrategy',{}).get('framework','')} &nbsp;·&nbsp; <strong>Coverage:</strong> {s.get('automationStrategy',{}).get('coverage','')}</p>
<p>{s.get('automationStrategy',{}).get('approach','')}</p>
<p><strong>Tools:</strong> {', '.join(s.get('automationStrategy',{}).get('tools',[]))}</p>

<h2>Timeline</h2>
<table><tr><th>Phase</th><th>Duration</th><th>Deliverables</th></tr>
{''.join(f"<tr><td><strong>{p['phase']}</strong></td><td>{p['duration']}</td><td>{', '.join(p.get('deliverables',[]))}</td></tr>" for p in s.get('timeline',[]))}
</table>

<h2>Recommendations</h2>
<ol>{''.join(f'<li>{r}</li>' for r in s.get('recommendations',[]))}</ol>

</body></html>"""
    return html.encode('utf-8')


# ── EXPORT: Markdown ──────────────────────────────────────────────────────────
def export_markdown(s: dict) -> str:
    md = f"# Testing Strategy: {s.get('projectTitle','')}\n\n"
    md += f"**Version:** {s.get('version','1.0')} | **Date:** {s.get('date','')} | **Risk:** {s.get('riskLevel','')}\n\n---\n\n"
    md += f"## Executive Summary\n\n{s.get('executiveSummary','')}\n\n"
    md += "## Scope\n\n### In Scope\n"
    md += '\n'.join(f"- {i}" for i in s.get('scope',{}).get('inScope',[]))
    md += "\n\n### Out of Scope\n"
    md += '\n'.join(f"- {i}" for i in s.get('scope',{}).get('outOfScope',[]))
    md += "\n\n## Test Levels\n\n"
    for l in s.get('testLevels',[]):
        md += f"### {l['name']}\n"
        md += f"- **Objective:** {l.get('objective','')}\n"
        md += f"- **Approach:** {l.get('approach','')}\n"
        md += f"- **Tools:** {', '.join(l.get('tools',[]))}\n"
        md += f"- **Coverage:** {l.get('coverage','')}\n"
        md += f"- **Responsible:** {l.get('responsible','')}\n\n"
    md += "## Risk Matrix\n\n| Risk | Likelihood | Impact | Mitigation |\n|------|-----------|--------|------------|\n"
    for r in s.get('riskMatrix',[]):
        md += f"| {r['risk']} | {r.get('likelihood','')} | {r.get('impact','')} | {r.get('mitigation','')} |\n"
    md += "\n## Quality Metrics\n\n| Metric | Target | Measurement |\n|--------|--------|-------------|\n"
    for m in s.get('metrics',[]):
        md += f"| {m['metric']} | {m['target']} | {m.get('measurement','')} |\n"
    md += "\n## Recommendations\n\n"
    md += '\n'.join(f"{i+1}. {r}" for i, r in enumerate(s.get('recommendations',[])))
    return md


# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧪 Testing Strategy Generator")
    st.markdown("---")

    api_key = st.secrets.get("GOOGLE_API_KEY", "") or st.text_input(
        "Google API Key",
        type="password",
        help="Get yours FREE at aistudio.google.com",
        placeholder="AIza..."
    )

    st.markdown("---")
    st.markdown("### Input method")
    input_method = st.radio(
        "How to create strategy",
        ["📝 Describe project", "📄 Upload document", "💬 Guided questions"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### Export formats")
    st.markdown("After generating, export to:")
    st.markdown("- 📘 Word (.docx) — real python-docx")
    st.markdown("- 📗 Excel (.xlsx) — real openpyxl, 10 sheets")
    st.markdown("- 📕 PDF — print-ready HTML")
    st.markdown("- 📓 Markdown — for Confluence/Notion")
    st.markdown("- 📦 JSON — raw data")

    st.markdown("---")
    st.caption("Powered by Google Gemini · Free tier available")


# ── MAIN ──────────────────────────────────────────────────────────────────────
st.title("🧪 Testing Strategy Generator")
st.caption("AI-generated, professional-grade testing strategies in seconds")

# ── INPUT: Describe ───────────────────────────────────────────────────────────
if "📝 Describe" in input_method:
    col1, col2 = st.columns(2)
    with col1:
        project_name = st.text_input("Project name *", placeholder="e.g. Customer Portal v2.0")
        project_type = st.selectbox("Project type", [
            "Web Application", "API / Microservices", "Mobile App",
            "Data Pipeline / ETL", "Desktop Application", "Mixed / Enterprise Platform"
        ])
        methodology = st.selectbox("Methodology", [
            "Agile / Scrum", "Waterfall", "SAFe / Scaled Agile", "Kanban", "DevOps / CI-CD"
        ])
        risk_level = st.selectbox("Risk level", ["Low", "Medium", "High", "Critical"])
    with col2:
        tech_stack = st.text_input("Tech stack", placeholder="e.g. React, Node.js, PostgreSQL, AWS")
        team_size = st.text_input("Team size", placeholder="e.g. 5 devs, 2 QA, 1 PM")
        timeline = st.text_input("Timeline", placeholder="e.g. 6 months, Q3 2026 go-live")
        compliance = st.text_input("Compliance requirements", placeholder="e.g. GDPR, PCI-DSS, HIPAA")
        automation_existing = st.selectbox("Existing automation?", ["None", "Partial", "Comprehensive"])

    description = st.text_area(
        "Project description *",
        height=150,
        placeholder="What does the system do? Key features, users, integrations, business criticality, known risks..."
    )
    additional = st.text_area("Additional context", height=80, placeholder="Constraints, previous failures, specific concerns...")

    prompt = f"""Generate a testing strategy for:
Project Name: {project_name}
Type: {project_type}
Description: {description}
Tech Stack: {tech_stack or 'Not specified'}
Team: {team_size or 'Not specified'}
Timeline: {timeline or 'Not specified'}
Methodology: {methodology}
Risk Level: {risk_level}
Compliance: {compliance or 'None'}
Existing Automation: {automation_existing}
Additional: {additional or 'None'}"""

    can_generate = bool(project_name and description)


# ── INPUT: Upload ─────────────────────────────────────────────────────────────
elif "📄 Upload" in input_method:
    uploaded = st.file_uploader(
        "Upload your spec, requirements doc, or any project document",
        type=["txt", "md", "pdf", "docx", "doc", "csv"],
        help="The document content will be sent to Claude to generate the strategy"
    )
    additional_ctx = st.text_area("Additional context", height=100,
        placeholder="Anything to add beyond the document — team, timeline, constraints...")

    doc_text = ""
    if uploaded:
        if uploaded.name.endswith(('.txt', '.md', '.csv')):
            doc_text = uploaded.read().decode('utf-8', errors='ignore')
        elif uploaded.name.endswith('.pdf'):
            try:
                import pdfplumber
                with pdfplumber.open(uploaded) as pdf:
                    doc_text = '\n'.join(p.extract_text() or '' for p in pdf.pages)
            except:
                doc_text = uploaded.read().decode('utf-8', errors='ignore')
        elif uploaded.name.endswith(('.docx', '.doc')):
            try:
                import docx2txt
                doc_text = docx2txt.process(uploaded)
            except:
                doc_text = "Document uploaded — extract key requirements and generate strategy."
        st.success(f"✅ Loaded: {uploaded.name} ({len(doc_text):,} characters)")
        if doc_text:
            with st.expander("Preview document content"):
                st.text(doc_text[:2000] + ("..." if len(doc_text) > 2000 else ""))

    prompt = f"Generate a testing strategy based on this document:\n\n{doc_text[:8000]}\n\nAdditional context: {additional_ctx or 'None'}"
    can_generate = bool(uploaded and doc_text)


# ── INPUT: Guided Q&A ─────────────────────────────────────────────────────────
else:
    st.markdown("#### Answer these questions to build your strategy")
    qa = {}
    col1, col2 = st.columns(2)
    with col1:
        qa['name'] = st.text_input("1. Project name", placeholder="e.g. Payment Processing API")
        qa['type'] = st.selectbox("2. Project type", [
            "Web Application", "API / Microservices", "Mobile App",
            "Data Pipeline / ETL", "Desktop Application", "Mixed / Enterprise"
        ])
        qa['meth'] = st.selectbox("3. Development methodology", [
            "Agile / Scrum", "Waterfall", "SAFe", "Kanban", "DevOps"
        ])
        qa['risk'] = st.selectbox("4. Risk level", [
            "Low — internal tool", "Medium — customer-facing", "High — business-critical", "Critical — regulated/safety"
        ])
        qa['comp'] = st.selectbox("5. Compliance requirements", [
            "None", "GDPR", "PCI-DSS", "ISO 27001", "HIPAA", "FCA / Financial", "SOX", "Multiple"
        ])
    with col2:
        qa['tech'] = st.text_input("6. Technology stack", placeholder="React, Node.js, PostgreSQL, AWS")
        qa['team'] = st.text_input("7. Team setup", placeholder="5 developers, 2 QA, 1 PM")
        qa['tl'] = st.text_input("8. Timeline", placeholder="6 months, Q3 2026 launch")
        qa['auto'] = st.selectbox("9. Existing test automation?", ["None", "Partial", "Comprehensive"])
        qa['env'] = st.selectbox("10. Environments", [
            "DEV + QA + UAT + PROD", "DEV + STAGING + PROD", "DEV + PROD only"
        ])
    qa['desc'] = st.text_area("11. Project description *", height=120,
        placeholder="What does it do? Key features, users, integrations, known risks...")

    prompt = f"""Generate a testing strategy from these answers:
Project: {qa['name']}
Type: {qa['type']}
Description: {qa['desc']}
Tech Stack: {qa['tech'] or 'Not specified'}
Methodology: {qa['meth']}
Risk: {qa['risk']}
Compliance: {qa['comp']}
Team: {qa['team'] or 'Not specified'}
Timeline: {qa['tl'] or 'Not specified'}
Automation: {qa['auto']}
Environments: {qa['env']}"""

    can_generate = bool(qa['name'] and qa['desc'])


# ── GENERATE BUTTON ───────────────────────────────────────────────────────────
st.markdown("---")

if not api_key:
    st.warning("⬅️ Enter your Anthropic API key in the sidebar to generate strategies.")
elif not can_generate:
    st.info("Fill in the required fields above to generate your strategy.")
else:
    if st.button("🚀 Generate Testing Strategy", type="primary", use_container_width=True):
        with st.spinner("Claude is building your testing strategy..."):
            try:
                strategy = generate_strategy(prompt, api_key)
                st.session_state['strategy'] = strategy
                st.session_state['generated'] = True
                st.success("✅ Strategy generated successfully!")
                st.rerun()
            except json.JSONDecodeError as e:
                st.error(f"Failed to parse Claude's response as JSON: {e}")
            except Exception as e:
                st.error(f"Error: {e}")


# ── DISPLAY RESULTS ───────────────────────────────────────────────────────────
if st.session_state.get('generated') and 'strategy' in st.session_state:
    s = st.session_state['strategy']

    st.markdown("---")
    st.subheader(f"📋 {s.get('projectTitle','Testing Strategy')}")

    # Header info
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Version", s.get('version','1.0'))
    col2.metric("Date", s.get('date',''))
    col3.metric("Type", s.get('projectType',''))
    col4.metric("Risk Level", s.get('riskLevel',''))

    # Export buttons
    st.markdown("#### 📥 Export")
    ecol1, ecol2, ecol3, ecol4, ecol5 = st.columns(5)

    with ecol1:
        try:
            docx_bytes = export_docx(s)
            st.download_button("📘 Word (.docx)", docx_bytes,
                f"testing-strategy-{s.get('projectTitle','').replace(' ','-').lower()}.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True)
        except Exception as e:
            st.error(f"Word export error: {e}")

    with ecol2:
        try:
            xlsx_bytes = export_xlsx(s)
            st.download_button("📗 Excel (.xlsx)", xlsx_bytes,
                f"testing-strategy-{s.get('projectTitle','').replace(' ','-').lower()}.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True)
        except Exception as e:
            st.error(f"Excel export error: {e}")

    with ecol3:
        pdf_bytes = export_pdf_html(s)
        st.download_button("📕 PDF (HTML)", pdf_bytes,
            f"testing-strategy-{s.get('projectTitle','').replace(' ','-').lower()}.html",
            "text/html", use_container_width=True,
            help="Open in browser and print/save as PDF")

    with ecol4:
        md_str = export_markdown(s)
        st.download_button("📓 Markdown", md_str.encode(),
            f"testing-strategy-{s.get('projectTitle','').replace(' ','-').lower()}.md",
            "text/markdown", use_container_width=True)

    with ecol5:
        st.download_button("📦 JSON", json.dumps(s, indent=2).encode(),
            f"testing-strategy-{s.get('projectTitle','').replace(' ','-').lower()}.json",
            "application/json", use_container_width=True)

    st.markdown("---")

    # Strategy sections in tabs
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "📋 Summary", "🔬 Testing", "⚠️ Risks", "🤖 Automation", "📅 Timeline", "📊 Metrics", "💡 Recommendations"
    ])

    with tab1:
        st.markdown("### Executive Summary")
        st.write(s.get('executiveSummary',''))
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### ✅ In Scope")
            for item in s.get('scope',{}).get('inScope',[]):
                st.markdown(f"- {item}")
        with col2:
            st.markdown("#### ❌ Out of Scope")
            for item in s.get('scope',{}).get('outOfScope',[]):
                st.markdown(f"- {item}")

    with tab2:
        st.markdown("### Test Levels")
        for lvl in s.get('testLevels',[]):
            with st.expander(f"**{lvl['name']}** — Coverage: {lvl.get('coverage','')}", expanded=True):
                col1, col2 = st.columns(2)
                col1.markdown(f"**Objective:** {lvl.get('objective','')}")
                col1.markdown(f"**Approach:** {lvl.get('approach','')}")
                col2.markdown(f"**Tools:** {', '.join(lvl.get('tools',[]))}")
                col2.markdown(f"**Responsible:** {lvl.get('responsible','')}")

        st.markdown("### Test Types")
        for tt in s.get('testTypes',[]):
            p = tt.get('priority','Medium')
            emoji = priority_emoji(p)
            with st.expander(f"{emoji} **{tt['type']}** — {p} Priority"):
                st.write(tt.get('description',''))
                st.markdown(f"**Tools:** {', '.join(tt.get('tools',[]))}")
                st.markdown(f"**Approach:** {tt.get('approach','')}")

        st.markdown("### Entry & Exit Criteria")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Entry Criteria")
            for c in s.get('entryExitCriteria',{}).get('entry',[]):
                st.markdown(f"→ {c}")
        with col2:
            st.markdown("#### Exit Criteria")
            for c in s.get('entryExitCriteria',{}).get('exit',[]):
                st.markdown(f"✓ {c}")

    with tab3:
        st.markdown("### Risk Matrix")
        import pandas as pd
        risk_data = []
        for r in s.get('riskMatrix',[]):
            risk_data.append({
                "Risk": r['risk'],
                "Likelihood": r.get('likelihood',''),
                "Impact": r.get('impact',''),
                "Mitigation": r.get('mitigation','')
            })
        if risk_data:
            df = pd.DataFrame(risk_data)
            st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("### Defect Management")
        dm = s.get('defectManagement',{})
        st.write(dm.get('process',''))
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Severity Levels**")
            for sv in dm.get('severities',[]):
                st.markdown(f"- {sv}")
        with col2:
            st.markdown("**SLA**")
            for sl in dm.get('sla',[]):
                st.markdown(f"- {sl}")

    with tab4:
        auto = s.get('automationStrategy',{})
        col1, col2, col3 = st.columns(3)
        col1.metric("Framework", auto.get('framework',''))
        col2.metric("Coverage Target", auto.get('coverage',''))
        col3.metric("Tools", len(auto.get('tools',[])))
        st.markdown(f"**Approach:** {auto.get('approach','')}")
        st.markdown(f"**CI/CD:** {auto.get('ciCd','')}")
        st.markdown(f"**Tools:** {', '.join(auto.get('tools',[]))}")
        st.markdown("**Automation Scope:**")
        for sc in auto.get('scope',[]):
            st.markdown(f"- {sc}")
        st.markdown("### Test Environments")
        env_data = [{"Name": e['name'], "Purpose": e.get('purpose',''), "Owner": e.get('owner',''), "Refresh": e.get('refreshCycle','')} for e in s.get('environments',[])]
        if env_data:
            st.dataframe(pd.DataFrame(env_data), use_container_width=True, hide_index=True)

    with tab5:
        for phase in s.get('timeline',[]):
            with st.expander(f"**{phase['phase']}** — {phase['duration']}", expanded=True):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Activities:**")
                    for a in phase.get('activities',[]):
                        st.markdown(f"• {a}")
                with col2:
                    st.markdown("**Deliverables:**")
                    for d in phase.get('deliverables',[]):
                        st.markdown(f"↗ {d}")

    with tab6:
        cols = st.columns(3)
        for i, m in enumerate(s.get('metrics',[])):
            with cols[i % 3]:
                st.metric(m['metric'], m['target'])
                st.caption(m.get('measurement',''))

    with tab7:
        for i, r in enumerate(s.get('recommendations',[]), 1):
            st.markdown(f"**{i}.** {r}")

    st.markdown("---")
    if st.button("🔄 Generate New Strategy", use_container_width=True):
        del st.session_state['strategy']
        del st.session_state['generated']
        st.rerun()
