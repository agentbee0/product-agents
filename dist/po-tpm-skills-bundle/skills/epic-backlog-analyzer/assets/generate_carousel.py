#!/usr/bin/env python3
"""Generate a 3-page LinkedIn carousel PDF for the Epic Backlog Analyzer."""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

# LinkedIn carousel is square — use 1080x1080pt
W = 1080
H = 1080

# Brand palette
BG_DARK    = HexColor("#0A0A0F")      # near-black background
BG_CARD    = HexColor("#12121A")      # slightly lighter card
ACCENT     = HexColor("#6366F1")      # indigo accent
ACCENT2    = HexColor("#A78BFA")      # violet secondary
GREEN      = HexColor("#34D399")      # healthy green
AMBER      = HexColor("#FBBF24")      # warning amber
RED        = HexColor("#F87171")      # critical red
WHITE      = HexColor("#FFFFFF")
LIGHT_GRAY = HexColor("#94A3B8")
MID_GRAY   = HexColor("#334155")
RULE       = HexColor("#1E1E2E")

OUT = "epic-backlog-analyzer-carousel.pdf"


def draw_background(c, page_num):
    """Solid dark background with subtle grid lines."""
    c.setFillColor(BG_DARK)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    # Faint grid
    c.setStrokeColor(HexColor("#111118"))
    c.setLineWidth(0.5)
    for x in range(0, W, 60):
        c.line(x, 0, x, H)
    for y in range(0, H, 60):
        c.line(0, y, W, y)


def draw_accent_bar(c, x, y, w, h, color=None):
    color = color or ACCENT
    c.setFillColor(color)
    c.rect(x, y, w, h, fill=1, stroke=0)


def draw_pill(c, x, y, w, h, color, label, label_color=WHITE, font_size=18):
    r = h / 2
    c.setFillColor(color)
    c.roundRect(x, y, w, h, r, fill=1, stroke=0)
    c.setFillColor(label_color)
    c.setFont("Helvetica-Bold", font_size)
    c.drawCentredString(x + w / 2, y + (h - font_size * 0.75) / 2 + 2, label)


def draw_score_bar(c, x, y, w, h, score, max_score=100):
    """Horizontal progress bar."""
    c.setFillColor(MID_GRAY)
    c.roundRect(x, y, w, h, h / 2, fill=1, stroke=0)
    fill_w = w * (score / max_score)
    if fill_w > h:
        c.setFillColor(ACCENT)
        c.roundRect(x, y, fill_w, h, h / 2, fill=1, stroke=0)


def page_label(c, num, total=3):
    c.setFillColor(LIGHT_GRAY)
    c.setFont("Helvetica", 22)
    c.drawRightString(W - 44, 38, f"{num} / {total}")


def tag(c, x, y, text):
    """Small uppercase tag chip."""
    c.setFont("Helvetica-Bold", 16)
    tw = c.stringWidth(text, "Helvetica-Bold", 16)
    pad = 14
    c.setFillColor(HexColor("#1E1B4B"))
    c.roundRect(x, y - 4, tw + pad * 2, 26, 6, fill=1, stroke=0)
    c.setFillColor(ACCENT2)
    c.drawString(x + pad, y + 6, text)


# ─────────────────────────────────────────────
#  PAGE 1 — COVER / HOOK
# ─────────────────────────────────────────────
def page1(c):
    draw_background(c, 1)

    # Top accent bar
    draw_accent_bar(c, 0, H - 8, W, 8)

    # Eyebrow tag
    tag(c, 52, H - 90, "PRODUCT AGENTS SERIES")

    # Hero headline
    lines = [
        ("Your backlog", WHITE, "Helvetica-Bold", 88),
        ("is lying", ACCENT2, "Helvetica-Bold", 88),
        ("to you.", WHITE, "Helvetica-Bold", 88),
    ]
    y = H - 210
    for text, col, font, size in lines:
        c.setFillColor(col)
        c.setFont(font, size)
        c.drawString(52, y, text)
        y -= 102

    # Rule
    draw_accent_bar(c, 52, y - 10, 120, 4, ACCENT)
    y -= 50

    # Problem bullets
    problems = [
        "Stories drifting into the wrong epics.",
        "Epics with no goal. No definition of done.",
        "Orphan stories floating with no owner.",
        "A quarter committed on structural debt.",
    ]
    c.setFont("Helvetica", 30)
    for line in problems:
        c.setFillColor(ACCENT)
        c.drawString(52, y, "—")
        c.setFillColor(LIGHT_GRAY)
        c.drawString(82, y, line)
        y -= 48

    # Divider
    y -= 20
    c.setStrokeColor(MID_GRAY)
    c.setLineWidth(1)
    c.line(52, y, W - 52, y)
    y -= 44

    # Solution label
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 34)
    c.drawString(52, y, "Introducing the Epic Backlog Analyzer")
    y -= 44
    c.setFillColor(LIGHT_GRAY)
    c.setFont("Helvetica", 28)
    c.drawString(52, y, "A health scoring system for backlogs —")
    y -= 40
    c.drawString(52, y, "built for TPMs who plan at scale.")

    # CTA
    draw_pill(c, 52, 56, 340, 60, ACCENT, "Swipe to see how it works →", WHITE, 22)

    page_label(c, 1)
    c.showPage()


