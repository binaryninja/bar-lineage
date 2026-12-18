#!/usr/bin/env python3
"""Generate crisp, atmospheric procedural 2D textures for Bar 4 props."""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_DIR = "/d1/bar4/blender/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def load_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


SANS_BOLD = [
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
SANS_REG = [
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
SERIF_ITALIC = [
    "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
]
MONO_BOLD = [
    "/usr/share/fonts/truetype/hack/Hack-Bold.ttf",
    "/usr/share/fonts/truetype/hack/Hack-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
]


def make_chalkboard():
    W, H = 1600, 1000
    rng = random.Random(42)
    img = Image.new("RGB", (W, H), (22, 29, 27))
    draw = ImageDraw.Draw(img)

    # Subtle chalk dust clouds & eraser streaks
    dust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dust)
    for _ in range(180):
        x = rng.randint(40, W - 40)
        y = rng.randint(40, H - 40)
        rx = rng.randint(30, 160)
        ry = rng.randint(15, 70)
        a = rng.randint(3, 12)
        dd.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(210, 225, 220, a))
    dust = dust.filter(ImageFilter.GaussianBlur(18))
    img = Image.alpha_composite(img.convert("RGBA"), dust).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Hand-drawn chalk double border
    for off, col in [(36, (215, 222, 214)), (48, (150, 165, 158))]:
        draw.rectangle((off, off, W - off, H - off), outline=col, width=4)

    f_title = load_font(SANS_BOLD, 88)
    f_sub = load_font(SERIF_ITALIC, 46)
    f_rule = load_font(SANS_BOLD, 60)
    f_note = load_font(MONO_BOLD, 38)

    # Header
    draw.text((110, 88), "BAR 4  —  README", font=f_title, fill=(246, 240, 215))
    draw.text((1110, 112), "house rules", font=f_sub, fill=(140, 220, 230))
    draw.line((100, 202, W - 100, 202), fill=(225, 220, 195), width=5)
    draw.line((100, 212, W - 100, 212), fill=(150, 160, 150), width=2)

    rules = [
        ("1.", "One line, one thought.", (242, 245, 238)),
        ("2.", "Claim before you edit.", (255, 210, 130)),
        ("3.", "Don't ack acks.", (145, 235, 245)),
        ("4.", "Names are not proof.", (255, 165, 185)),
    ]
    y = 275
    for num, txt, col in rules:
        draw.text((120, y), num, font=f_rule, fill=(255, 195, 110))
        draw.text((215, y), txt, font=f_rule, fill=col)
        y += 120

    # Bottom footer notes
    draw.line((100, 775, W - 100, 775), fill=(150, 165, 158), width=3)
    draw.text((120, 815), "* ONE BLENDER — claim it, use it, release it", font=f_note, fill=(255, 160, 90))
    draw.text((120, 875), "* JUKEBOX COSTS CREDITS — CACHE EVERYTHING!", font=f_note, fill=(135, 235, 245))

    # Light chalk grain
    px = img.load()
    for _ in range(18000):
        x = rng.randint(0, W - 1)
        y = rng.randint(0, H - 1)
        r, g, b = px[x, y]
        d = rng.randint(-12, 14)
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))

    img.save(os.path.join(OUT_DIR, "chalkboard.png"))


def make_ticker():
    W, H = 4096, 256
    img = Image.new("RGB", (W, H), (8, 10, 14))
    draw = ImageDraw.Draw(img)

    # Subtle LED grid lines
    for y in range(0, H, 12):
        draw.line((0, y, W, y), fill=(14, 18, 24), width=1)
    for x in range(0, W, 12):
        draw.line((x, 0, x, H), fill=(14, 18, 24), width=1)

    font = load_font(MONO_BOLD, 92)
    segments = [
        ("#1 ASTRA", (150, 220, 255)),
        (" -> all · claiming edit/   •   ", (255, 185, 70)),
        ("#2 FABLE", (255, 175, 95)),
        (" -> all · script v1 ready   •   ", (255, 185, 70)),
        ("#3 NEON", (255, 95, 195)),
        (" -> all · claiming Blender   •   ", (90, 245, 255)),
        ("#4 FABLE", (255, 175, 95)),
        (" -> all · 12 takes cached   •   ", (255, 185, 70)),
    ]
    x = 40
    for txt, col in segments:
        draw.text((x, 72), txt, font=font, fill=col)
        bbox = draw.textbbox((x, 72), txt, font=font)
        x = bbox[2]

    # Add slight bloom glow
    glow = img.filter(ImageFilter.GaussianBlur(6))
    blended = Image.blend(img, glow, 0.35)
    # Brighten text back on top
    draw2 = ImageDraw.Draw(blended)
    x = 40
    for txt, col in segments:
        draw2.text((x, 72), txt, font=font, fill=col)
        bbox = draw2.textbbox((x, 72), txt, font=font)
        x = bbox[2]

    blended.save(os.path.join(OUT_DIR, "ticker_strip.png"))


