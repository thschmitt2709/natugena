"""
PDF generator using ReportLab (primary) with WeasyPrint fallback.
Renders a professional, multi-section health recommendation report.
"""

import os
import base64
from datetime import datetime
from pathlib import Path
from typing import Optional

# ─────────────────────────────────────────────────────────
# Color palette
# ─────────────────────────────────────────────────────────
from reportlab.lib import colors
from reportlab.lib.colors import HexColor

GREEN_DARK  = HexColor("#1a3a1a")
GREEN_MID   = HexColor("#2d6a2d")
GREEN_LIGHT = HexColor("#4a9e4a")
GOLD        = HexColor("#c8a84b")
GOLD_LIGHT  = HexColor("#f0d98a")
CREAM       = HexColor("#fafaf5")
BG_SECTION  = HexColor("#f4f7f0")
RED_WARN    = HexColor("#c0392b")
ORANGE_WARN = HexColor("#d35400")
GRAY_LINE   = HexColor("#d8ddd0")
TEXT_MUTED  = HexColor("#6b7a5c")
WHITE       = colors.white
BLACK       = HexColor("#1a2010")

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Table, TableStyle,
    Spacer, HRFlowable, KeepTogether, PageBreak, NextPageTemplate,
    CondPageBreak
)
from reportlab.platypus.flowables import Flowable
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, String
from io import BytesIO

# ─────────────────────────────────────────────────────────
# Font registration — Exo 2 (Google Fonts)
# ─────────────────────────────────────────────────────────
_FONT_DIR = Path(__file__).parent
_EXO_FONTS = [
    ("Exo2",         "Exo2-Regular.ttf"),
    ("Exo2-Bold",    "Exo2-Bold.ttf"),
    ("Exo2-SemiBold","Exo2-SemiBold.ttf"),
    ("Exo2-Light",   "Exo2-Light.ttf"),
    ("Exo2-Italic",  "Exo2-Italic.ttf"),
]
for _fname, _ffile in _EXO_FONTS:
    _fpath = _FONT_DIR / _ffile
    if _fpath.exists():
        pdfmetrics.registerFont(TTFont(_fname, str(_fpath)))

# Fallback to Helvetica if Exo2 not available
_HAS_EXO2 = (_FONT_DIR / "Exo2-Regular.ttf").exists()
_FONT_REG  = "Exo2"         if _HAS_EXO2 else "Helvetica"
_FONT_BOLD = "Exo2-Bold"    if _HAS_EXO2 else "Helvetica-Bold"
_FONT_SEMI = "Exo2-SemiBold"if _HAS_EXO2 else "Helvetica-Bold"
_FONT_LITE = "Exo2-Light"   if _HAS_EXO2 else "Helvetica"
_FONT_ITAL = "Exo2-Italic"  if _HAS_EXO2 else "Helvetica-Oblique"

PAGE_W, PAGE_H = A4
MARGIN = 16 * mm
INNER_W = PAGE_W - 2 * MARGIN

# ─────────────────────────────────────────────────────────
# Helper: colored rounded box flowable
# ─────────────────────────────────────────────────────────
class ColorBox(Flowable):
    def __init__(self, width, height, fill_color, stroke_color=None, radius=4):
        super().__init__()
        self.width = width
        self.height = height
        self.fill_color = fill_color
        self.stroke_color = stroke_color or fill_color
        self.radius = radius

    def draw(self):
        self.canv.setFillColor(self.fill_color)
        self.canv.setStrokeColor(self.stroke_color)
        self.canv.roundRect(0, 0, self.width, self.height,
                            self.radius, fill=1, stroke=0)


# ─────────────────────────────────────────────────────────
# Styles
# ─────────────────────────────────────────────────────────
def build_styles():
    s = {}

    s["normal"] = ParagraphStyle("normal", fontName=_FONT_REG,
                                 fontSize=9, leading=14, textColor=BLACK)
    s["small"]  = ParagraphStyle("small",  fontName=_FONT_REG,
                                 fontSize=7.5, leading=11, textColor=TEXT_MUTED)
    s["bold"]   = ParagraphStyle("bold",   fontName=_FONT_BOLD,
                                 fontSize=9, leading=14, textColor=BLACK)
    s["chapter_title"] = ParagraphStyle("chapter_title", fontName=_FONT_BOLD,
                                        fontSize=15, leading=18, textColor=WHITE)
    s["chapter_sub"] = ParagraphStyle("chapter_sub", fontName=_FONT_REG,
                                      fontSize=7.5, leading=10, textColor=WHITE,
                                      spaceAfter=0)
    s["section_title"] = ParagraphStyle("section_title", fontName=_FONT_BOLD,
                                        fontSize=11, leading=14, textColor=GREEN_DARK,
                                        spaceBefore=16, spaceAfter=6)
    s["intro"] = ParagraphStyle("intro", fontName=_FONT_REG,
                                 fontSize=9, leading=14, textColor=HexColor("#2a3a20"),
                                 spaceBefore=4, spaceAfter=12)
    s["bullet"] = ParagraphStyle("bullet", fontName=_FONT_REG,
                                  fontSize=8.5, leading=13, textColor=HexColor("#2a3a20"),
                                  leftIndent=10, spaceAfter=3,
                                  bulletIndent=0, bulletFontName=_FONT_REG)
    s["table_header"] = ParagraphStyle("table_header", fontName=_FONT_BOLD,
                                       fontSize=7.5, leading=10, textColor=WHITE)
    s["cell_name"] = ParagraphStyle("cell_name", fontName=_FONT_SEMI,
                                    fontSize=8.5, leading=11, textColor=GREEN_DARK)
    s["cell_detail"] = ParagraphStyle("cell_detail", fontName=_FONT_REG,
                                      fontSize=7.5, leading=10, textColor=TEXT_MUTED)
    s["cell_normal"] = ParagraphStyle("cell_normal", fontName=_FONT_REG,
                                      fontSize=8.5, leading=11, textColor=BLACK)
    s["cell_small"] = ParagraphStyle("cell_small", fontName=_FONT_REG,
                                     fontSize=7.5, leading=10, textColor=HexColor("#2a3a20"))
    s["cell_link"] = ParagraphStyle("cell_link", fontName=_FONT_REG,
                                    fontSize=7, leading=10, textColor=HexColor("#1a56db"))
    s["cover_title"] = ParagraphStyle("cover_title", fontName=_FONT_BOLD,
                                      fontSize=22, leading=26, textColor=WHITE)
    s["cover_subtitle"] = ParagraphStyle("cover_subtitle", fontName=_FONT_LITE,
                                         fontSize=11, leading=14,
                                         textColor=HexColor("#d0e8d0"))
    s["cover_meta_label"] = ParagraphStyle("cover_meta_label", fontName=_FONT_REG,
                                           fontSize=7, leading=9,
                                           textColor=HexColor("#a0cc9a"))
    s["cover_meta_value"] = ParagraphStyle("cover_meta_value", fontName=_FONT_BOLD,
                                           fontSize=10, leading=13, textColor=WHITE)
    s["dna_area"] = ParagraphStyle("dna_area", fontName=_FONT_REG,
                                   fontSize=6.5, leading=8.5, textColor=TEXT_MUTED)
    s["dna_result"] = ParagraphStyle("dna_result", fontName=_FONT_BOLD,
                                     fontSize=8.5, leading=11, textColor=GREEN_DARK)
    s["callout_title"] = ParagraphStyle("callout_title", fontName=_FONT_BOLD,
                                        fontSize=9, leading=12, textColor=GREEN_DARK,
                                        spaceAfter=3)
    s["callout_text"] = ParagraphStyle("callout_text", fontName=_FONT_REG,
                                       fontSize=8, leading=12,
                                       textColor=HexColor("#2a3a20"))
    s["footer"] = ParagraphStyle("footer", fontName=_FONT_REG,
                                  fontSize=7.5, leading=11, textColor=TEXT_MUTED,
                                  alignment=TA_CENTER)
    return s


