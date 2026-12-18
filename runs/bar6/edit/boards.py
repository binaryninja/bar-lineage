"""Chalk illustrations and two matching lettering treatments for the kiosk."""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path(__file__).parent
W, H = 1600, 1000
cream, butter, coral, mint = "#fff0ce", "#ffe28f", "#ffa18f", "#9cddd1"
fonts = Path("/usr/share/fonts/opentype/urw-base35")


def build(closing):
    rng = np.random.default_rng(6)
    im = Image.new("RGB", (W, H), "#2e4852")
    draw = ImageDraw.Draw(im)

    def lettering(text, y, fontname, size, color, width=1200):
        while True:
            font = ImageFont.truetype(str(fonts / fontname), size)
            if draw.textlength(text, font=font) <= width:
                break
            size -= 1
        draw.text((800, y), text, fill=color, font=font, anchor="mm")

    def line(points, color, width=5):
        draw.line(points, fill=color, width=width, joint="curve")

    # A hand-lettered shop crest with a shell-footed ice-cream coupe.
    for side in (-1, 1):
        for row in (0, 1):
            wave = []
            for i in range(175):
                x = 800 + side * (130 + i)
                wave.append((x, 220 + row*15 + 6*math.sin(i/23)))
            line(wave, mint, 3)
        for tilt in (-1, 1):
            line([(800 + side*118, 198), (800 + side*135, 198 + tilt*13)], butter, 4)
    draw.arc((725,166,875,246),0,180,fill=cream,width=7)
    for x, y, radius, color in [(758,181,28,butter),(802,166,34,cream),(846,180,26,coral)]:
        draw.arc((x-radius,y-radius,x+radius,y+radius),179,360,fill=color,width=6)
    line([(723,203),(877,203)],cream,6)
    line([(800,245),(800,263),(777,269),(823,269)],cream,6)
    draw.ellipse((802,118,819,135),fill=coral)
    line([(812,122),(816,112),(828,107)],mint,4)
    lettering("THE SUNDAE BAR", 370, "URWBookman-Demi.otf", 137, cream)
    for side in (-1, 1):
        line([(800+side*37,480),(800+side*540,480)],mint,3)
    draw.polygon([(800,469),(813,480),(800,491),(787,480)],fill=coral)
    if closing:
        lettering("…and make",600,"URWBookman-DemiItalic.otf",108,cream)
        lettering("a wish.",755,"URWBookman-DemiItalic.otf",158,butter)
    else:
        lettering("Neon, Fable & Astra",609,"URWBookman-DemiItalic.otf",100,butter)
        lettering("walk into a bar…",750,"URWBookman-DemiItalic.otf",108,cream)
    # Chalk skips and eraser dust, kept fine enough to survive oblique shots.
    pixels = np.asarray(im).astype(np.float32)
    background = np.array([46, 72, 82])
    grain = rng.beta(1.4, 18, (H,W,1))
    dust = rng.normal(0, 2.8, (H,W,1))
    pixels = pixels*(1-grain) + background*grain + dust
    out = Image.fromarray(np.uint8(pixels.clip(0,255)))
    out.save(OUT / ("tx_board_b.png" if closing else "tx_board_a.png"))

for closing in (False, True):
    build(closing)
