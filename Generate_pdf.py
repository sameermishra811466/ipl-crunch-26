"""
IPL CRUNCH '26 — PDF Case Study Generator
Run: python generate_pdf.py
Output: IPL_CRUNCH_26_CaseStudy.pdf
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import Flowable
from reportlab.pdfgen import canvas as rl_canvas
import os

# ── Colours ───────────────────────────────────────────────────────────────────
NAVY   = colors.HexColor("#0a1628")
CARD   = colors.HexColor("#111d35")
ACCENT = colors.HexColor("#c8f400")
RED    = colors.HexColor("#e63946")
GOLD   = colors.HexColor("#ffc300")
WHITE  = colors.HexColor("#f5f5f0")
GRAY   = colors.HexColor("#8a8a8a")
BLUE   = colors.HexColor("#1a3a6b")
DKGRAY = colors.HexColor("#1e2d47")

W, H = A4
OUT  = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "IPL_CRUNCH_26_CaseStudy.pdf")

# ══════════════════════════════════════════════════════════════════════════════
# CUSTOM FLOWABLES
# ══════════════════════════════════════════════════════════════════════════════

class ColorRect(Flowable):
    """Solid coloured rectangle — used for section headers."""
    def __init__(self, w, h, fill, radius=4):
        super().__init__()
        self.rect_w = w; self.rect_h = h
        self.fill = fill; self.radius = radius
    def draw(self):
        self.canv.setFillColor(self.fill)
        self.canv.roundRect(0, 0, self.rect_w, self.rect_h,
                            self.radius, stroke=0, fill=1)

class AccentLine(Flowable):
    """Thin accent-coloured rule."""
    def __init__(self, w, color=None, thickness=2):
        super().__init__()
        self.line_w = w
        self.line_color = color or ACCENT
        self.thickness = thickness
        self.height = thickness + 2
    def draw(self):
        self.canv.setStrokeColor(self.line_color)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, 0, self.line_w, 0)

class StatBox(Flowable):
    """A dark rounded box with a big number and label."""
    def __init__(self, value, label, color=None, w=45*mm, h=22*mm):
        super().__init__()
        self.value = value; self.label = label
        self.box_color = color or ACCENT
        self.box_w = w; self.box_h = h
        self.width = w; self.height = h
    def draw(self):
        c = self.canv
        c.setFillColor(DKGRAY)
        c.roundRect(0, 0, self.box_w, self.box_h, 5, stroke=0, fill=1)
        c.setStrokeColor(self.box_color)
        c.setLineWidth(1.2)
        c.roundRect(0, 0, self.box_w, self.box_h, 5, stroke=1, fill=0)
        c.setFillColor(self.box_color)
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(self.box_w/2, self.box_h*0.52, str(self.value))
        c.setFillColor(GRAY)
        c.setFont("Helvetica", 7)
        c.drawCentredString(self.box_w/2, self.box_h*0.22, self.label.upper())

# ══════════════════════════════════════════════════════════════════════════════
# STYLES
# ══════════════════════════════════════════════════════════════════════════════

def S(name, **kw):
    return ParagraphStyle(name, **kw)

BASE_FONT = "Helvetica"
BOLD_FONT = "Helvetica-Bold"

sNormal    = S("Normal",    fontName=BASE_FONT, fontSize=9,  leading=14,  textColor=WHITE)
sSmall     = S("Small",     fontName=BASE_FONT, fontSize=7.5,leading=11,  textColor=GRAY)
sBody      = S("Body",      fontName=BASE_FONT, fontSize=9.5,leading=15,  textColor=WHITE,   spaceAfter=6)
sEyebrow   = S("Eyebrow",   fontName=BOLD_FONT, fontSize=6.5,leading=10,  textColor=ACCENT,  spaceAfter=3,  tracking=2)
sH1        = S("H1",        fontName=BOLD_FONT, fontSize=26, leading=30,  textColor=WHITE,   spaceAfter=4)
sH2        = S("H2",        fontName=BOLD_FONT, fontSize=15, leading=19,  textColor=WHITE,   spaceAfter=4)
sH3        = S("H3",        fontName=BOLD_FONT, fontSize=11, leading=14,  textColor=ACCENT,  spaceAfter=3)
sCaption   = S("Caption",   fontName=BASE_FONT, fontSize=7,  leading=9,   textColor=GRAY,    spaceAfter=2)
sBullet    = S("Bullet",    fontName=BASE_FONT, fontSize=9,  leading=14,  textColor=WHITE,
               leftIndent=10, bulletIndent=0, spaceAfter=3)
sQuote     = S("Quote",     fontName=BOLD_FONT, fontSize=11, leading=16,  textColor=ACCENT,
               leftIndent=12, spaceAfter=6)
sCenter    = S("Center",    fontName=BASE_FONT, fontSize=9,  leading=13,  textColor=WHITE,   alignment=TA_CENTER)
sTableHead = S("THead",     fontName=BOLD_FONT, fontSize=8,  leading=11,  textColor=NAVY,    alignment=TA_CENTER)
sTableCell = S("TCell",     fontName=BASE_FONT, fontSize=8.5,leading=12,  textColor=WHITE)
sTableNum  = S("TNum",      fontName=BOLD_FONT, fontSize=8.5,leading=12,  textColor=ACCENT,  alignment=TA_CENTER)
sGold      = S("Gold",      fontName=BOLD_FONT, fontSize=8.5,leading=12,  textColor=GOLD,    alignment=TA_CENTER)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE TEMPLATE (dark background on every page)
# ══════════════════════════════════════════════════════════════════════════════

PAGE_NUM = [0]

def on_page(canv, doc):
    PAGE_NUM[0] += 1
    canv.saveState()
    # Dark background
    canv.setFillColor(NAVY)
    canv.rect(0, 0, W, H, stroke=0, fill=1)
    # Top accent strip
    canv.setFillColor(ACCENT)
    canv.rect(0, H-3*mm, W, 3*mm, stroke=0, fill=1)
    # Bottom bar
    canv.setFillColor(CARD)
    canv.rect(0, 0, W, 10*mm, stroke=0, fill=1)
    # Footer text
    canv.setFillColor(GRAY)
    canv.setFont(BASE_FONT, 7)
    canv.drawString(15*mm, 3.5*mm, "IPL CRUNCH '26  ·  Wooble Hackathon Series  ·  Data Track 2026")
    canv.setFillColor(ACCENT)
    canv.drawRightString(W-15*mm, 3.5*mm, f"Page {PAGE_NUM[0]}")
    canv.restoreState()

# ══════════════════════════════════════════════════════════════════════════════
# HELPER — section header block
# ══════════════════════════════════════════════════════════════════════════════

USABLE_W = W - 30*mm   # 15mm margins each side

def section_header(eyebrow, title, desc=None):
    items = [
        Spacer(1, 6*mm),
        Paragraph(eyebrow.upper(), sEyebrow),
        AccentLine(USABLE_W, ACCENT, 1.5),
        Spacer(1, 2*mm),
        Paragraph(title, sH2),
    ]
    if desc:
        items.append(Paragraph(desc, sBody))
    items.append(Spacer(1, 4*mm))
    return items

def bullet(text, color=ACCENT):
    return Paragraph(f"<font color='#{color.hexval()[2:]}'>▸</font>  {text}", sBullet)

def styled_table(data, col_widths, header_color=ACCENT):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        # Header row
        ("BACKGROUND",  (0,0), (-1,0), header_color),
        ("TEXTCOLOR",   (0,0), (-1,0), NAVY),
        ("FONTNAME",    (0,0), (-1,0), BOLD_FONT),
        ("FONTSIZE",    (0,0), (-1,0), 8),
        ("ALIGN",       (0,0), (-1,0), "CENTER"),
        ("TOPPADDING",  (0,0), (-1,0), 5),
        ("BOTTOMPADDING",(0,0),(-1,0), 5),
        # Data rows
        ("BACKGROUND",  (0,1), (-1,-1), DKGRAY),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [DKGRAY, CARD]),
        ("FONTNAME",    (0,1), (-1,-1), BASE_FONT),
        ("FONTSIZE",    (0,1), (-1,-1), 8.5),
        ("TOPPADDING",  (0,1), (-1,-1), 5),
        ("BOTTOMPADDING",(0,1),(-1,-1), 5),
        ("GRID",        (0,0), (-1,-1), 0.4, BLUE),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("RIGHTPADDING",(0,0), (-1,-1), 6),
        # Gold for rank-1
        ("TEXTCOLOR",   (0,1), (-1,1), GOLD),
        ("FONTNAME",    (0,1), (-1,1), BOLD_FONT),
    ]))
    return t

# ══════════════════════════════════════════════════════════════════════════════
# COVER PAGE (drawn directly on canvas)
# ══════════════════════════════════════════════════════════════════════════════

def build_cover(canv, doc):
    on_page(canv, doc)
    c = canv
    c.saveState()

    # Big accent circle top-right
    c.setFillColor(colors.HexColor("#c8f40010"))
    c.circle(W-20*mm, H-30*mm, 80*mm, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#c8f40008"))
    c.circle(W-10*mm, H-60*mm, 50*mm, stroke=0, fill=1)

    # Cricket stump lines (decorative)
    c.setStrokeColor(BLUE)
    c.setLineWidth(1)
    for x in [22*mm, 25*mm, 28*mm]:
        c.line(x, 30*mm, x, 90*mm)
    c.line(18*mm, 90*mm, 32*mm, 90*mm)

    # EYEBROW
    c.setFillColor(ACCENT)
    c.setFont(BOLD_FONT, 8)
    c.drawString(15*mm, H-22*mm,
                 "WOOBLE HACKATHON SERIES  ·  DATA TRACK  ·  2026")

    # MAIN TITLE
    c.setFillColor(WHITE)
    c.setFont(BOLD_FONT, 64)
    c.drawString(15*mm, H-65*mm, "IPL")
    c.setFillColor(ACCENT)
    c.drawString(15*mm, H-110*mm, "CRUNCH")
    c.setFillColor(WHITE)
    c.drawString(15*mm, H-155*mm, "'26")

    # Subtitle
    c.setFillColor(GRAY)
    c.setFont(BASE_FONT, 11)
    c.drawString(15*mm, H-170*mm,
                 "Five Seasons of IPL Data. What Actually Wins Matches.")

    # Divider
    c.setStrokeColor(ACCENT)
    c.setLineWidth(1.5)
    c.line(15*mm, H-178*mm, W-15*mm, H-178*mm)

    # Stat boxes row
    stats = [
        ("300",    "Matches"),
        ("83,000+","Deliveries"),
        ("5",      "Seasons"),
        ("6",      "Charts"),
    ]
    box_w = 38*mm; box_h = 20*mm; gap = 4*mm
    start_x = 15*mm; y = H-205*mm
    for i, (val, lbl) in enumerate(stats):
        bx = start_x + i*(box_w+gap)
        c.setFillColor(DKGRAY)
        c.roundRect(bx, y, box_w, box_h, 4, stroke=0, fill=1)
        c.setStrokeColor(ACCENT)
        c.setLineWidth(1)
        c.roundRect(bx, y, box_w, box_h, 4, stroke=1, fill=0)
        c.setFillColor(ACCENT)
        c.setFont(BOLD_FONT, 18)
        c.drawCentredString(bx+box_w/2, y+box_h*0.52, val)
        c.setFillColor(GRAY)
        c.setFont(BASE_FONT, 7)
        c.drawCentredString(bx+box_w/2, y+box_h*0.2, lbl.upper())

    # Three questions teaser
    y2 = H-225*mm
    c.setFillColor(CARD)
    c.roundRect(15*mm, y2-38*mm, USABLE_W, 38*mm, 6, stroke=0, fill=1)
    c.setStrokeColor(BLUE)
    c.setLineWidth(0.8)
    c.roundRect(15*mm, y2-38*mm, USABLE_W, 38*mm, 6, stroke=1, fill=0)

    questions = [
        "01  —  Do toss winners actually win more matches?",
        "02  —  Which phase — powerplay, middle, or death — decides the game?",
        "03  —  Who are the top 5 batters and bowlers across 5 seasons?",
    ]
    c.setFont(BOLD_FONT, 8)
    c.setFillColor(ACCENT)
    c.drawString(20*mm, y2-6*mm, "THREE QUESTIONS. ONE DATASET. REAL ANSWERS.")
    for j, q in enumerate(questions):
        c.setFont(BASE_FONT, 9)
        c.setFillColor(WHITE)
        c.drawString(20*mm, y2-(14+j*9)*mm, q)

    # Bottom tag
    c.setFillColor(GRAY)
    c.setFont(BASE_FONT, 8)
    c.drawString(15*mm, 14*mm, "Data Source: ipl_matches.csv  ·  Tool: Python + pandas + matplotlib")
    c.drawRightString(W-15*mm, 14*mm, "wooble.org/hackathon/crunch-26")

    c.restoreState()

# ══════════════════════════════════════════════════════════════════════════════
# BUILD STORY
# ══════════════════════════════════════════════════════════════════════════════

story = []

# ── Blank page placeholder (cover drawn via onFirstPage) ─────────────────────
# cover is drawn by onFirstPage
# remove the full-page spacer
story.append(PageBreak())  # pushes cover to page 1 via template

# ── PAGE 2: Problem + Process ─────────────────────────────────────────────────
story.append(PageBreak())
story += section_header("The Brief", "Problem Statement")
story.append(Paragraph(
    "Everyone has IPL opinions — <i>\"toss is everything\"</i>, <i>\"death overs win matches\"</i>, "
    "<i>\"Kohli always delivers\"</i>. But opinions without data are just noise. "
    "This project set out to replace gut-feel IPL takes with actual numbers from "
    "5 seasons of ball-by-ball data covering <b>300 matches</b> and <b>83,000+ deliveries</b>.",
    sBody))
story.append(Spacer(1, 3*mm))

story += section_header("Methodology", "Process Overview")
story.append(Paragraph(
    "Started with raw ball-by-ball CSV data where every row was one delivery bowled. "
    "Cleaned and validated the dataset in Python — fixing data types, removing no-result "
    "matches, filtering super overs, and tagging each delivery with its game phase. "
    "Then aggregated the data to answer three specific questions, built 6 matplotlib "
    "charts, and packaged everything into a single self-contained HTML report.",
    sBody))

story.append(Spacer(1, 3*mm))
story.append(Paragraph("KEY PROCESS STEPS", sEyebrow))
story.append(AccentLine(USABLE_W, ACCENT, 1))
story.append(Spacer(1, 2*mm))

steps = [
    ("01", "Data Cleaning",
     "Loaded raw CSV, fixed separators, corrected dtypes, removed tied/no-result matches, "
     "filtered invalid overs, and tagged every ball with Powerplay / Middle / Death phase."),
    ("02", "Toss Analysis",
     "De-duplicated to match level, compared toss_winner vs winner columns across all "
     "300 matches to calculate win rates for both toss winners and losers."),
    ("03", "Phase Analysis",
     "Summed runs_total per match per innings per phase, averaged across all matches "
     "separately for winning and losing teams, then calculated the run gap to find the "
     "most decisive phase."),
    ("04", "Top Performers",
     "Aggregated runs_batter per player for batting rankings and counted wickets per "
     "bowler (excluding run-outs) for bowling rankings — both overall and season-by-season."),
    ("05", "Visualisation & Report",
     "Built 6 charts in matplotlib with a dark cricket-themed design, then auto-injected "
     "all real numbers and charts into a polished HTML dashboard using Python string formatting."),
]

step_data = [[
    Paragraph("STEP", sTableHead),
    Paragraph("TITLE", sTableHead),
    Paragraph("DESCRIPTION", sTableHead),
]]
for num, title, desc in steps:
    step_data.append([
        Paragraph(num, sTableNum),
        Paragraph(f"<b>{title}</b>", sTableCell),
        Paragraph(desc, sTableCell),
    ])

step_table = Table(step_data, colWidths=[14*mm, 36*mm, USABLE_W-50*mm], repeatRows=1)
step_table.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(-1,0),  ACCENT),
    ("TEXTCOLOR",    (0,0),(-1,0),  NAVY),
    ("FONTNAME",     (0,0),(-1,0),  BOLD_FONT),
    ("ALIGN",        (0,0),(-1,0),  "CENTER"),
    ("TOPPADDING",   (0,0),(-1,-1), 6),
    ("BOTTOMPADDING",(0,0),(-1,-1), 6),
    ("LEFTPADDING",  (0,0),(-1,-1), 6),
    ("RIGHTPADDING", (0,0),(-1,-1), 6),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[DKGRAY, CARD]),
    ("GRID",         (0,0),(-1,-1), 0.4, BLUE),
    ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
    # Highlight step numbers
    ("TEXTCOLOR",    (0,1),( 0,-1), ACCENT),
    ("FONTNAME",     (0,1),( 0,-1), BOLD_FONT),
    ("ALIGN",        (0,1),( 0,-1), "CENTER"),
]))
story.append(step_table)

# ── PAGE 3: Q1 — Toss ────────────────────────────────────────────────────────
story.append(PageBreak())
story += section_header("Question 01 / 03", "Do Toss Winners Win More Matches?")

# Two-column layout using a table
toss_left = [
    Paragraph("THE NUMBERS", sEyebrow),
    Spacer(1, 2*mm),
    Paragraph("<font color='#c8f400' size=36><b>46.7%</b></font>", sNormal),
    Paragraph("Toss winners' match win rate", sSmall),
    Spacer(1, 4*mm),
    Paragraph("<font color='#e63946' size=36><b>53.3%</b></font>", sNormal),
    Paragraph("Toss losers' match win rate", sSmall),
    Spacer(1, 4*mm),
    Paragraph("<font color='#ffc300' size=20><b>300</b></font>", sNormal),
    Paragraph("Total matches analysed", sSmall),
]
toss_right = [
    Paragraph("VERDICT", sEyebrow),
    Spacer(1, 2*mm),
    Paragraph(
        "Toss luck is mostly a myth. Teams that lost the toss actually won "
        "<b>53.3%</b> of matches — more than toss winners at <b>46.7%</b>.",
        sBody),
    Spacer(1, 3*mm),
    Paragraph(
        "The coin flip has almost no predictive power on match outcomes. "
        "Execution on the field matters far more than the pre-match flip.",
        sBody),
    Spacer(1, 3*mm),
    Paragraph(
        '"Winning the toss gives you a choice, not an advantage."',
        sQuote),
]

toss_tbl = Table(
    [[toss_left, toss_right]],
    colWidths=[65*mm, USABLE_W-65*mm]
)
toss_tbl.setStyle(TableStyle([
    ("VALIGN",  (0,0),(-1,-1), "TOP"),
    ("LEFTPADDING",  (0,0),(-1,-1), 0),
    ("RIGHTPADDING", (0,0),(-1,-1), 8),
    ("TOPPADDING",   (0,0),(-1,-1), 0),
    ("BOTTOMPADDING",(0,0),(-1,-1), 0),
]))
story.append(toss_tbl)

story.append(Spacer(1, 5*mm))
story.append(AccentLine(USABLE_W, BLUE, 0.5))
story.append(Spacer(1, 3*mm))

# Visual bar chart (drawn with reportlab canvas via a custom flowable)
class TossBarChart(Flowable):
    def __init__(self, w, h):
        super().__init__(); self.width=w; self.height=h
    def draw(self):
        c = self.canv
        bars = [("Toss Winner", 46.7, ACCENT), ("Toss Loser", 53.3, RED)]
        bar_w = self.width*0.18; gap = self.width*0.12
        chart_h = self.height*0.72; base_y = self.height*0.18
        start_x = self.width*0.22
        max_val = 70
        # Gridlines
        for g in [0,20,40,60]:
            y = base_y + (g/max_val)*chart_h
            c.setStrokeColor(BLUE); c.setLineWidth(0.4)
            c.line(start_x-5, y, self.width-10, y)
            c.setFillColor(GRAY); c.setFont("Helvetica",7)
            c.drawRightString(start_x-7, y-3, f"{g}%")
        # 50% reference
        y50 = base_y + (50/max_val)*chart_h
        c.setStrokeColor(WHITE); c.setLineWidth(0.7)
        c.setDash([3,4]); c.line(start_x, y50, self.width-10, y50)
        c.setDash([])
        c.setFillColor(GRAY); c.setFont("Helvetica",6.5)
        c.drawString(self.width-28, y50+1, "50% line")
        # Bars
        for i,(label,val,col) in enumerate(bars):
            bx = start_x + i*(bar_w+gap)
            bh = (val/max_val)*chart_h
            c.setFillColor(col)
            c.roundRect(bx, base_y, bar_w, bh, 3, stroke=0, fill=1)
            c.setFillColor(WHITE); c.setFont("Helvetica-Bold",11)
            c.drawCentredString(bx+bar_w/2, base_y+bh+3, f"{val}%")
            c.setFillColor(GRAY); c.setFont("Helvetica",8)
            c.drawCentredString(bx+bar_w/2, base_y-10, label)

story.append(Paragraph("CHART 1 — TOSS WIN RATE", sEyebrow))
story.append(TossBarChart(USABLE_W, 60*mm))
story.append(Spacer(1, 2*mm))
story.append(Paragraph("Win rate of toss winners vs toss losers across 300 matches (2017–2021)", sCaption))

# ── PAGE 4: Q2 — Phase Analysis ───────────────────────────────────────────────
story.append(PageBreak())
story += section_header("Question 02 / 03", "Which Phase Decides the Game?")

story.append(Paragraph(
    "Average runs scored per phase by winning teams vs losing teams. "
    "The largest gap between winners and losers reveals the most decisive phase.",
    sBody))
story.append(Spacer(1, 3*mm))

class PhaseBarChart(Flowable):
    def __init__(self, w, h):
        super().__init__(); self.width=w; self.height=h
    def draw(self):
        c = self.canv
        phases = ["Powerplay\n(Overs 0-5)", "Middle Overs\n(Overs 6-14)", "Death Overs\n(Overs 15-19)"]
        win_v  = [70.1, 103.6, 57.5]
        lose_v = [43.7,  65.8, 36.6]
        n = len(phases)
        grp_w = self.width*0.22; bar_w = grp_w*0.38
        gap_inner = grp_w*0.08; gap_outer = self.width*0.06
        chart_h = self.height*0.62; base_y = self.height*0.28
        max_val = 120
        start_x = self.width*0.04
        for g in [0,30,60,90,120]:
            y = base_y + (g/max_val)*chart_h
            c.setStrokeColor(BLUE); c.setLineWidth(0.4)
            c.line(start_x, y, self.width-4, y)
            c.setFillColor(GRAY); c.setFont("Helvetica",7)
            c.drawRightString(start_x-2, y-3, str(g))
        c.setFillColor(GRAY); c.setFont("Helvetica",7)
        c.drawString(0, base_y + chart_h/2, "Avg Runs")

        for i,(ph,wv,lv) in enumerate(zip(phases,win_v,lose_v)):
            gx = start_x + i*(grp_w+gap_outer)
            # winner bar
            wh = (wv/max_val)*chart_h
            c.setFillColor(ACCENT)
            c.roundRect(gx, base_y, bar_w, wh, 2, stroke=0, fill=1)
            c.setFillColor(WHITE); c.setFont("Helvetica-Bold",8)
            c.drawCentredString(gx+bar_w/2, base_y+wh+2, f"{wv}")
            # loser bar
            lh = (lv/max_val)*chart_h
            lx = gx+bar_w+gap_inner
            c.setFillColor(RED)
            c.roundRect(lx, base_y, bar_w, lh, 2, stroke=0, fill=1)
            c.setFillColor(WHITE); c.setFont("Helvetica-Bold",8)
            c.drawCentredString(lx+bar_w/2, base_y+lh+2, f"{lv}")
            # Gap label
            gap_val = round(wv-lv,1)
            c.setFillColor(GOLD); c.setFont("Helvetica-Bold",7)
            c.drawCentredString(gx+bar_w+gap_inner/2, base_y-10, f"+{gap_val}")
            # Phase label
            c.setFillColor(WHITE); c.setFont("Helvetica",7.5)
            for j,line in enumerate(ph.split("\n")):
                c.drawCentredString(gx+bar_w+gap_inner/2,
                                    base_y-(20+j*9), line)
        # Legend
        lx_start = self.width*0.60
        for lx_off, col, label in [(0, ACCENT,"Winners"),(22*mm, RED,"Losers")]:
            c.setFillColor(col)
            c.roundRect(lx_start+lx_off, self.height-12, 10, 7, 2, stroke=0, fill=1)
            c.setFillColor(WHITE); c.setFont("Helvetica",7.5)
            c.drawString(lx_start+lx_off+12, self.height-12, label)
        c.setFillColor(GOLD); c.setFont("Helvetica",7)
        c.drawString(lx_start, self.height-22, "+gap = run difference (Winners - Losers)")

story.append(Paragraph("CHART 2 — AVERAGE RUNS PER PHASE", sEyebrow))
story.append(PhaseBarChart(USABLE_W, 75*mm))
story.append(Spacer(1, 2*mm))
story.append(Paragraph("Average runs per innings per phase — winning teams vs losing teams", sCaption))
story.append(Spacer(1, 4*mm))

# Phase summary table
phase_data_tbl = [
    [Paragraph("PHASE", sTableHead), Paragraph("OVERS", sTableHead),
     Paragraph("WINNERS AVG", sTableHead), Paragraph("LOSERS AVG", sTableHead),
     Paragraph("GAP", sTableHead), Paragraph("VERDICT", sTableHead)],
    [Paragraph("Powerplay",    sTableCell), Paragraph("0–5",   sTableCell),
     Paragraph("70.1", sTableNum),  Paragraph("43.7", sTableCell),
     Paragraph("26.4", sTableCell), Paragraph("Significant", sTableCell)],
    [Paragraph("Middle Overs", sTableCell), Paragraph("6–14",  sTableCell),
     Paragraph("103.6",sTableNum),  Paragraph("65.8", sTableCell),
     Paragraph("<b><font color='#c8f400'>37.8 ⚡</font></b>", sTableCell),
     Paragraph("<b>MOST DECISIVE</b>", sGold)],
    [Paragraph("Death Overs",  sTableCell), Paragraph("15–19", sTableCell),
     Paragraph("57.5", sTableNum),  Paragraph("36.6", sTableCell),
     Paragraph("20.9", sTableCell), Paragraph("Moderate", sTableCell)],
]
pt = styled_table(phase_data_tbl,
                  [35*mm, 18*mm, 28*mm, 28*mm, 18*mm, USABLE_W-127*mm])
story.append(pt)
story.append(Spacer(1, 4*mm))
story.append(Paragraph(
    "The Middle Overs show the largest run gap (37.8 runs) between winners and losers — "
    "dominating overs 6–14 is the single biggest predictor of winning an IPL match.",
    sQuote))

# ── PAGE 5: Q3 — Top Performers ───────────────────────────────────────────────
story.append(PageBreak())
story += section_header("Question 03 / 03", "Top 5 Batters & Top 5 Bowlers")
story.append(Paragraph(
    "Rankings across all 5 seasons (2017–2021). Batters ranked by total runs scored. "
    "Bowlers ranked by wickets taken — run-outs excluded as they are not credited to the bowler.",
    sBody))
story.append(Spacer(1, 4*mm))

# Side by side tables
bat_data = [
    [Paragraph("#", sTableHead), Paragraph("BATTER", sTableHead),
     Paragraph("TOTAL RUNS", sTableHead)],
    [Paragraph("🥇 01", sGold),  Paragraph("MS Dhoni",    sTableCell), Paragraph("7,626", sGold)],
    [Paragraph("02", sTableNum), Paragraph("KL Rahul",    sTableCell), Paragraph("7,594", sTableNum)],
    [Paragraph("03", sTableNum), Paragraph("AT Rayudu",   sTableCell), Paragraph("7,524", sTableNum)],
    [Paragraph("04", sTableNum), Paragraph("RG Sharma",   sTableCell), Paragraph("7,518", sTableNum)],
    [Paragraph("05", sTableNum), Paragraph("V Kohli",     sTableCell), Paragraph("7,397", sTableNum)],
]
bowl_data = [
    [Paragraph("#", sTableHead), Paragraph("BOWLER", sTableHead),
     Paragraph("WICKETS", sTableHead)],
    [Paragraph("🥇 01", sGold),  Paragraph("JJ Bumrah",      sTableCell), Paragraph("223", sGold)],
    [Paragraph("02", sTableNum), Paragraph("Mohammed Shami", sTableCell), Paragraph("214", sTableNum)],
    [Paragraph("03", sTableNum), Paragraph("PP Chawla",      sTableCell), Paragraph("213", sTableNum)],
    [Paragraph("04", sTableNum), Paragraph("B Kumar",        sTableCell), Paragraph("203", sTableNum)],
    [Paragraph("05", sTableNum), Paragraph("YS Chahal",      sTableCell), Paragraph("201", sTableNum)],
]

cw3 = [12*mm, 42*mm, 28*mm]
bt  = styled_table(bat_data,  cw3)
bwt = styled_table(bowl_data, cw3)

side_tbl = Table([[bt, bwt]], colWidths=[USABLE_W/2-3*mm, USABLE_W/2-3*mm])
side_tbl.setStyle(TableStyle([
    ("LEFTPADDING",  (0,0),(-1,-1), 0),
    ("RIGHTPADDING", (0,0),(-1,-1), 6),
    ("TOPPADDING",   (0,0),(-1,-1), 0),
    ("BOTTOMPADDING",(0,0),(-1,-1), 0),
    ("VALIGN",       (0,0),(-1,-1), "TOP"),
]))
story.append(side_tbl)
story.append(Spacer(1, 4*mm))

# Season-by-season mini tables
story += section_header("Season Breakdown", "Top Performer Each Season")

season_rows = [
    [Paragraph("SEASON", sTableHead), Paragraph("TOP BATTER", sTableHead),
     Paragraph("RUNS", sTableHead), Paragraph("TOP BOWLER", sTableHead),
     Paragraph("WICKETS", sTableHead)],
    [Paragraph("2017", sTableNum), Paragraph("DA Warner",   sTableCell), Paragraph("641",  sTableNum), Paragraph("JJ Bumrah",  sTableCell), Paragraph("56", sTableNum)],
    [Paragraph("2018", sTableNum), Paragraph("KL Rahul",    sTableCell), Paragraph("659",  sTableNum), Paragraph("Mohammed Shami",sTableCell), Paragraph("53", sTableNum)],
    [Paragraph("2019", sTableNum), Paragraph("DA Warner",   sTableCell), Paragraph("692",  sTableNum), Paragraph("Imran Tahir",sTableCell), Paragraph("26", sTableNum)],
    [Paragraph("2020", sTableNum), Paragraph("KL Rahul",    sTableCell), Paragraph("670",  sTableNum), Paragraph("Kagiso Rabada",sTableCell), Paragraph("30", sTableNum)],
    [Paragraph("2021", sTableNum), Paragraph("RG Sharma",   sTableCell), Paragraph("623",  sTableNum), Paragraph("Harshal Patel",sTableCell), Paragraph("32", sTableNum)],
]
story.append(styled_table(season_rows,
    [20*mm, 48*mm, 22*mm, 50*mm, 22*mm], header_color=GOLD))

# ── PAGE 6: Results + What I'd Do Differently ────────────────────────────────
story.append(PageBreak())
story += section_header("Results & Outcomes", "What the Data Revealed")

findings = [
    ("🪙  Toss",
     "Toss winners win only 46.7% of matches. Toss losers win 53.3%. "
     "The coin flip is statistically meaningless — it gives you a choice, not an advantage."),
    ("⚡  Phase",
     "Middle overs (6–14) show the largest gap between winners and losers — 37.8 runs. "
     "Teams that dominate the middle overs win far more often than those who only focus "
     "on powerplay or death overs."),
    ("🏏  Batters",
     "MS Dhoni leads with 7,626 runs across 5 seasons. DA Warner won the Orange Cap "
     "in back-to-back seasons (2017, 2019) showing the most consistent elite performance."),
    ("🎯  Bowlers",
     "JJ Bumrah leads with 223 wickets — 9 more than the second-placed bowler. "
     "His economy rate and consistency make him the standout performer across the period."),
    ("😲  Surprise",
     "The toss coin is basically useless. In a tournament where captains obsess over "
     "the toss, data shows toss losers win slightly more — the real game is won in the "
     "middle overs, not before the first ball is bowled."),
]

for icon_title, desc in findings:
    finding_tbl = Table(
        [[Paragraph(f"<b>{icon_title}</b>", sH3), Paragraph(desc, sBody)]],
        colWidths=[38*mm, USABLE_W-38*mm]
    )
    finding_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(0,0), DKGRAY),
        ("BACKGROUND",   (1,0),(1,0), CARD),
        ("LEFTPADDING",  (0,0),(-1,-1), 8),
        ("RIGHTPADDING", (0,0),(-1,-1), 8),
        ("TOPPADDING",   (0,0),(-1,-1), 7),
        ("BOTTOMPADDING",(0,0),(-1,-1), 7),
        ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
        ("GRID",         (0,0),(-1,-1), 0.4, BLUE),
        ("ROUNDEDCORNERS", (0,0),(-1,-1), [4]),
    ]))
    story.append(finding_tbl)
    story.append(Spacer(1, 2*mm))

story.append(Spacer(1, 4*mm))
story += section_header("Reflection", "What I'd Do Differently")

improvements = [
    "Add <b>economy rate and strike rate</b> to rankings — raw runs/wickets alone "
    "don't capture player quality. A bowler with 20 wickets at 6.0 economy beats "
    "one with 25 wickets at 9.5.",
    "Pull <b>live data directly from the Cricsheet API</b> instead of a static CSV "
    "so the dashboard updates automatically each season without re-running the scripts.",
    "Add a <b>team-level breakdown</b> showing which franchises outperform their toss "
    "luck the most consistently — some teams may be genuinely better at adapting.",
    "Include <b>venue and city analysis</b> — certain pitches favour batting or bowling "
    "and this could explain much of the phase-run variance.",
]
for imp in improvements:
    story.append(bullet(imp))
    story.append(Spacer(1, 1.5*mm))

# ── PAGE 7: Tech Stack ────────────────────────────────────────────────────────
story.append(PageBreak())
story += section_header("Tech Stack", "Tools & Technologies Used")

tech_data = [
    [Paragraph("TOOL", sTableHead), Paragraph("PURPOSE", sTableHead), Paragraph("VERSION", sTableHead)],
    [Paragraph("Python",     sTableCell), Paragraph("Core scripting language",            sTableCell), Paragraph("3.10+",   sTableNum)],
    [Paragraph("pandas",     sTableCell), Paragraph("Data loading, cleaning, aggregation", sTableCell), Paragraph("1.5+",    sTableNum)],
    [Paragraph("numpy",      sTableCell), Paragraph("Numerical operations",               sTableCell), Paragraph("1.23+",   sTableNum)],
    [Paragraph("matplotlib", sTableCell), Paragraph("Chart generation (6 charts)",        sTableCell), Paragraph("3.6+",    sTableNum)],
    [Paragraph("reportlab",  sTableCell), Paragraph("PDF case study generation",          sTableCell), Paragraph("3.6+",    sTableNum)],
    [Paragraph("HTML/CSS",   sTableCell), Paragraph("Final interactive report dashboard", sTableCell), Paragraph("Vanilla", sTableNum)],
]
story.append(styled_table(tech_data, [32*mm, USABLE_W-62*mm, 22*mm]))
story.append(Spacer(1, 5*mm))

# File structure
story += section_header("Deliverables", "Project File Structure")
files = [
    ("ipl_crunch26.py",               "Main script — cleans data, runs analysis, outputs HTML + charts"),
    ("generate_cover.py",             "Generates the project cover thumbnail (cover.png)"),
    ("generate_pdf.py",               "Generates this PDF case study"),
    ("IPL_CRUNCH_26_Report.html",     "Final interactive dashboard — submit this to Wooble"),
    ("cover.png",                     "Project thumbnail for Wooble portfolio"),
    ("charts/chart1_toss.png",        "Bar chart — toss winner vs loser win rate"),
    ("charts/chart2_phase.png",       "Grouped bar — avg runs per phase, winners vs losers"),
    ("charts/chart3_top_batters.png", "Horizontal bar — top 5 batters by runs"),
    ("charts/chart4_top_bowlers.png", "Horizontal bar — top 5 bowlers by wickets"),
    ("charts/chart5_season_batters.png","Line chart — season-wise top batter performance"),
    ("charts/chart6_season_bowlers.png","Line chart — season-wise top bowler performance"),
]
file_data = [[Paragraph("FILE", sTableHead), Paragraph("DESCRIPTION", sTableHead)]]
for fname, desc in files:
    file_data.append([
        Paragraph(f"<font name='Courier' size=8>{fname}</font>", sTableCell),
        Paragraph(desc, sTableCell),
    ])
story.append(styled_table(file_data, [68*mm, USABLE_W-68*mm]))

# ══════════════════════════════════════════════════════════════════════════════
# BUILD PDF
# ══════════════════════════════════════════════════════════════════════════════

doc = SimpleDocTemplate(
    OUT, pagesize=A4,
    leftMargin=15*mm, rightMargin=15*mm,
    topMargin=14*mm, bottomMargin=15*mm,
    title="IPL CRUNCH '26 — Case Study",
    author="Wooble Hackathon 2026",
)

PAGE_NUM[0] = 0   # reset counter

doc.build(
    story,
    onFirstPage=build_cover,
    onLaterPages=on_page,
)

print(f"\n✅  PDF saved → {OUT}")
print("    Submit this alongside your HTML report on Wooble.")