# ─────────────────────────────────────────────────────────
# Page canvases
# ─────────────────────────────────────────────────────────
def _draw_cover_background(canv, doc):
    """Full green gradient background for cover page."""
    canv.saveState()
    # Top gradient blocks
    canv.setFillColor(GREEN_DARK)
    canv.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    # Lighter overlay shape
    from reportlab.graphics.shapes import Drawing, Polygon
    canv.setFillColor(GREEN_MID)
    p = canv.beginPath()
    p.moveTo(0, PAGE_H)
    p.lineTo(PAGE_W * 0.7, PAGE_H)
    p.lineTo(PAGE_W * 0.4, 0)
    p.lineTo(0, 0)
    p.close()
    canv.drawPath(p, fill=1, stroke=0)
    # Gold accent line
    canv.setStrokeColor(GOLD)
    canv.setLineWidth(2.5)
    canv.line(MARGIN, PAGE_H - 100*mm, MARGIN + 120*mm, PAGE_H - 100*mm)
    canv.restoreState()


def _draw_page_header(canv, doc):
    """Header bar for regular pages."""
    canv.saveState()
    canv.setFillColor(BG_SECTION)
    canv.rect(0, PAGE_H - 12*mm, PAGE_W, 12*mm, fill=1, stroke=0)
    canv.setFillColor(GOLD)
    canv.rect(0, PAGE_H - 12.5*mm, PAGE_W, 0.5*mm, fill=1, stroke=0)
    # Header text
    canv.setFont(_FONT_REG, 7)
    canv.setFillColor(TEXT_MUTED)
    canv.drawString(MARGIN, PAGE_H - 8.5*mm,
                    "Health Buddy Thorsten · in Kooperation mit Natugena")
    canv.drawRightString(PAGE_W - MARGIN, PAGE_H - 8.5*mm,
                         "Empfehlungen basierend auf dem YourEPI-Test")
    canv.restoreState()


def _draw_page_footer(canv, doc):
    """Footer with page number."""
    canv.saveState()
    canv.setFillColor(GRAY_LINE)
    canv.rect(0, 10*mm, PAGE_W, 0.3*mm, fill=1, stroke=0)
    canv.setFont(_FONT_REG, 7.5)
    canv.setFillColor(TEXT_MUTED)
    page_num = f"Seite {doc.page}"
    canv.drawCentredString(PAGE_W / 2, 6*mm, page_num)
    canv.drawString(MARGIN, 6*mm,
                    "Dieser Bericht ist vertraulich und ausschließlich für die benannte Person bestimmt.")
    canv.restoreState()


def cover_page_template(canv, doc):
    _draw_cover_background(canv, doc)
    _draw_page_footer(canv, doc)


def normal_page_template(canv, doc):
    _draw_page_header(canv, doc)
    _draw_page_footer(canv, doc)


# ─────────────────────────────────────────────────────────
# Building blocks
# ─────────────────────────────────────────────────────────

def chapter_header(number: str, category: str, title: str, anchor: str = None) -> list:
    """Returns a list of flowables forming a chapter header bar."""
    items = []
    # Named anchor for TOC links
    if anchor:
        items.append(Paragraph(
            f'<a name="{anchor}"/>',
            ParagraphStyle("anch", fontName=_FONT_REG, fontSize=0.1, leading=0.1)))
    bar_data = [[
        Paragraph(f"<b>{number}</b>", ParagraphStyle("cn", fontName=_FONT_BOLD,
                  fontSize=18, textColor=GREEN_DARK, alignment=TA_CENTER,
                  leading=22)),
        [Paragraph(category.upper(), ParagraphStyle("cs", fontName=_FONT_REG,
                    fontSize=7, textColor=WHITE, leading=9)),
         Paragraph(title, ParagraphStyle("ct", fontName=_FONT_BOLD,
                    fontSize=14, textColor=WHITE, leading=17))],
    ]]
    t = Table(bar_data, colWidths=[14*mm, INNER_W - 14*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), GREEN_DARK),
        ("BACKGROUND", (0, 0), (0, -1), GOLD),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, -1), 2),
        ("RIGHTPADDING", (0, 0), (0, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("LEFTPADDING", (1, 0), (1, -1), 14),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [GREEN_DARK]),
    ]))
    items += [Spacer(1, 6), t, Spacer(1, 12)]
    return items


def section_header(title: str, styles: dict) -> list:
    line = HRFlowable(width="100%", thickness=2, color=GOLD,
                      spaceAfter=6, spaceBefore=14)
    return [line, Paragraph(title, styles["section_title"])]


