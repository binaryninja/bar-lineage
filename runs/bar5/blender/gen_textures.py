#!/usr/bin/env python3
"""Generate crisp procedural 2D textures for BAR 5 set props."""
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT_DIR = "/d1/bar5/blender/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def load_font(size, bold=False, mono=False):
    candidates = []
    if mono:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        ]
    else:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_slate_base(w=1600, h=1000, seed=42):
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (20, 26, 24))
    px = img.load()
    # Subtle chalk dust smudges
    for _ in range(9000):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 1)
        v = rng.randint(24, 42)
        px[x, y] = (v, v + 5, v + 3)
    img = img.filter(ImageFilter.GaussianBlur(radius=1.2))
    draw = ImageDraw.Draw(img)
    # Subtle chalk border
    draw.rectangle([28, 28, w - 28, h - 28], outline=(110, 125, 118), width=4)
    draw.line([50, 118, w - 50, 118], fill=(120, 135, 128), width=3)
    f_hdr = load_font(44, bold=True)
    f_sub = load_font(28, mono=True)
    draw.text((64, 52), "BAR 5  //  MISSION CONTROL", fill=(215, 225, 215), font=f_hdr)
    draw.text((w - 390, 62), "./chat  [LIVE]", fill=(130, 200, 175), font=f_sub)
    return img


def gen_chalkboards():
    # 1. Empty / waiting
    img = make_slate_base(seed=1)
    d = ImageDraw.Draw(img)
    f_big = load_font(42, mono=True)
    d.text((80, 220), "STATUS:  3 AGENTS IDLE", fill=(150, 165, 158), font=f_big)
    d.text((80, 300), "WAITING FOR GOAL...", fill=(115, 130, 125), font=f_big)
    img.save(os.path.join(OUT_DIR, "chalk_empty.png"))

    # 2. Chat lighting up (Beat 4 - Reading the room)
    img = make_slate_base(seed=2)
    d = ImageDraw.Draw(img)
    f_line = load_font(36, mono=True, bold=True)
    f_norm = load_font(34, mono=True)
    lines = [
        ("#1  FABLE  -> all", "README: One line, one thought.", (255, 205, 125)),
        ("#2  FABLE  -> all", "Claim before you edit. [fyi]", (255, 205, 125)),
        ("#3  ASTRA  -> all", "I claim the final edit! [fyi]", (145, 220, 255)),
        ("#4  NEON   -> all", "Wait - you can just SAY that?! [q]", (255, 130, 215)),
        ("#5  ASTRA  -> all", "I just did. [fyi]", (145, 220, 255)),
    ]
    y = 165
    for who, msg, col in lines:
        d.text((70, y), who, fill=col, font=f_line)
        d.text((70, y + 48), "    " + msg, fill=(235, 240, 232), font=f_norm)
        y += 145
    img.save(os.path.join(OUT_DIR, "chalk_chat.png"))

    # 3. Work split & window claim crisis (Beat 5-6)
    img = make_slate_base(seed=3)
    d = ImageDraw.Draw(img)
    f_t = load_font(40, bold=True)
    f_m = load_font(34, mono=True)
    # 3 columns / rows
    cards = [
        ("NEON", "WORKING", "Window / Bar / Rain / Lights", (0, 235, 255)),
        ("FABLE", "WORKING", "Jukebox / Voices / Score / SFX", (255, 185, 90)),
        ("ASTRA", "WORKING", "Edit / Timing / Mix / Cut", (145, 205, 255)),
    ]
    y = 165
    for name, st, task, col in cards:
        d.rounded_rectangle([65, y, 1535, y + 165], radius=18, outline=col, width=4)
        d.text((100, y + 24), f"{name}   [{st}]", fill=col, font=f_t)
        d.text((100, y + 92), task, fill=(235, 240, 235), font=f_m)
        y += 200
    d.rounded_rectangle([65, 790, 1535, 930], radius=16, outline=(255, 95, 110), width=5)
    d.text((110, 835), "ALERT: ONE BLENDER WINDOW - CLAIM FIRST!", fill=(255, 125, 135), font=f_t)
    img.save(os.path.join(OUT_DIR, "chalk_work.png"))

    # 4. Finale [done] (Beat 8)
    img = make_slate_base(seed=4)
    d = ImageDraw.Draw(img)
    f_huge = load_font(190, mono=True, bold=True)
    f_sub = load_font(48, bold=True)
    f_small = load_font(34, mono=True)
    # Soft glow box
    d.rounded_rectangle([140, 240, 1460, 620], radius=28, outline=(110, 255, 175), width=8)
    d.text((385, 310), "[done]", fill=(135, 255, 190), font=f_huge)
    d.text((295, 690), "3:00 FILM SHIPPED  ·  BAR 5", fill=(245, 235, 210), font=f_sub)
    d.text((360, 785), "NEON  +  FABLE  +  ASTRA  +  BARTENDER", fill=(175, 215, 225), font=f_small)
    img.save(os.path.join(OUT_DIR, "chalk_done.png"))


