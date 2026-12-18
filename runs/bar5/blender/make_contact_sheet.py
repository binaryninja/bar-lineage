#!/usr/bin/env python3
"""Stitch the 42 shot preview frames into a 6x7 contact sheet."""
import json
import os
from PIL import Image, ImageDraw, ImageFont

MANIFEST = "/d1/bar5/shots/manifest.json"
OUT_DIR = "/d1/bar5/shots/preview_42"
SHEET_OUT = "/d1/bar5/shots/preview_contact_sheet.jpg"

with open(MANIFEST) as fp:
    man = json.load(fp)

cols, rows = 6, 7
tw, th = 480, 270
sheet = Image.new("RGB", (cols * tw, rows * th), (10, 12, 16))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 18)
except Exception:
    font = ImageFont.load_default()

for idx, sh in enumerate(man["shots"]):
    mf = (sh["frame_start"] + sh["frame_end"]) // 2
    p = os.path.join(OUT_DIR, f"{sh['shot']}_f{mf:04d}.jpg")
    if not os.path.exists(p):
        continue
    r, c = divmod(idx, cols)
    im = Image.open(p).resize((tw, th), Image.Resampling.LANCZOS)
    sheet.paste(im, (c * tw, r * th))
    label = f"{sh['shot']} B{sh['beat']} {sh['start_s']:.1f}s (f{mf})"
    draw.rectangle([c * tw + 4, r * th + 4, c * tw + 275, r * th + 28], fill=(0, 0, 0))
    draw.text((c * tw + 10, r * th + 7), label, fill=(130, 245, 255), font=font)

sheet.save(SHEET_OUT, quality=92)
print("CONTACT SHEET SAVED:", SHEET_OUT)