def callout(icon: str, title: str, text: str, style: str = "info") -> Table:
    """Returns a callout box as a Table. Icon should be a simple ASCII/Latin char."""
    colors_map = {
        "info":     (HexColor("#e8f5e9"), GREEN_MID),
        "warn":     (HexColor("#fff4e0"), GOLD),
        "critical": (HexColor("#fde8e6"), RED_WARN),
    }
    bg, accent = colors_map.get(style, colors_map["info"])
    st = build_styles()
    # Icon cell — use Paragraph so font is controlled
    icon_para = Paragraph(
        f"<b>{icon}</b>",
        ParagraphStyle("ico", fontName=_FONT_BOLD, fontSize=16,
                       textColor=accent, leading=18, alignment=TA_CENTER))
    content = [
        Paragraph(f"<b>{title}</b>",
                  ParagraphStyle("ct2", fontName=_FONT_BOLD, fontSize=10,
                                 textColor=GREEN_DARK, leading=13, spaceAfter=4)),
        Paragraph(text,
                  ParagraphStyle("cb2", fontName=_FONT_REG, fontSize=9,
                                 textColor=HexColor("#2a3a20"), leading=13)),
    ]
    data = [[icon_para, content]]
    t = Table(data, colWidths=[10*mm, INNER_W - 10*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LEFTPADDING", (0, 0), (0, -1), 6),
        ("RIGHTPADDING", (-1, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (1, 0), (1, -1), 12),
        ("LINEAFTER", (0, 0), (0, -1), 4, accent),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def priority_badge(priority: str) -> Paragraph:
    pmap = {
        "SEHR HOCH": ("#fde8e6", "#c0392b"),
        "HOCH":      ("#fef0e0", "#d35400"),
        "MITTEL":    ("#fffbda", "#7a5c00"),
        "STANDARD":  ("#e8f5e9", "#2e7d32"),
        "NIEDRIG":   ("#f0f0f0", "#555555"),
        "SITUATIV":  ("#e8f0fe", "#1a56db"),
    }
    bg_hex, fg_hex = pmap.get(priority, pmap["STANDARD"])
    style = ParagraphStyle("badge", fontName=_FONT_BOLD,
                           fontSize=6.5, leading=9, textColor=HexColor(fg_hex),
                           backColor=HexColor(bg_hex),
                           borderPadding=(2, 5, 2, 5),
                           borderRadius=4)
    return Paragraph(priority, style)


def brand_tag(brand: str) -> Paragraph:
    if brand == "Natugena":
        bg, fg = "#2d6a2d", "#ffffff"
    elif brand == "yourEPI":
        bg, fg = "#1a4a6e", "#ffffff"
    else:
        bg, fg = "#2c3e50", "#ffffff"
    style = ParagraphStyle("brand", fontName=_FONT_BOLD,
                           fontSize=6.5, leading=9, textColor=HexColor(fg),
                           backColor=HexColor(bg),
                           borderPadding=(2, 6, 2, 6),
                           borderRadius=4)
    return Paragraph(brand, style)


# ─────────────────────────────────────────────────────────
# Overview data helpers
# ─────────────────────────────────────────────────────────
RESULT_CSS_MAP = {
    "Erhöhtes Risiko": "high",
    "Ungünstige Reaktion": "high",
    "Hohe Akkumulationswahrscheinlichkeit": "high",
    "Übermethylierer": "high",
    "Untermethylierer": "high",
    "Hohe Sensitivität": "high",
    "Geringe Schlafqualität": "medium",
    "Kürzere Schlafdauer": "medium",
    "Abendtyp": "medium",
    "Geringere Produktion": "medium",
}
AREA_LABELS = {
    "sattigung_hunger": "Sättigung & Hunger",
    "milchprodukte": "Milchprodukte",
    "glutensensitivitaet": "Gluten-Sensitivität",
    "getreidesensitivitaet": "Getreide-Sensitivität",
    "histamin": "Histamin",
    "apoe": "APOE Status",
    "kohlenhydrate": "Kohlenhydrate",
    "insulin": "Insulin",
    "stoffwechsel": "Stoffwechsel",
    "chronotyp": "Chronotyp",
    "schlafdauer": "Schlafdauer",
    "schlafqualitaet": "Schlafqualität",
    "methylierung": "Methylierung",
    "phase1_detox": "Phase-1-Detox",
    "glutathion": "Glutathion",
    "mitochondrien": "Mitochondrien",
    "umweltgifte": "Umweltgifte",
    "schwermetalle": "Schwermetalle",
    "schilddruese": "Schilddrüse",
    "cortisol": "Cortisol",
    "oestrogen": "Östrogen",
    "testosteron": "Testosteron",
    "vo2max": "VO2max",
    "kraft": "Kraft",
    "schnellkraft": "Schnellkraft",
    "erholung": "Erholung",
}

KEY_FINDING_TRIGGERS = {
    "getreidesensitivitaet": ("Erhöhtes Risiko",
        "Erhöhtes Risiko Getreideverträglichkeit - Weizen, Roggen, Dinkel meiden"),
    "kohlenhydrate": ("Ungünstige Reaktion",
        "Ungünstige Kohlenhydrat-Reaktion - Low-Carb-Ernährung + Berberin als Ergänzung"),
    "methylierung": ("Übermethylierer",
        "Methylierungsvariante - gezielte Unterstützung mit yourEPI Methyl-Modulator"),
    "umweltgifte": ("Hohe Sensitivität",
        "Hohe Umweltgift-Empfindlichkeit - antioxidativer Schutz (Glutathion, ALA, Sauna)"),
    "schlafqualitaet": ("Geringe Schlafqualität",
        "Geringe Schlafqualität + Abendtyp - Schlaf-Optimierungsprotokoll"),
}


def build_key_findings(results: dict, nutrients: dict) -> list:
    findings = []
    for key, (trigger_val, message) in KEY_FINDING_TRIGGERS.items():
        if results.get(key) == trigger_val:
            findings.append(message)
    if nutrients.get("selen") == "erhoehter_bedarf":
        findings.append("Erhöhter Selenbedarf - Selenmethionin + Selenblutmessung")
    if nutrients.get("eisen") == "erhoehter_bedarf":
        findings.append("Erhöhter Eisenbedarf - Ferritin + Transferrin kontrollieren")
    if nutrients.get("vitamin_b1") == "erhoehter_bedarf":
        findings.append("Erhöhter B1-Bedarf - Bioaktiver B-Komplex empfohlen")
    return findings[:8]


# ─────────────────────────────────────────────────────────
# Section builders
# ─────────────────────────────────────────────────────────

def build_toc(client_name: str, styles: dict) -> list:
    """Inhaltsverzeichnis mit anklickbaren Kapitel-Links."""
    story = []

    # Header
    story.append(Spacer(1, 10))
    story.append(Paragraph("Inhaltsverzeichnis",
                            ParagraphStyle("toc_h", fontName=_FONT_BOLD,
                                           fontSize=18, textColor=GREEN_DARK,
                                           leading=22, spaceAfter=6)))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD,
                             spaceAfter=20))

    chapters = [
        ("1", "Genetische Ergebnisse auf einen Blick",
         "Alle relevanten Befunde mit Handlungsbedarf im Überblick", "ch1"),
        ("2", "Supplement-Empfehlungen",
         "Genetisch abgestimmte Nahrungsergänzungen mit Produkt-Links", "ch2"),
        ("3", "Empfohlene Laborwerte",
         "Bluttest-Empfehlungen mit Zielwerten zur Verlaufskontrolle", "ch3"),
        ("4", "Personalisierte Ernährung",
         "Lebensmittelempfehlungen basierend auf Ihrem genetischen Profil", "ch4"),
        ("5", "Lebensstil & Epigenetik",
         "Schlaf, Bewegung, Stressmanagement und Fastenprotokolle", "ch5"),
    ]

    entry_style = ParagraphStyle("toc_e", fontName=_FONT_BOLD,
                                  fontSize=12, textColor=GREEN_DARK,
                                  leading=15)
    desc_style  = ParagraphStyle("toc_d", fontName=_FONT_REG,
                                  fontSize=9, textColor=TEXT_MUTED,
                                  leading=12, spaceAfter=2)
    num_style   = ParagraphStyle("toc_n", fontName=_FONT_BOLD,
                                  fontSize=18, textColor=GOLD,
                                  leading=22, alignment=TA_CENTER)

    for num, title, desc, anchor in chapters:
        num_cell  = Paragraph(num, num_style)
        text_cell = [
            Paragraph(f'<link href="#{anchor}" color="#1a3a1a"><b>{title}</b></link>',
                      entry_style),
            Paragraph(desc, desc_style),
        ]
        row_data = [[num_cell, text_cell]]
        t = Table(row_data, colWidths=[14*mm, INNER_W - 14*mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), BG_SECTION),
            ("BACKGROUND", (0, 0), (0, -1), HexColor("#1a3a1a")),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("LEFTPADDING", (0, 0), (0, -1), 2),
            ("LEFTPADDING", (1, 0), (1, -1), 14),
            ("RIGHTPADDING", (1, 0), (1, -1), 10),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LINEBEFORE", (0, 0), (0, -1), 3, GOLD),
        ]))
        story.append(t)
        story.append(Spacer(1, 6))

    story.append(Spacer(1, 10))
    story.append(Paragraph(
        f"Dieser Bericht wurde persönlich erstellt für: <b>{client_name}</b>",
        ParagraphStyle("toc_f", fontName=_FONT_ITAL, fontSize=9,
                       textColor=TEXT_MUTED, leading=12)))
    story.append(PageBreak())
    return story