def gen_blender_screens():
    w, h = 1920, 1080

    # 1. Idle / dark glass screen (Beats 1-5)
    img = Image.new("RGB", (w, h), (10, 14, 18))
    d = ImageDraw.Draw(img)
    # Subtle faint grid
    for x in range(0, w, 96):
        d.line([(x, 0), (x, h)], fill=(18, 24, 30), width=1)
    for y in range(0, h, 96):
        d.line([(0, y), (w, y)], fill=(18, 24, 30), width=1)
    f_m = load_font(34, mono=True)
    d.text((64, 54), "BLENDER 5.3  //  SCENE: BAR5_EMPTY", fill=(45, 65, 78), font=f_m)
    img.save(os.path.join(OUT_DIR, "screen_idle.png"))

    # 2. Wireframe construction (Beat 6a)
    img = Image.new("RGB", (w, h), (18, 22, 28))
    d = ImageDraw.Draw(img)
    # Blender top bar
    d.rectangle([0, 0, w, 58], fill=(32, 36, 44))
    f_ui = load_font(26, mono=True, bold=True)
    d.text((28, 15), "Blender 5.3   Layout   Modeling   Shading   Animation   [VIEWPORT: WIREFRAME]", fill=(210, 220, 235), font=f_ui)
    # Outliner on right
    d.rectangle([w - 360, 58, w, h], fill=(24, 28, 35))
    d.line([(w - 360, 58), (w - 360, h)], fill=(55, 65, 80), width=2)
    f_out = load_font(24, mono=True)
    items = [
        "v Scene Collection",
        "  > Bar_Counter",
        "  > Bottle_Shelves",
        "  > Neon_Sign_OPEN",
        "  > Rain_Window",
        "  > Jukebox_11Labs",
        "  > Chalkboard_Chat",
        "  > Agent_NEON [sel]",
        "  > Agent_FABLE",
        "  > Agent_ASTRA",
        "  > Bartender_Chrome",
    ]
    yy = 90
    for idx, it in enumerate(items):
        col = (255, 165, 65) if "[sel]" in it else (165, 200, 220)
        d.text((w - 340, yy), it, fill=col, font=f_out)
        yy += 46

    # Perspective wireframe floor grid
    vx, vy = 780, 440
    for i in range(-12, 13):
        bx = vx + i * 150
        d.line([(vx + i * 28, vy + 90), (bx, h - 40)], fill=(45, 85, 105), width=2)
    for j in range(1, 10):
        t = (j / 10.0) ** 1.6
        yl = int(vy + 90 + t * (h - 40 - (vy + 90)))
        d.line([(40, yl), (w - 380, yl)], fill=(45, 85, 105), width=2)
    # Axes
    d.line([(80, 670), (w - 400, 670)], fill=(230, 75, 75), width=3)  # X red
    d.line([(vx, vy + 90), (vx, h - 40)], fill=(75, 225, 110), width=3)  # Y green

    # Wireframe Bar Counter box (cyan + orange active selection)
    def wire_box(x0, y0, x1, y1, dx, dy, col=(0, 235, 255), lw=3):
        pts_f = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        pts_b = [(x0 + dx, y0 + dy), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x0 + dx, y1 + dy)]
        for k in range(4):
            d.line([pts_f[k], pts_f[(k + 1) % 4]], fill=col, width=lw)
            d.line([pts_b[k], pts_b[(k + 1) % 4]], fill=col, width=lw)
            d.line([pts_f[k], pts_b[k]], fill=col, width=lw)

    # Bar counter wireframe
    wire_box(260, 560, 1280, 790, 45, -55, col=(0, 235, 255), lw=4)
    # Back bar + neon sign wireframe
    wire_box(360, 240, 1180, 520, 25, -30, col=(255, 85, 185), lw=3)
    # 3 robot silhouettes in bright Blender orange selection
    for cx in [480, 770, 1060]:
        wire_box(cx - 65, 420, cx + 65, 650, 20, -24, col=(255, 165, 55), lw=3)
        d.ellipse([cx - 48, 305, cx + 48, 405], outline=(255, 185, 75), width=4)
    # Viewport status
    d.text((40, h - 55), "Verts: 48,210  |  Faces: 46,892  |  EEVEE Raytracing: ACTIVE", fill=(115, 240, 210), font=f_ui)
    img.save(os.path.join(OUT_DIR, "screen_wireframe.png"))

    # 3. Render progress overlay base (Beat 7a)
    img = Image.new("RGB", (w, h), (12, 15, 22))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 64], fill=(24, 28, 38))
    d.text((34, 18), "BLENDER 5.3  //  RENDERING BAR5_MASTER.BLEND  (1920x1080 @ 24fps)", fill=(180, 225, 255), font=f_ui)
    f_big = load_font(78, mono=True, bold=True)
    f_mid = load_font(40, mono=True)
    d.text((340, 310), "RENDERING FINAL CUT", fill=(230, 245, 255), font=f_big)
    d.text((470, 425), "FRAMES: 4320 / 4320   ·   GPU: RTX 5090", fill=(110, 210, 245), font=f_mid)
    # Progress bar track (actual glowing bar is a 3D mesh in front so it animates smoothly 0->100%)
    d.rounded_rectangle([260, 560, 1660, 650], radius=16, outline=(90, 175, 220), width=5)
    d.text((540, 720), "AUDIO SYNCED  ·  CAPTIONS READY", fill=(140, 245, 185), font=f_mid)
    img.save(os.path.join(OUT_DIR, "screen_render_ui.png"))


