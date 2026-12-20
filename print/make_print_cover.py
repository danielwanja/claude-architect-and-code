"""Wraparound paperback cover (back, spine, front) for Lulu, US Letter 8.5x11.

Usage: make_print_cover.py BOOK_DIR PAGES OUT.pdf

The front panel redraws the book's cover (build/make_cover.py at its 1700x2200
PDF size) at 300 PPI. Sizes follow Lulu's book creation guide:
spine = pages / 444 + 0.06 in (standard paper), 0.125 in bleed all round,
0.5 in safety margin, no spine text at 80 pages or fewer.
"""
import os
import re
import sys
import textwrap
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas

book_dir, pages, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTER = os.environ.get("INTER_DIR", "/usr/share/fonts/opentype/inter/")

BOOKS = {
    "coding-with-claude": dict(
        series="CODING WITH CLAUDE", title=["A Developer’s", "Playbook"],
        sub=["From typing code to directing it"], date="December 2026",
        accent_tile=lambda r, c: c == 1,
        extra="Companion to Architecting with Claude: The Principles. "
              "Example code: github.com/danielwanja/acme-expenses"),
    "architecting-with-claude": dict(
        series="ARCHITECTING WITH CLAUDE", title=["The", "Principles"],
        sub=["A Short Guide to Designing", "AI Systems That Work"], date="December 2026",  # v1.3 (published cover still says October)
        accent_tile=lambda r, c: (r, c) == (0, 0),
        extra="Companion to Coding with Claude: A Developer’s Playbook."),
}
b = BOOKS[book_dir]
meta = open(os.path.join(ROOT, book_dir, "build/metadata.yaml"), encoding="utf-8").read()
description = re.search(r'^description:\s*"(.*)"\s*$', meta, re.M).group(1)

bg, accent, tile, ink, quiet = (22, 27, 38), (217, 119, 87), (58, 66, 84), (244, 241, 236), (168, 174, 186)
DPI, TRIM_W, TRIM_H, BLEED, SAFE = 300, 8.5, 11.0, 0.125, 0.5
spine = pages / 444 + 0.06
W_in, H_in = 2 * BLEED + 2 * TRIM_W + spine, 2 * BLEED + TRIM_H
px = lambda inches: round(inches * DPI)
W, H = px(W_in), px(H_in)

img = Image.new("RGB", (W, H), bg)
d = ImageDraw.Draw(img)
font = lambda n, s: ImageFont.truetype(INTER + n, round(s))

# Front: the same layout as build/make_cover.py at 1700x2200, scaled to 300 PPI.
s = DPI / 200
fx, fy = px(BLEED + TRIM_W + spine), px(BLEED)
P = lambda x, y: (fx + x * s, fy + y * s)
shift = int((2560 - 2200) * 0.55)
x0, y0, size, gap = 140, 300 - shift, 150, 26
for r in range(3):
    for c in range(4):
        x, y = x0 + c * (size + gap), y0 + r * (size + gap)
        d.rounded_rectangle([*P(x, y), *P(x + size, y + size)], radius=18 * s,
                            fill=accent if b["accent_tile"](r, c) else tile)
y = 960 - shift
d.text(P(140, y), b["series"], font=font("Inter-SemiBold.otf", 54 * s), fill=accent)
ty = y + 150
for ln in b["title"]:
    d.text(P(136, ty), ln, font=font("InterDisplay-Bold.otf", 170 * s), fill=ink)
    ty += 195
sy = ty + 60
for ln in b["sub"]:
    d.text(P(140, sy), ln, font=font("Inter-Regular.otf", 62 * s), fill=quiet)
    sy += 88
d.line([*P(140, 2200 - 330), *P(1700 - 140, 2200 - 330)], fill=tile, width=round(3 * s))
d.text(P(140, 2200 - 280), "Daniel Wanja", font=font("Inter-SemiBold.otf", 64 * s), fill=ink)
d.text(P(140, 2200 - 190), "Nouvelles Solutions · " + b["date"],
       font=font("Inter-Regular.otf", 40 * s), fill=quiet)

# Back: same palette, small tile motif, the book's description.
bx, by = px(BLEED), px(BLEED)
left, top = bx + px(0.95), by + px(0.95)
right = bx + px(TRIM_W - 0.95)
t, g = px(0.32), px(0.07)
for r in range(3):
    for c in range(4):
        x, y = left + c * (t + g), top + r * (t + g)
        d.rounded_rectangle([x, y, x + t, y + t], radius=t // 8,
                            fill=accent if b["accent_tile"](r, c) else tile)
y = top + 3 * (t + g) + px(0.45)
d.text((left, y), b["series"], font=font("Inter-SemiBold.otf", 52), fill=accent)
y += px(0.4)
d.text((left, y), " ".join(b["title"]).replace("’", "’"), font=font("InterDisplay-Bold.otf", 120), fill=ink)
y += px(0.75)
body = font("Inter-Regular.otf", 58)
for ln in textwrap.wrap(description, 46):
    d.text((left, y), ln, font=body, fill=ink)
    y += 84
y += px(0.3)
small = font("Inter-Regular.otf", 44)
for para in [b["extra"], "Independent and unofficial: not produced, endorsed or reviewed by Anthropic. "
             "“Claude” and “Claude Code” are trademarks of Anthropic, PBC, used for description only."]:
    for ln in textwrap.wrap(para, 62):
        d.text((left, y), ln, font=small, fill=quiet)
        y += 64
    y += 30
# Footer, left column only: the lower right stays clear in case Lulu adds a barcode.
foot = by + px(TRIM_H - 0.95)
d.line([left, foot - px(1.05), right, foot - px(1.05)], fill=tile, width=4)
d.text((left, foot - px(0.85)), "Daniel Wanja", font=font("Inter-SemiBold.otf", 64), fill=ink)
d.text((left, foot - px(0.5)), "Nouvelles Solutions, Inc.", font=small, fill=quiet)
d.text((left, foot - px(0.25)), "github.com/danielwanja/claude-architect-and-code · CC BY 4.0",
       font=font("Inter-Regular.otf", 36), fill=quiet)

# Spine: text only above 80 pages, all caps (no descenders), 0.125 in clear each side.
sx = px(BLEED + TRIM_W)
sw = px(spine)
if pages > 80:
    cap = sw - 2 * px(0.125)
    fsize = min(48, cap / 0.73)
    if fsize >= 24:
        label = f"{b['series']}   ·   {' '.join(b['title']).upper()}   ·   DANIEL WANJA"
        f = font("Inter-SemiBold.otf", fsize)
        tw = d.textlength(label, font=f)
        strip = Image.new("RGB", (round(tw) + 20, sw), bg)
        sd = ImageDraw.Draw(strip)
        sd.text((10, sw / 2), label, font=f, fill=ink, anchor="lm")
        strip = strip.rotate(-90, expand=True)  # reads top to bottom
        img.paste(strip, (sx, by + (px(TRIM_H) - strip.height) // 2))

png = out[:-4] + ".png"
img.save(png, dpi=(DPI, DPI))
c = canvas.Canvas(out, pagesize=(W_in * 72, H_in * 72))
c.setTitle(os.path.basename(out))
c.drawImage(png, 0, 0, W_in * 72, H_in * 72)
c.save()
os.remove(png)
print(f"cover: {W_in:.3f} x {H_in:.3f} in, spine {spine:.3f} in ({pages} pages)")