# ─────────────────────────────────────────────
#  PAGE 2 — HOW IT WORKS
# ─────────────────────────────────────────────
def page2(c):
    draw_background(c, 2)
    draw_accent_bar(c, 0, H - 8, W, 8)

    tag(c, 52, H - 90, "HOW IT WORKS")

    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 64)
    c.drawString(52, H - 170, "Feed it your backlog CSV.")
    c.setFillColor(ACCENT2)
    c.setFont("Helvetica-Bold", 64)
    c.drawString(52, H - 244, "Get a health score in seconds.")

    c.setFillColor(LIGHT_GRAY)
    c.setFont("Helvetica", 26)
    c.drawString(52, H - 300, "Four weighted dimensions. One prioritised findings report.")

    # Dimension cards
    dims = [
        ("①", "Epic Structure Quality", "30%",
         "Goal · Scope · Definition of Done · Outcome metric",
         ACCENT),
        ("②", "Story Categorization", "25%",
         "Orphan detection · Misplacements · Duplicate stories",
         ACCENT2),
        ("③", "Epic Sizing Balance", "20%",
         "Target: 3–18 stories, 5–50 pts per quarter",
         GREEN),
        ("④", "Story Theme Uniformity", "25%",
         "Keyword similarity · Mixed personas · Domain drift",
         AMBER),
    ]

    card_h = 106
    card_gap = 18
    card_w = W - 104
    y = H - 350

    for num, title, weight, desc, col in dims:
        # Card background
        c.setFillColor(BG_CARD)
        c.roundRect(52, y - card_h, card_w, card_h, 10, fill=1, stroke=0)
        # Left colour strip
        c.setFillColor(col)
        c.roundRect(52, y - card_h, 8, card_h, 4, fill=1, stroke=0)
        # Number
        c.setFillColor(col)
        c.setFont("Helvetica-Bold", 34)
        c.drawString(78, y - 36, num)
        # Title
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 28)
        c.drawString(130, y - 36, title)
        # Weight badge
        badge_x = card_w + 52 - 110
        draw_pill(c, badge_x, y - card_h + 34, 90, 34, col, weight, WHITE, 20)
        # Description
        c.setFillColor(LIGHT_GRAY)
        c.setFont("Helvetica", 22)
        c.drawString(130, y - 72, desc)

        y -= card_h + card_gap

    # Footer note
    c.setFillColor(LIGHT_GRAY)
    c.setFont("Helvetica", 22)
    c.drawString(52, 88, "Every finding is ranked: Critical → High → Medium.")
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(52, 58, "Fix what matters first.")

    page_label(c, 2)
    c.showPage()