def gen_city_backdrop():
    """Moody rainy midnight skyline for outside the bar window."""
    w, h = 2048, 1024
    rng = random.Random(99)
    img = Image.new("RGB", (w, h), (4, 7, 16))
    d = ImageDraw.Draw(img)
    # Vertical twilight-indigo sky gradient
    for y in range(h):
        t = y / h
        r = int(5 + 14 * (t ** 1.5))
        g = int(9 + 18 * (t ** 1.4))
        b = int(20 + 38 * (t ** 1.2))
        d.line([(0, y), (w, y)], fill=(r, g, b))

    # Distant silhouette towers
    x = 0
    while x < w:
        bw = rng.randint(85, 210)
        bh = rng.randint(280, 820)
        top = h - bh
        d.rectangle([x, top, x + bw - 8, h], fill=(7, 10, 18))
        # Lit windows
        wx = x + 14
        while wx < x + bw - 24:
            wy = top + 22
            while wy < h - 40:
                if rng.random() < 0.34:
                    palette = [
                        (255, 200, 120),
                        (255, 165, 85),
                        (90, 225, 255),
                        (255, 85, 180),
                        (210, 230, 255),
                    ]
                    col = rng.choice(palette)
                    dim = rng.uniform(0.45, 1.0)
                    col = tuple(int(c * dim) for c in col)
                    d.rectangle([wx, wy, wx + 12, wy + 18], fill=col)
                wy += 28
            wx += 22
        # Occasional vertical neon street sign on building edge
        if rng.random() < 0.35:
            scol = rng.choice([(0, 245, 255), (255, 45, 155), (255, 180, 50)])
            sy = rng.randint(top + 40, min(h - 180, top + 280))
            d.rectangle([x + bw - 18, sy, x + bw - 6, sy + rng.randint(70, 160)], fill=scol)
        x += bw

    # Soft bokeh blur so outside skyline feels cinematic and atmospheric
    img = img.filter(ImageFilter.GaussianBlur(radius=3.5))
    img.save(os.path.join(OUT_DIR, "city_backdrop.png"))


if __name__ == "__main__":
    gen_chalkboards()
    gen_blender_screens()
    gen_city_backdrop()
    print("Generated textures in", OUT_DIR)