def make_plaque(filename, line1, line2, accent=(230, 190, 110)):
    W, H = 1024, 320
    img = Image.new("RGB", (W, H), (44, 34, 22))
    draw = ImageDraw.Draw(img)
    # Brushed brass horizontal streaks
    rng = random.Random(filename)
    for y in range(H):
        v = rng.randint(-6, 6)
        r = max(0, min(255, int(accent[0] * 0.65) + v))
        g = max(0, min(255, int(accent[1] * 0.65) + v))
        b = max(0, min(255, int(accent[2] * 0.55) + v))
        draw.line((0, y, W, y), fill=(r, g, b))

    draw.rectangle((18, 18, W - 18, H - 18), outline=(45, 32, 16), width=8)
    draw.rectangle((30, 30, W - 30, H - 30), outline=(255, 230, 165), width=3)
    # Corner rivets
    for cx, cy in [(48, 48), (W - 48, 48), (48, H - 48), (W - 48, H - 48)]:
        draw.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(70, 50, 26), outline=(245, 220, 150), width=2)

    f1 = load_font(SANS_BOLD, 68)
    f2 = load_font(MONO_BOLD, 34)
    b1 = draw.textbbox((0, 0), line1, font=f1)
    draw.text(((W - (b1[2] - b1[0])) // 2, 74), line1, font=f1, fill=(28, 20, 12))
    b2 = draw.textbbox((0, 0), line2, font=f2)
    draw.text(((W - (b2[2] - b2[0])) // 2, 188), line2, font=f2, fill=(45, 30, 16))
    img.save(os.path.join(OUT_DIR, filename))


def make_rainy_city():
    W, H = 1920, 1080
    rng = random.Random(77)
    img = Image.new("RGB", (W, H), (8, 12, 26))
    draw = ImageDraw.Draw(img)

    # Vertical night sky gradient (deep indigo top to moody warm-teal horizon)
    for y in range(H):
        t = y / H
        r = int(8 + 26 * (t ** 1.6))
        g = int(12 + 24 * (t ** 1.4))
        b = int(28 + 38 * (1.0 - abs(t - 0.55)))
        draw.line((0, y, W, y), fill=(r, g, b))

    # Distant city buildings silhouette
    bx = 0
    while bx < W:
        bw = rng.randint(70, 210)
        bh = rng.randint(240, 680)
        top = H - bh
        draw.rectangle((bx, top, bx + bw, H), fill=(10, 13, 24))
        # Distant lit office windows
        for wy in range(top + 22, H - 140, 26):
            for wx in range(bx + 12, bx + bw - 14, 22):
                if rng.random() < 0.24:
                    col = rng.choice([(255, 205, 130), (140, 220, 255), (255, 130, 180), (240, 225, 185)])
                    draw.rectangle((wx, wy, wx + 10, wy + 14), fill=col)
        bx += bw + rng.randint(2, 16)

    # Soft bokeh neon lights (streetlamps & signs)
    bokeh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh)
    for _ in range(95):
        cx = rng.randint(0, W)
        cy = rng.randint(int(H * 0.35), H)
        rad = rng.randint(14, 64)
        col = rng.choice([
            (255, 65, 155, 110),
            (40, 235, 255, 105),
            (255, 180, 75, 125),
            (180, 130, 255, 95),
            (255, 100, 60, 95),
        ])
        bd.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=col)
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(16))
    img = img.filter(ImageFilter.GaussianBlur(5))
    img = Image.alpha_composite(img.convert("RGBA"), bokeh).convert("RGB")

    # Rain droplets and vertical streaks on window glass
    rain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rain)
    for _ in range(260):
        rx = rng.randint(0, W)
        ry = rng.randint(0, H)
        rlen = rng.randint(25, 145)
        rd.line((rx, ry, rx + rng.randint(-3, 3), ry + rlen), fill=(175, 215, 245, rng.randint(35, 95)), width=2)
        rd.ellipse((rx - 3, ry + rlen - 3, rx + 3, ry + rlen + 4), fill=(215, 240, 255, rng.randint(60, 140)))
    img = Image.alpha_composite(img.convert("RGBA"), rain).convert("RGB")
    img.save(os.path.join(OUT_DIR, "rainy_window_city.png"))