# ─────────────────────────────────────────────
#  PAGE 3 — REAL FINDINGS + CTA
# ─────────────────────────────────────────────
def page3(c):
    draw_background(c, 3)
    draw_accent_bar(c, 0, H - 8, W, 8)

    tag(c, 52, H - 90, "REAL FINDINGS")

    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 56)
    c.drawString(52, H - 172, "What does a real audit surface?")
    c.setFillColor(LIGHT_GRAY)
    c.setFont("Helvetica", 26)
    c.drawString(52, H - 222, "24-story sample backlog. Run time: < 1 second.")

    # Overall score block
    c.setFillColor(BG_CARD)
    c.roundRect(52, H - 320, W - 104, 78, 10, fill=1, stroke=0)
    draw_score_bar(c, 80, H - 298, W - 160, 18, 78.5)
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 30)
    c.drawString(80, H - 268, "Overall Health Score")
    c.setFillColor(ACCENT2)
    c.setFont("Helvetica-Bold", 30)
    c.drawRightString(W - 76, H - 268, "78.5 / 100  —  Needs Attention")

    # Epic scorecards
    epics = [
        ("User Authentication",  92.0, "✓ Healthy",        GREEN),
        ("Analytics Dashboard",  82.7, "✓ Good",            GREEN),
        ("Payment Processing",   76.7, "⚠  Missing DoD",   AMBER),
        ("Notification System",  58.7, "✗ Critical — no metadata", RED),
    ]

    y = H - 370
    for name, score, badge, col in epics:
        c.setFillColor(BG_CARD)
        c.roundRect(52, y - 64, W - 104, 60, 8, fill=1, stroke=0)
        # Score pill
        draw_pill(c, 60, y - 54, 90, 40, col, f"{score}", WHITE, 22)
        # Name
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 26)
        c.drawString(170, y - 26, name)
        # Badge
        c.setFillColor(col)
        c.setFont("Helvetica", 22)
        c.drawRightString(W - 76, y - 26, badge)
        # Score bar
        draw_score_bar(c, 170, y - 52, W - 104 - 130, 10, score)
        y -= 72

    # Findings list
    y -= 14
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 26)
    c.drawString(52, y, "Top findings from this run")
    y -= 38

    findings = [
        (RED,   "2 orphan stories with no parent epic"),
        (AMBER, "1 duplicate story detected across epics"),
        (RED,   "1 epic missing goal, scope, DoD, and outcome"),
        (AMBER, "1 epic spans 3 domains and 3 personas"),
    ]
    for col, text in findings:
        c.setFillColor(col)
        c.setFont("Helvetica-Bold", 24)
        c.drawString(52, y, "▸")
        c.setFillColor(LIGHT_GRAY)
        c.setFont("Helvetica", 24)
        c.drawString(82, y, text)
        y -= 38

    # Page number at top-right (moved here to keep bottom strip clean)
    c.setFillColor(LIGHT_GRAY)
    c.setFont("Helvetica", 22)
    c.drawRightString(W - 44, H - 44, "3 / 3")

    # CTA strip at bottom (expanded to 112pt for three lines)
    draw_accent_bar(c, 0, 0, W, 112, HexColor("#1E1B4B"))

    # Line 1 — headline
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 28)
    c.drawString(52, 74, "Audit your backlog before you plan against it.")

    # Line 2 — brand label
    c.setFillColor(ACCENT2)
    c.setFont("Helvetica", 22)
    c.drawRightString(W - 52, 48, "TPM Claude Plugin")

    # Line 3 — clickable GitHub link
    link_text = "Get the Plugins here →"
    link_url  = "https://github.com/agentbee0/product-agents"
    c.setFont("Helvetica-Bold", 20)
    tw = c.stringWidth(link_text, "Helvetica-Bold", 20)
    tx = W - 52 - tw
    ty = 22
    c.setFillColor(HexColor("#C4B5FD"))   # lighter violet for the link
    c.drawString(tx, ty, link_text)
    # Underline
    c.setStrokeColor(HexColor("#C4B5FD"))
    c.setLineWidth(1)
    c.line(tx, ty - 2, tx + tw, ty - 2)
    # Clickable rect
    c.linkURL(link_url, (tx, ty - 4, tx + tw, ty + 22), relative=0)

    c.showPage()


# ─── Main ───
def main():
    import os
    out_path = os.path.join(
        "/Users/bhamur/Documents/Projects/projects-2026/Claude-Cowork-Plugins/TPM"
        "/skills/epic-backlog-analyzer/assets",
        OUT,
    )
    c = canvas.Canvas(out_path, pagesize=(W, H))
    c.setTitle("Epic Backlog Analyzer — LinkedIn Carousel")
    c.setAuthor("TPM Claude Plugin")
    c.setSubject("Backlog health scoring for TPMs")

    page1(c)
    page2(c)
    page3(c)

    c.save()
    print(f"PDF written to: {out_path}")


if __name__ == "__main__":
    main()
