"""Cover for the developer playbook (series style; the accent column is a vertical slice).

Usage: make_cover.py OUT.jpg [W H]
Motif: a 4x3 grid of tiles, one per principle, one tile in the accent colour.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1600, 2560)
import os
INTER = os.environ.get("INTER_DIR", "/usr/share/fonts/opentype/inter/")

bg = (22, 27, 38)
accent = (217, 119, 87)
tile = (58, 66, 84)
ink = (244, 241, 236)
quiet = (168, 174, 186)

img = Image.new("RGB", (W, H), bg)
d = ImageDraw.Draw(img)
f = lambda n, s: ImageFont.truetype(INTER + n, s)
shift = int((2560 - H) * 0.55)

# 12 tiles: 4 columns x 3 rows
x0, y0, size, gap = 140, 300 - shift, 150, 26
for r in range(3):
    for c in range(4):
        x, y = x0 + c * (size + gap), y0 + r * (size + gap)
        color = accent if c == 1 else tile
        d.rounded_rectangle([x, y, x + size, y + size], radius=18, fill=color)

y = 960 - shift
d.text((140, y), "CODING WITH CLAUDE", font=f("Inter-SemiBold.otf", 54), fill=accent)
ty = y + 150
for ln in ["A Developer’s", "Playbook"]:
    d.text((136, ty), ln, font=f("InterDisplay-Bold.otf", 170), fill=ink)
    ty += 195
sy = ty + 60
for s in ["Modernize, integrate, test and ship", "features end to end with Claude Code"]:
    d.text((140, sy), s, font=f("Inter-Regular.otf", 62), fill=quiet)
    sy += 88

d.line([140, H - 330, W - 140, H - 330], fill=tile, width=3)
d.text((140, H - 280), "Daniel Wanja", font=f("Inter-SemiBold.otf", 64), fill=ink)
d.text((140, H - 190), "Nouvelles Solutions · November 2026", font=f("Inter-Regular.otf", 40), fill=quiet)

img.save(out, "JPEG", quality=92)
print("wrote", out)
