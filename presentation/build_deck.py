"""Build a plain 5-slide deck on the stock Office template (widened to 16:9)."""

import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# Output path: first argument, or AI_news_Europe.pptx next to this script.
out = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(Path(__file__).with_name("AI_news_Europe.pptx"))
)
prs = Presentation()  # stock "Office Theme" template, 4:3

# Widen to 16:9 and stretch master/layout placeholders horizontally so the
# default layouts still fill the slide.
old_w = prs.slide_width
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
sx = prs.slide_width / old_w
sy = prs.slide_height / Inches(7.5)
for container in [prs.slide_master, *prs.slide_layouts]:
    for sh in container.shapes:
        # only shapes with their own position; inherited ones follow the master
        if sh._element.xpath("./p:spPr/a:xfrm"):
            sh.left, sh.width = int(sh.left * sx), int(sh.width * sx)

L_TITLE, L_CONTENT, L_TWO, L_TITLE_ONLY = (prs.slide_layouts[i] for i in (0, 1, 3, 5))
GREY = RGBColor(0x59, 0x59, 0x59)


def bullets(tf, items, size=20):
    """items: list of (text, level)."""
    tf.clear()
    for i, (text, lvl) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text, p.level = text, lvl
        p.font.size = Pt(size if lvl == 0 else size - 2)
        p.space_after = Pt(6)


def picture_box(slide, x, y, w, h, label):
    """Empty dashed frame marking where a picture should be added by hand."""
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    box.fill.background()
    box.line.color.rgb = RGBColor(0xA6, 0xA6, 0xA6)
    box.line.dash_style = 4  # dash
    box.shadow.inherit = False
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = label
    p.alignment = PP_ALIGN.CENTER
    p.font.size, p.font.color.rgb, p.font.italic = Pt(14), GREY, True
    box.name = "Picture placeholder"


def drop(ph):
    ph._element.getparent().remove(ph._element)


# 1 ── Title ──────────────────────────────────────────────────────────────
s = prs.slides.add_slide(L_TITLE)
s.shapes.title.text = "US–Europe AI Shock Spillovers"
sub = s.placeholders[1].text_frame
sub.text = "Event study and difference-in-differences"
for line in ["Nikolas Nosál", "Analysis of Financial Data (ENC-AFD) · MENDELU, PEF"]:
    p = sub.add_paragraph()
    p.text = line
    p.font.size, p.font.color.rgb = Pt(18), GREY

# 2 ── Why: the idea ─────────────────────────────────────────────────────
s = prs.slides.add_slide(L_TWO)
s.shapes.title.text = "A US AI sell-off reached European suppliers within hours"
left, right = s.placeholders[1], s.placeholders[2]
bullets(
    left.text_frame,
    [
        (
            "Europe does not build frontier AI models, but it makes the equipment and power behind them (ASML, Infineon, Schneider Electric)",
            0,
        ),
        (
            "Do European stocks react abnormally to US AI shocks (DeepSeek, Nvidia earnings)?",
            0,
        ),
        ("The release of DeepSeek shows it can happen, but is it systematic?", 0),
    ],
    size=22,
)
x, y, w, h = right.left, right.top, right.width, right.height
drop(right)
cd = CategoryChartData()
cd.categories = ["Nvidia", "EU AI-linked", "EU non-AI"]
cd.add_series("Return on 27 Jan 2025 (%)", (-17.0, -7.5, 1.7))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, w, h - Inches(0.4), cd)
ch = gf.chart
ch.has_legend = False
ch.has_title = True
ch.chart_title.text_frame.text = "Return on 27 Jan 2025 (%)"
ch.chart_title.text_frame.paragraphs[0].font.size = Pt(16)
pl = ch.plots[0]
ser = pl.series[0]
ser.invert_if_negative = False
ser.format.fill.solid()
from pptx.enum.dml import MSO_THEME_COLOR

ser.format.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1
pl.has_data_labels = True
pl.data_labels.number_format, pl.data_labels.number_format_is_linked = "0.0", False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(14)
ch.value_axis.has_major_gridlines = False
ch.value_axis.tick_labels.font.size = Pt(12)
ch.category_axis.tick_labels.font.size = Pt(14)
from pptx.enum.chart import XL_TICK_LABEL_POSITION

ch.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
src = s.shapes.add_textbox(x, y + h - Inches(0.35), w, Inches(0.35))
src.text_frame.text = "Equal-weighted group averages, 10 firms each. Source: Yahoo Finance, own calculation (deepseek.py)."
src.text_frame.paragraphs[0].font.size = Pt(11)
src.text_frame.paragraphs[0].font.color.rgb = GREY
s.notes_slide.notes_text_frame.text = (
    "Europe has almost no AI developers. It sells to them: lithography machines, chips, electricity. "
    "So European AI exposure is indirect, through the supply chain. When DeepSeek showed that AI could "
    "be trained much more cheaply, Nvidia fell 17 percent. European AI suppliers fell 7.5 percent, mostly before "
    "the US market opened, while European firms without AI exposure rose. But that is one day, "
    "so the question is whether it is a pattern."
)