def build_cover(client_name: str, date_str: str, styles: dict,
                logo_path: Optional[str] = None) -> list:
    story = []

    # Top: logo area + badge
    if logo_path and Path(logo_path).exists():
        from reportlab.platypus import Image as RLImage
        logo_img = RLImage(logo_path, width=50*mm, height=14*mm, kind="proportional")
        logo_cell = logo_img
    else:
        logo_cell = Paragraph(
            f'<font size="20"><b><font color="#f0d98a">N</font>ATUGENA</b></font>',
            ParagraphStyle("logo", fontName=_FONT_BOLD, fontSize=20,
                           textColor=WHITE, leading=24))

    badge_text = Paragraph(
        "Health Buddy Thorsten<br/>"
        '<font size="7">in Kooperation mit Natugena</font>',
        ParagraphStyle("badge", fontName=_FONT_BOLD, fontSize=9,
                       textColor=WHITE, leading=12, alignment=TA_RIGHT))

    logo_row = Table([[logo_cell, badge_text]],
                     colWidths=[INNER_W * 0.6, INNER_W * 0.4])
    logo_row.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(logo_row)
    story.append(Spacer(1, 30))

    # Gold separator
    story.append(HRFlowable(width="60%", thickness=2.5, color=GOLD,
                             spaceAfter=20))

    # Title
    story.append(Paragraph("Empfehlungen basierend auf<br/>dem YourEPI-Test",
                            styles["cover_title"]))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Personalisierter Empfehlungsbericht · Erstellt von Health Buddy Thorsten",
        styles["cover_subtitle"]))
    story.append(Spacer(1, 30))

    # Meta grid
    meta = [
        ["Klient / Klientin", client_name, "Berater", "Health Buddy Thorsten"],
        ["Erstellt am", date_str, "Gentest-Provider", "YourEpi / Natugena"],
    ]
    meta_style_label = ParagraphStyle("ml", fontName=_FONT_REG,
                                      fontSize=7, textColor=HexColor("#a0cc9a"), leading=9)
    meta_style_val   = ParagraphStyle("mv", fontName=_FONT_BOLD,
                                      fontSize=10, textColor=WHITE, leading=13)

    def meta_cell(label, val):
        return [Paragraph(label, meta_style_label), Paragraph(val, meta_style_val)]

    meta_data = [[meta_cell(meta[0][0], meta[0][1]),
                  meta_cell(meta[0][2], meta[0][3])],
                 [meta_cell(meta[1][0], meta[1][1]),
                  meta_cell(meta[1][2], meta[1][3])]]

    mt = Table(meta_data, colWidths=[INNER_W * 0.5, INNER_W * 0.5])
    mt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HexColor("#1e4a1e")),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#2d6a2d")),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [HexColor("#1e4a1e"), HexColor("#234e23")]),
        ("ROUNDEDCORNERS", [6, 6, 6, 6]),
    ]))
    story.append(mt)
    story.append(Spacer(1, 30))

    # Disclaimer
    story.append(Paragraph(
        "Dieser Bericht dient ausschließlich Informationszwecken und stellt keine medizinische Diagnose, "
        "Behandlungsempfehlung oder Heilungsversprechen dar. Für medizinische Entscheidungen "
        "konsultieren Sie bitte Ihren Arzt oder Heilpraktiker.",
        ParagraphStyle("disc", fontName=_FONT_REG, fontSize=7,
                       textColor=HexColor("#7aaa7a"), leading=11)))
    story.append(PageBreak())
    return story