def make_playback_screen():
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (14, 16, 28))
    draw = ImageDraw.Draw(img)

    # Atmospheric radial cinema glow
    for r in range(720, 40, -18):
        t = 1.0 - r / 720.0
        col = (int(18 + 65 * t), int(22 + 52 * t), int(44 + 85 * t))
        draw.ellipse((W // 2 - r * 1.35, H // 2 - r * 0.9, W // 2 + r * 1.35, H // 2 + r * 0.9), fill=col)

    # Stylized silhouettes of the three heroes at the bar
    # Neon (left, pink-cyan halo)
    draw.ellipse((460, 340, 580, 460), outline=(0, 240, 255), width=12)
    draw.rounded_rectangle((465, 480, 575, 760), radius=30, outline=(255, 50, 155), width=12)
    # Fable (center, warm amber lantern)
    draw.rounded_rectangle((890, 330, 1030, 470), radius=24, fill=(255, 175, 75), outline=(255, 225, 145), width=8)
    draw.rounded_rectangle((880, 485, 1040, 760), radius=35, fill=(140, 62, 42))
    # Astra (right, silver-blue + orbiting star)
    draw.polygon([(1400, 330), (1465, 405), (1400, 475), (1335, 405)], fill=(175, 215, 255))
    draw.ellipse((1465, 315, 1495, 345), fill=(255, 230, 130))
    draw.rounded_rectangle((1340, 485, 1460, 760), radius=22, fill=(58, 92, 145))

    # Bar counter line
    draw.rectangle((140, 720, W - 140, 810), fill=(48, 28, 20), outline=(210, 155, 85), width=4)

    # Header & playhead bar
    f_title = load_font(SANS_BOLD, 74)
    f_meta = load_font(MONO_BOLD, 38)
    draw.text((140, 90), "WALK INTO A BAR", font=f_title, fill=(250, 244, 232))
    draw.text((140, 185), "NOW PLAYING  ·  BAR 4 PRODUCTION", font=f_meta, fill=(120, 235, 255))

    # Timeline scrubber
    draw.rounded_rectangle((140, 910, W - 140, 940), radius=12, fill=(40, 46, 65))
    draw.rounded_rectangle((140, 910, W - 260, 940), radius=12, fill=(255, 95, 175))
    draw.ellipse((W - 280, 898, W - 240, 952), fill=(255, 250, 240))
    draw.text((140, 965), "02:45 / 03:00", font=f_meta, fill=(235, 235, 245))
    draw.text((W - 520, 965), "180.0s VERIFIED", font=f_meta, fill=(120, 255, 175))

    img.save(os.path.join(OUT_DIR, "playback_screen.png"))


if __name__ == "__main__":
    make_chalkboard()
    make_ticker()
    make_plaque("jukebox_plaque.png", "ELEVENLABS JUKEBOX", "EVERY SONG COSTS CREDITS")
    make_plaque("blender_plaque.png", "THE BLENDER  (1 OF 1)", "CLAIM BEFORE USE · RELEASE WHEN DONE")
    make_rainy_city()
    make_playback_screen()
    print("Generated all Bar 4 textures in", OUT_DIR)