# 3 ── What: research questions ───────────────────────────────────────────
s = prs.slides.add_slide(L_TWO)
s.shapes.title.text = "Project questions"
left, right = s.placeholders[1], s.placeholders[2]
bullets(
    left.text_frame,
    [
        ("1. When US AI stocks crash, do European AI suppliers crash too?", 0),
        ("2. Did European AI stocks start moving like US AI stocks after ChatGPT?", 0),
        ("3. Is it about AI, or do European stocks copy any big US shock?", 0),
        ("4. Does Europe react on the same day, or one day later?", 0),
    ],
    size=26,
)
x, y, w, h = right.left, right.top, right.width, right.height
drop(right)
# S&P 500 one-week heat map (Finviz), fitted to the column width
pic = s.shapes.add_picture(str(Path(__file__).with_name("stock.png")), x, y, width=w)
pic.top = y + Inches(0.3)
pic.name = "S&P 500 weekly map"
cap = s.shapes.add_textbox(x, pic.top + pic.height + Inches(0.1), w, Inches(1.0))
cap.text_frame.word_wrap = True
cap.text_frame.text = (
    "S&P 500, one-week performance to 23 Nov 2026: a broad sell-off with large losses "
    "in AI chips (NVDA −13%, AMD −12%, MU −13%) around Nvidia news and the Anthropic IPO."
)
p2 = cap.text_frame.add_paragraph()
p2.text = "Source: Finviz.com"
for p in cap.text_frame.paragraphs:
    p.font.size = Pt(12)
    p.font.color.rgb = GREY
s.notes_slide.notes_text_frame.text = (
    "My project measures how shocks in US AI stocks change the returns, co-movement and volatility "
    "of European stocks. Four simple questions. One: is the reaction real? Two: is it new, meaning "
    "has the link tightened since ChatGPT? Three: is it about AI, or about any US shock? For that I use "
    "a big US shock that had nothing to do with AI, the Liberation Day tariffs. Four: how fast does the "
    "news cross the Atlantic, the same day or the next? The map shows this week: AI chip stocks such as "
    "Nvidia, AMD and Micron lost 12 to 13 percent, while most large stocks lost 2 to 5 percent. That is the kind "
    "of shock I study."
)

# 4 ── Data ────────────────────────────────────────────────────────────────
s = prs.slides.add_slide(L_TITLE_ONLY)
s.shapes.title.text = "Project Data"
rows = [
    ("Group", "Example firms", "Role"),
    (
        "US AI",
        "Nvidia, AMD, Broadcom, Microsoft, Alphabet, Meta, TSMC, …",
        "Source of the shock",
    ),
    (
        "EU AI-linked",
        "ASML, ASM Intl., BE Semi, Infineon, STMicro, Schneider, SAP, …",
        "Treatment",
    ),
    (
        "EU control",
        "Nestlé, Unilever, L'Oréal, AB InBev, Allianz, Iberdrola, …",
        "Comparison",
    ),
]
tx, ty, tw = Inches(0.6), Inches(1.75), Inches(12.1)
tbl = s.shapes.add_table(len(rows), 3, tx, ty, tw, Inches(2.4)).table
for j, wd in enumerate((2.2, 7.3, 2.6)):
    tbl.columns[j].width = Inches(wd)
for i, r in enumerate(rows):
    for j, val in enumerate(r):
        c = tbl.cell(i, j)
        c.text = val
        c.text_frame.paragraphs[0].font.size = Pt(16)
        c.text_frame.paragraphs[0].font.bold = i == 0 or j == 0
box = s.shapes.add_textbox(tx, Inches(4.6), tw, Inches(2.4))
bullets(
    box.text_frame,
    [
        ("Source: Yahoo Finance, daily prices, 2021–2026", 0),
        ("The firms are examples and may change; the source stays the same", 0),
        ("Groups are fixed by a rule before looking at the results", 0),
    ],
    size=20,
)
box.text_frame.word_wrap = True
s.notes_slide.notes_text_frame.text = (
    "I compare two groups of European stocks on the same days; they differ only in AI exposure. "
    "The control group (consumer goods, insurance, utilities) feels interest rates and the euro but not AI. "
    "Whatever moves both groups is general market movement; whatever moves only the AI-linked group "
    "is the AI effect. The data are public daily prices from Yahoo Finance. The list of firms is an example "
    "and may change as I finalise the groups, but the source stays the same. Europe closes before America, "
    "so a US shock after the European close shows up in European prices the next day."
)

# 5 ── Model ───────────────────────────────────────────────────────────────
s = prs.slides.add_slide(L_CONTENT)
s.shapes.title.text = "Project model proposal"
bullets(
    s.placeholders[1].text_frame,
    [
        ("Shock days: compare each stock's return with what is normal for it", 0),
        (
            "Before and after ChatGPT: compare AI-linked stocks with other European stocks",
            0,
        ),
        ("Non-AI shock: repeat the test on the Liberation Day tariffs", 0),
        ("Timing: check whether the US moves first and Europe follows", 0),
        (
            'Test data: "normal" is estimated on calm days before each shock, then tested on the shock days',
            0,
        ),
    ],
    size=26,
)
s.notes_slide.notes_text_frame.text = (
    "Each question has a simple test. First, an event study: I estimate what a stock's normal return is, "
    "and anything beyond it on a shock day is the effect. Second, a difference-in-differences comparison: "
    "AI-linked European stocks against other European stocks, before and after ChatGPT, so market-wide "
    "moves cancel out. Third, the same test on a non-AI shock, the tariffs, to see if the reaction is "
    "specific to AI. Fourth, a time-series model to see who moves first. The data are split: what is "
    "normal is estimated on calm days before each shock, and the shock days are the test. If the answers are yes, a "
    "European investor in AI stocks is exposed to US AI spending."
)

for sl in list(prs.slides)[1:]:
    for p in sl.shapes.title.text_frame.paragraphs:
        p.font.size = Pt(36)

# 6 ── Thank you ──────────────────────────────────────────────────────────
s = prs.slides.add_slide(L_TITLE)
s.shapes.title.text = "Thank you for your attention"
drop(s.placeholders[1])

prs.core_properties.title = "US–Europe AI Shock Spillovers"
prs.core_properties.author = "Nikolas Nosál"
prs.save(out)
print("saved", out)