def build_overview_section(results: dict, nutrients: dict,
                            findings: list, styles: dict) -> list:
    story = []
    story += chapter_header("1", "Übersicht",
                             "Genetische Ergebnisse auf einen Blick", anchor="ch1")
    story.append(Paragraph(
        "Die folgende Übersicht zeigt alle Bereiche mit genetischem <b>Handlungsbedarf</b>. "
        "Nur Ergebnisse, die eine gezielte Reaktion empfehlen, werden hier aufgeführt. "
        "<b>Rot</b> = erhöhtes Risiko oder ungünstige Variante, "
        "<b>Orange</b> = moderater Handlungsbedarf.",
        styles["intro"]))

    # Only show high (red) and medium (orange) — skip green/ok items
    card_items = []
    for key, label in AREA_LABELS.items():
        if key in results:
            level = RESULT_CSS_MAP.get(results[key], "ok")
            if level in ("high", "medium"):
                card_items.append((label, results[key], level))

    # 2-column layout — bigger, more readable
    COL = 2
    rows = []
    for i in range(0, len(card_items), COL):
        row_cells = []
        for j in range(COL):
            if i + j < len(card_items):
                area, result, level = card_items[i + j]
                accent = RED_WARN if level == "high" else ORANGE_WARN
                text_color = RED_WARN if level == "high" else ORANGE_WARN
                cell = [
                    Paragraph(area,
                               ParagraphStyle("da2", fontName=_FONT_SEMI,
                                              fontSize=9, textColor=HexColor("#2a3a20"),
                                              leading=12, spaceAfter=3)),
                    Paragraph(result,
                               ParagraphStyle("dr2", fontName=_FONT_BOLD,
                                              fontSize=11, textColor=text_color,
                                              leading=14)),
                ]
                row_cells.append(cell)
            else:
                row_cells.append("")
        rows.append(row_cells)

    if rows:
        col_w = INNER_W / COL
        gt = Table(rows, colWidths=[col_w] * COL, repeatRows=0)

        ts_cmds = [
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("LEFTPADDING", (0, 0), (-1, -1), 14),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("BACKGROUND", (0, 0), (-1, -1), WHITE),
            ("GRID", (0, 0), (-1, -1), 0.5, GRAY_LINE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]
        for idx, (area, result, level) in enumerate(card_items):
            ri_t = idx // COL
            ci_t = idx % COL
            accent = RED_WARN if level == "high" else ORANGE_WARN
            bg = HexColor("#fff5f5") if level == "high" else HexColor("#fff8f0")
            ts_cmds.append(("LINEBEFORE", (ci_t, ri_t), (ci_t, ri_t), 4, accent))
            ts_cmds.append(("BACKGROUND", (ci_t, ri_t), (ci_t, ri_t), bg))

        gt.setStyle(TableStyle(ts_cmds))
        story.append(gt)
        story.append(Spacer(1, 16))

    # Key findings callout — larger, prominent
    if findings:
        bullets = "".join(f"• {f}<br/>" for f in findings)
        story.append(callout("!", "Wichtigste Handlungsfelder",
                             bullets, style="warn"))
        story.append(Spacer(1, 8))

    return story


def build_supplement_section(supplements: list, results: dict, styles: dict) -> list:
    story = [PageBreak()]
    story += chapter_header("2", "Nahrungsergänzung", "Supplement-Empfehlungen", anchor="ch2")
    story.append(Paragraph(
        "Die Empfehlungen sind in zwei Gruppen gegliedert: <b>Basis-Supplemente</b> empfehle ich "
        "grundsätzlich jedem meiner Klienten als Grundversorgung. Die <b>Gezielten Ergänzungen</b> "
        "sind direkt auf Ihre genetischen Befunde abgestimmt. Starten Sie schrittweise — "
        "eine neue Ergänzung zur Zeit. Alle Produkte über Ihren Berater oder den Natugena-Shop.",
        styles["intro"]))

    # Methylation note (nuanced)
    if results.get("methylierung") == "Übermethylierer":
        story.append(KeepTogether([
            callout("i", "Hinweis zur Methylierungsvariante",
                    "Ihr Gentest zeigt eine <b>Methylierungsvariante</b>. Das bedeutet nicht "
                    "automatisch eine klinische Übermethylierung. Der <b>yourEPI Methyl-Modulator</b> "
                    "unterstützt gezielt die Balance — die enthaltenen bioaktiven B-Vitamine sind "
                    "sorgfältig dosiert. Bei Unsicherheiten Homocystein messen lassen "
                    "(Zielwert: &lt; 7 µmol/l).",
                    style="info"),
            Spacer(1, 10)
        ]))

    # Split into basis and gezielt
    basis_supps   = [s for s in supplements if s.get("category") == "basis"]
    gezielt_supps = [s for s in supplements if s.get("category") != "basis"]

    headers    = ["Supplement & Beschreibung", "Priorität", "Marke",
                  "Produkt", "Einnahme", "Empfehlung / Hintergrund"]
    col_widths = [42*mm, 16*mm, 16*mm, 36*mm, 26*mm, 39*mm]

    def make_h_row(label: str, text_color=WHITE) -> list:
        """Returns a full-span category header row."""
        return [Paragraph(label, ParagraphStyle(
            "cat_lbl", fontName=_FONT_BOLD, fontSize=8, textColor=text_color, leading=10)),
                "", "", "", "", ""]

    def make_col_header() -> list:
        return [Paragraph(h, ParagraphStyle("th", fontName=_FONT_BOLD,
                          fontSize=7, textColor=WHITE, leading=9))
                for h in headers]

    def make_data_row(s: dict) -> list:
        name_cell = [
            Paragraph(s["name"], styles["cell_name"]),
            Paragraph(s.get("description", "")[:100] +
                      ("…" if len(s.get("description", "")) > 100 else ""),
                      styles["cell_detail"]),
        ]
        product_url = s.get("url", "")
        if product_url:
            product_cell = [
                Paragraph(f'<link href="{product_url}"><b>{s["product"]}</b></link>',
                          styles["cell_normal"]),
                Paragraph('<link href="' + product_url + '">» Produkt ansehen</link>',
                          styles["cell_link"]),
            ]
        else:
            product_cell = [Paragraph(f"<b>{s['product']}</b>", styles["cell_normal"])]
        return [
            name_cell,
            priority_badge(s.get("priority", "STANDARD")),
            brand_tag(s.get("brand", "Natugena")),
            product_cell,
            Paragraph(s.get("dosage", ""), styles["cell_small"]),
            Paragraph(s.get("reason", ""), styles["cell_small"]),
        ]

    rows = []
    cat_rows   = []   # indices of category-header rows
    col_header_rows = []  # indices of column-header rows

    if basis_supps:
        cat_rows.append(len(rows))
        rows.append(make_h_row("BASIS-SUPPLEMENTIERUNG"))
        col_header_rows.append(len(rows))
        rows.append(make_col_header())
        for s in basis_supps:
            rows.append(make_data_row(s))

    if gezielt_supps:
        cat_rows.append(len(rows))
        rows.append(make_h_row("GEZIELTE ERGÄNZUNGEN — genetisch abgestimmt", GREEN_DARK))
        col_header_rows.append(len(rows))
        rows.append(make_col_header())
        for s in gezielt_supps:
            rows.append(make_data_row(s))

    if not rows:
        return story

    t = Table(rows, colWidths=col_widths)
    ts_cmds = [
        ("LEFTPADDING",  (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING",   (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ("GRID",         (0, 0), (-1, -1), 0.3, GRAY_LINE),
        ("FONTSIZE",     (0, 0), (-1, -1), 8.5),
    ]
    # Category header rows
    for ri in cat_rows:
        ts_cmds += [
            ("SPAN",           (0, ri), (-1, ri)),
            ("BACKGROUND",     (0, ri), (-1, ri), GREEN_DARK),
            ("TOPPADDING",     (0, ri), (-1, ri), 8),
            ("BOTTOMPADDING",  (0, ri), (-1, ri), 8),
            ("LEFTPADDING",    (0, ri), (-1, ri), 10),
        ]
    # Gezielt category uses gold accent line instead
    if len(cat_rows) > 1:
        gi = cat_rows[1]
        ts_cmds += [
            ("BACKGROUND",  (0, gi), (-1, gi), GOLD),
            ("TEXTCOLOR",   (0, gi), (-1, gi), GREEN_DARK),
        ]
    # Column header rows (dark green like main header)
    for ri in col_header_rows:
        ts_cmds += [
            ("BACKGROUND",    (0, ri), (-1, ri), GREEN_DARK),
            ("TOPPADDING",    (0, ri), (-1, ri), 5),
            ("BOTTOMPADDING", (0, ri), (-1, ri), 5),
        ]
    # Alternating row backgrounds for data rows
    all_special = set(cat_rows + col_header_rows)
    data_rows = [i for i in range(len(rows)) if i not in all_special]
    for idx, ri in enumerate(data_rows):
        bg = WHITE if idx % 2 == 0 else BG_SECTION
        ts_cmds.append(("BACKGROUND", (0, ri), (-1, ri), bg))

    t.setStyle(TableStyle(ts_cmds))
    story.append(t)
    story.append(Spacer(1, 8))
    return story


def build_lab_section(lab_tests: dict, styles: dict) -> list:
    story = [PageBreak()]
    story += chapter_header("3", "Diagnostik", "Empfohlene Laborwerte", anchor="ch3")
    story.append(Paragraph(
        "Bei genetischen Prädispositionen ist regelmäßiges Monitoring der Laborwerte essenziell — "
        "Gene sind ein Risikoprofil, keine Diagnose. Die folgenden Tests helfen, den tatsächlichen "
        "Status zu ermitteln und den Erfolg von Supplementierungen zu messen.",
        styles["intro"]))

    for lab_key, lab_section in lab_tests.items():
        prio = lab_section["priority"]
        prio_colors = {
            "SEHR HOCH": (HexColor("#fde8e6"), RED_WARN),
            "HOCH": (HexColor("#fef0e0"), ORANGE_WARN),
            "MITTEL": (HexColor("#fffbda"), GOLD),
        }
        bg, accent = prio_colors.get(prio, (BG_SECTION, GREEN_MID))

        # Title row
        title_row = [[
            Paragraph(f"<b>{lab_section['title']}</b>",
                      ParagraphStyle("lt", fontName=_FONT_BOLD,
                                     fontSize=10, textColor=GREEN_DARK, leading=13)),
            priority_badge(prio),
        ]]
        title_t = Table(title_row, colWidths=[INNER_W - 25*mm, 25*mm])
        title_t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BACKGROUND", (0, 0), (-1, -1), bg),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (0, -1), 12),
            ("LINEBEFORE", (0, 0), (0, -1), 4, accent),
        ]))

        # Test rows
        test_rows = []
        for test in lab_section["tests"]:
            reason = test["reason"]
            # Visually split "Zielwert" hint if present
            # Split reason from Zielwert hint for clearer display
            zielwert_marker = None
            for sep in [" — Zielwert", ". Zielwert", "\nZielwert"]:
                if sep in reason:
                    idx = reason.index(sep)
                    zielwert_marker = reason[idx + len(sep):]
                    reason = reason[:idx]
                    break
            if "Zielwert:" in reason:
                parts = reason.split("Zielwert:", 1)
                reason = parts[0]
                zielwert_marker = ": " + parts[1]
            if zielwert_marker:
                display = (f"{reason}<br/>"
                           f'<font color="#2e7d32"><b>Zielwert{zielwert_marker}</b></font>')
            else:
                display = reason
            reason_para = Paragraph(display,
                ParagraphStyle("tr", fontName=_FONT_REG,
                               fontSize=8, textColor=TEXT_MUTED, leading=12))
            test_rows.append([
                Paragraph(f"<b>{test['name']}</b>",
                           ParagraphStyle("tn", fontName=_FONT_BOLD,
                                          fontSize=8.5, textColor=GREEN_DARK, leading=12)),
                reason_para,
            ])

        test_t = Table(test_rows, colWidths=[INNER_W * 0.42, INNER_W * 0.58])
        test_t.setStyle(TableStyle([
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("GRID", (0, 0), (-1, -1), 0.3, GRAY_LINE),
            ("BACKGROUND", (0, 0), (-1, -1), bg),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [bg, WHITE]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))

        story.append(KeepTogether([
            title_t, test_t, Spacer(1, 10)
        ]))

    story.append(callout(
        "i",
        "Labordiagnostik-Hinweis",
        "Für spezialisierte Mikronährstoff- und Funktionsdiagnostik empfehle ich <b>IMD Berlin</b>, "
        "<b>Labordiagnostik Nord</b> oder <b>Medivere</b>. Basis-Laborwerte über Hausarzt. "
        "Monitoring alle 3–6 Monate bei aktiver Supplementierung.",
        style="info"
    ))
    story.append(Spacer(1, 8))
    return story


def build_nutrition_section(results: dict, styles: dict) -> list:
    story = [PageBreak()]
    story += chapter_header("4", "Ernährung",
                             "Personalisierte Ernährungsempfehlungen", anchor="ch4")
    story.append(Paragraph(
        "Basierend auf Ihrem genetischen Profil ergeben sich folgende Ernährungsstrategien. "
        "Diese Empfehlungen berücksichtigen Makro- und Mikronährstoff-Ergebnisse, "
        "Unverträglichkeiten und Ihren Stoffwechseltyp.",
        styles["intro"]))

    # Kohlenhydrate
    story += section_header("Kohlenhydrate & Glykämische Last", styles)
    if results.get("kohlenhydrate") == "Ungünstige Reaktion":
        story.append(callout("!",
            "Ungünstige Kohlenhydrat-Reaktion + Getreideverträglichkeitsproblem",
            "Ihr Gentest zeigt eine doppelte Herausforderung: Ihr Körper reagiert genetisch "
            "ungünstig auf Kohlenhydrate <b>und</b> hat ein erhöhtes Problem mit Getreide. "
            "Eine <b>Low-Carb-Ernährung</b> mit Weglassen von Weizen, Roggen und Dinkel "
            "ist Ihre wichtigste Basisstrategie.", style="critical"))
        story.append(Spacer(1, 8))

    kh_data = [
        [
            [Paragraph("Besser meiden", ParagraphStyle("rh", fontName=_FONT_BOLD,
                        fontSize=10, textColor=HexColor("#c0392b"), leading=13)),
             Paragraph("• Weizen, Dinkel, Roggen, Gerste<br/>"
                       "• Zucker, Süßgetränke, Weißmehlprodukte<br/>"
                       "• Schnell verdauliche Stärken (Weißreis, Pommes, Cornflakes)<br/>"
                       "• Industriell verarbeitete Lebensmittel mit Zusatzstoffen",
                       styles["callout_text"])],
            [Paragraph("Gut vertraglich / Empfohlen", ParagraphStyle("rh2",
                        fontName=_FONT_BOLD, fontSize=10, textColor=GREEN_MID, leading=13)),
             Paragraph("• Pseudogetreide: Quinoa, Buchweizen, Hirse, Amaranth<br/>"
                       "• Gemüse in großen Mengen (besonders grünes Blattgemüse)<br/>"
                       "• Hülsenfrüchte als Kohlenhydratquelle<br/>"
                       "• Beeren &amp; Früchte (wenig Stärke, viele Antioxidantien)",
                       styles["callout_text"])],
        ]
    ]
    kh_t = Table(kh_data, colWidths=[INNER_W * 0.5, INNER_W * 0.5])
    kh_t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), HexColor("#fff5f5")),
        ("BACKGROUND", (1, 0), (1, -1), HexColor("#f5faf5")),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("LINEBEFORE", (0, 0), (0, -1), 3, RED_WARN),
        ("LINEBEFORE", (1, 0), (1, -1), 3, GREEN_MID),
        ("GRID", (0, 0), (-1, -1), 0.3, GRAY_LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(kh_t)
    story.append(Spacer(1, 10))

    # Fette
    story += section_header("Fette & Fettsäuren", styles)
    fat_data = [
        [
            [Paragraph("APOE e3/e3 — Günstige Ausgangslage",
                        ParagraphStyle("fh", fontName=_FONT_BOLD,
                                       fontSize=10, textColor=GREEN_DARK, leading=13)),
             Paragraph("• Normale Reaktion auf gesättigte Fette — moderate Mengen OK<br/>"
                       "• <b>Natives Olivenöl extra</b> als Hauptfettquelle<br/>"
                       "• Omega-3-reich: fetter Seefisch 2–3×/Woche<br/>"
                       "• Avocado, Walnüsse, Leinsamen",
                       styles["callout_text"])],
        ]
    ]
    fat_t = Table(fat_data, colWidths=[INNER_W])
    fat_t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BG_SECTION),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("LINEBEFORE", (0, 0), (0, -1), 3, GREEN_LIGHT),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(fat_t)
    story.append(Spacer(1, 10))

    # Mikro
    story += section_header("Protein, Mikronährstoffe & Lebensmittel", styles)
    mikro_data = [
        [
            [Paragraph("Protein & Eisenversorgung",
                        ParagraphStyle("mh", fontName=_FONT_BOLD,
                                       fontSize=9, textColor=GREEN_DARK, leading=12)),
             Paragraph("• Erhöhter <b>Eisenbedarf</b>: rotes Fleisch 2–3×/Woche, Leber<br/>"
                       "• Eisenabsorption mit Vitamin C kombinieren<br/>"
                       "• Kaffee/Tee nicht direkt zu eisenreichen Mahlzeiten<br/>"
                       "• Moderater Proteinbedarf — ausgewogen aus Tier & Pflanze",
                       styles["callout_text"])],
            [Paragraph("Vitamin A & Selen — natürliche Quellen bevorzugen",
                        ParagraphStyle("mh2", fontName=_FONT_BOLD,
                                       fontSize=9, textColor=GREEN_DARK, leading=12)),
             Paragraph("• <b>Vitamin A:</b> Leber, Eigelb, Butter (kein Beta-Carotin!)<br/>"
                       "• <b>Selen:</b> 2–3 Paranüsse/Tag oder Fisch<br/>"
                       "• Vitamin B1: Hülsenfrüchte, Schweinefleisch<br/>"
                       "• Fermentierte LM täglich (Kefir, Kimchi, Sauerkraut)",
                       styles["callout_text"])],
        ]
    ]
    mikro_t = Table(mikro_data, colWidths=[INNER_W * 0.5, INNER_W * 0.5])
    mikro_t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BG_SECTION),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("LINEBEFORE", (0, 0), (-1, -1), 3, GREEN_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.3, GRAY_LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(mikro_t)
    story.append(Spacer(1, 10))

    # Methylierung
    story += section_header("Methylierungsvariante — Ernährungshinweise", styles)
    meth_data = [
        [
            [Paragraph("Besser meiden",
                        ParagraphStyle("meth1", fontName=_FONT_BOLD,
                                       fontSize=10, textColor=RED_WARN, leading=13)),
             Paragraph("• Stark angereicherte Cerealien (hoher Folsäuregehalt)<br/>"
                       "• Exzessiver Koffeinkonsum (&gt; 4 Tassen/Tag)<br/>"
                       "• Hochverarbeitete Lebensmittel mit synthetischen Zusätzen<br/>"
                       "• Alkohol (beeinträchtigt Methylierungsbalance)",
                       styles["callout_text"])],
            [Paragraph("Empfohlen bei Methylierungsvariante",
                        ParagraphStyle("meth2", fontName=_FONT_BOLD,
                                       fontSize=10, textColor=GREEN_DARK, leading=13)),
             Paragraph("• Eiweißreich: Fleisch, Fisch, Eier (liefern Methionin)<br/>"
                       "• Grüner Tee (EGCG — ausgleichend auf Methylierungswege)<br/>"
                       "• Folat aus natürlichen Quellen: Leber, grünes Blattgemüse<br/>"
                       "• Glycin-reich: Knochenbrühe, Kollagenpeptide",
                       styles["callout_text"])],
        ]
    ]
    meth_t = Table(meth_data, colWidths=[INNER_W * 0.5, INNER_W * 0.5])
    meth_t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), HexColor("#fff5f5")),
        ("BACKGROUND", (1, 0), (1, -1), BG_SECTION),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("LINEBEFORE", (0, 0), (0, -1), 3, RED_WARN),
        ("LINEBEFORE", (1, 0), (1, -1), 3, GREEN_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.3, GRAY_LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(meth_t)
    story.append(Spacer(1, 8))
    return story


def build_lifestyle_section(results: dict, styles: dict) -> list:
    story = [PageBreak()]
    story += chapter_header("5", "Lebensstil",
                             "Lebensstilmaßnahmen & Epigenetik", anchor="ch5")
    story.append(Paragraph(
        "Lebensstilmaßnahmen können Gene nicht verändern, aber deren Expression erheblich "
        "beeinflussen (Epigenetik). Die folgenden Empfehlungen sind direkt auf Ihre spezifischen "
        "genetischen Risikobereiche zugeschnitten.",
        styles["intro"]))

    def lifestyle_block(icon, title, bullets_left, bullets_right=None):
        left_content = [Paragraph(f"<b>{title}</b>",
                                   ParagraphStyle("lbt", fontName=_FONT_BOLD,
                                                  fontSize=11, textColor=GREEN_DARK,
                                                  leading=14)),
                         Spacer(1, 6)]
        for b in bullets_left:
            left_content.append(
                Paragraph(f"• {b}", styles["bullet"]))
        if bullets_right:
            right_content = [Spacer(1, 18)]
            for b in bullets_right:
                right_content.append(
                    Paragraph(f"• {b}", styles["bullet"]))
            data = [[left_content, right_content]]
            t = Table(data, colWidths=[INNER_W * 0.5, INNER_W * 0.5])
        else:
            data = [[left_content]]
            t = Table(data, colWidths=[INNER_W])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), BG_SECTION),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("LEFTPADDING", (0, 0), (-1, -1), 14),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ("LINEBEFORE", (0, 0), (0, -1), 3, GOLD),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        return [KeepTogether([t, Spacer(1, 10)])]

    # Schlaf
    story += lifestyle_block(
        "🌙", "Schlaf-Optimierung (Abendtyp + geringe Schlafqualität)",
        ["<b>Zubettgehzeit:</b> Als Abendtyp realistische Schlafzeit 23–24 Uhr, kein erzwungenes Frühaufstehen",
         "<b>Schlafrituale:</b> 1 h vor Schlaf kein Bildschirm, Dunkelheit, Kühle 18–20°C",
         "<b>Melatonin-Timing:</b> 0,5–1 mg Melatonin 30–60 min vor gewünschter Schlafzeit",
         "<b>Magnesium L-Threonat:</b> Abends — verbessert Schlafarchitektur neuronal"],
        ["<b>Koffein-Cutoff:</b> Als schneller Metabolisierer vor 14 Uhr konsumieren",
         "<b>Chronobiologie:</b> Mahlzeiten zeitlich früh legen (letzte Mahlzeit vor 19 Uhr)",
         "<b>Schlafmessung:</b> Oura Ring / Garmin / Whoop zur Schlafqualitätskontrolle",
         "<b>Atemübungen:</b> 4-7-8-Methode oder Box-Breathing vor dem Einschlafen"]
    )

    # Toxine
    story += lifestyle_block(
        "🛡", "Toxin-Reduktion (Hohe Umweltgift-Sensitivität)",
        ["<b>Luftqualität:</b> HEPA-Luftreiniger im Schlaf- und Arbeitsbereich",
         "<b>Wasser:</b> Gefiltertes Wasser (Aktivkohle- oder Umkehrosmosefilter)",
         "<b>Plastik:</b> BPA-freie Behälter, kein Erhitzen in Plastikgefäßen",
         "<b>Kosmetik:</b> Low-Tox-Produkte (EWG-geprüft), kein konventionelles Parfüm"],
        ["<b>Ernährung:</b> Bio-Produkte priorisieren (besonders Dirty Dozen)",
         "<b>Sauna:</b> 2–3×/Woche für Toxinausleitung über Schweiß",
         "<b>Schimmel:</b> Wohnräume auf Schimmelbelastung testen",
         "<b>Haushalt:</b> Reinigungsmittel durch natürliche Alternativen ersetzen"]
    )

    # Sport
    story += lifestyle_block(
        "⚡", "Bewegung & Sport (VO2max-Potenzial + Schnellkraft)",
        ["<b>Training-Mix:</b> Ihre Genetik begünstigt Ausdauer & Schnellkraft — HIIT und Ausdauertraining kombinieren",
         "<b>VO2max:</b> Intervall-Läufe, Radfahren, Schwimmen bei 80–90% HFmax",
         "<b>Kraft:</b> 2–3×/Woche Compound-Übungen (Squat, Deadlift, Press)",
         "<b>Nüchterntraining:</b> Aktiviert AMPK, verbessert Insulinsensitivität",
         "<b>Trainingszeit:</b> Als Abendtyp optimal 15–19 Uhr"]
    )

    # Stress
    story += lifestyle_block(
        "🧘", "Stressmanagement (Geringere Cortisol-Produktion)",
        ["<b>Vorsicht:</b> Geringe Cortisolproduktion kann bei Dauerstress zur Nebennierenschwäche führen",
         "<b>Adaptogene:</b> Ashwagandha KSM-66 (300–600 mg/Tag) stabilisiert HPA-Achse",
         "<b>Meditation:</b> 10–20 min täglich, HRV-Monitoring empfohlen"],
        ["<b>Cortisol-Tagesprofil:</b> Speicheltest (4-Punkte-Messung) beim Arzt",
         "<b>Cold Exposure:</b> Kalte Dusche morgens aktiviert Noradrenalin",
         "<b>Soziale Verbindung:</b> Regelmäßige positive Interaktion senkt Stresshormonlevel"]
    )

    # Fasten
    story += lifestyle_block(
        "⏱", "Intermittierendes Fasten & Autophagie",
        ["<b>16:8 Intervallfasten:</b> Besonders empfohlen bei hohem Stoffwechsel und ungünstiger KH-Reaktion",
         "<b>Autophagie:</b> 18–24h Fasten 1×/Monat regt Zellreinigung an",
         "<b>Hydration:</b> Minimum 2–2,5 l gefiltertes Wasser täglich",
         "<b>Alkohol:</b> Max. 1–2 Gläser/Woche trotz effizienten Alkohol-Stoffwechsels",
         "<b>Koffein:</b> Als schneller Metabolisierer bis 3 Tassen/Tag gut verträglich"]
    )

    return story


# ─────────────────────────────────────────────────────────
# Main render function
# ─────────────────────────────────────────────────────────

def render_report(recommendations: dict, output_path: str,
                  logo_path: Optional[str] = None) -> str:
    parsed = recommendations["parsed"]
    client_name = parsed.get("client_name", "Kunde/Kundin")
    date_str = datetime.now().strftime("%d.%m.%Y")
    styles = build_styles()

    findings = build_key_findings(parsed["results"], parsed["nutrients"])

    doc = BaseDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        title=f"Empfehlungen basierend auf dem YourEPI-Test — {client_name}",
        author="Health Buddy Thorsten × Natugena",
    )

    cover_frame = Frame(0, 0, PAGE_W, PAGE_H,
                        leftPadding=MARGIN, rightPadding=MARGIN,
                        topPadding=25*mm, bottomPadding=16*mm, id="cover")

    normal_frame = Frame(MARGIN, 18*mm, INNER_W, PAGE_H - 38*mm,
                         leftPadding=0, rightPadding=0,
                         topPadding=0, bottomPadding=0, id="normal")

    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[cover_frame],
                     onPage=cover_page_template),
        PageTemplate(id="Normal", frames=[normal_frame],
                     onPage=normal_page_template),
    ])

    story = []
    story.append(NextPageTemplate("Cover"))
    story += build_cover(client_name, date_str, styles, logo_path=logo_path)

    story.append(NextPageTemplate("Normal"))
    story += build_toc(client_name, styles)
    story += build_overview_section(parsed["results"], parsed["nutrients"],
                                    findings, styles)
    story += build_supplement_section(recommendations["supplements"],
                                      parsed["results"], styles)
    story += build_lab_section(recommendations["lab_tests"], styles)
    story += build_nutrition_section(parsed["results"], styles)
    story += build_lifestyle_section(parsed["results"], styles)

    doc.build(story)
    print(f"✓ PDF erstellt: {output_path}")
    return output_path
