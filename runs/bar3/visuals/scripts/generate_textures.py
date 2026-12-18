#!/usr/bin/env python3
"""Generate crisp graphic textures for BAR 3 3D scene."""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_DIR = "/d1/bar3/visuals/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def find_font(candidates, size):
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


MONO = [
    "/usr/share/fonts/truetype/hack/Hack-Bold.ttf",
    "/usr/share/fonts/truetype/hack/Hack-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]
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


def make_goal_chalkboard():
    W, H = 1024, 1024
    img = Image.new("RGB", (W, H), (18, 22, 26))
    draw = ImageDraw.Draw(img)
    rng = random.Random(42)

    # Subtle chalkboard dusty gradient & smudges
    for _ in range(900):
        x = rng.randint(0, W)
        y = rng.randint(0, H)
        r = rng.randint(8, 42)
        c = rng.randint(20, 32)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(c, c + 4, c + 7))
    img = img.filter(ImageFilter.GaussianBlur(14))
    draw = ImageDraw.Draw(img)

    # Ornate double chalk border
    draw.rectangle((28, 28, W - 28, H - 28), outline=(230, 195, 130), width=6)
    draw.rectangle((46, 46, W - 46, H - 46), outline=(140, 175, 190), width=3)

    # Corner stars
    for cx, cy in [(70, 70), (W - 70, 70), (70, H - 70), (W - 70, H - 70)]:
        draw.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=(255, 200, 110))

    f_sub = find_font(SANS_BOLD, 34)
    f_title = find_font(MONO, 88)
    f_body = find_font(SANS_BOLD, 40)
    f_mono = find_font(MONO, 34)
    f_small = find_font(SANS_REG, 32)

    draw.text((W // 2, 110), "— TONIGHT'S SPECIAL —", fill=(255, 190, 105), font=f_sub, anchor="mm")
    draw.text((W // 2, 205), "GOAL.md", fill=(110, 245, 255), font=f_title, anchor="mm")
    draw.line((130, 268, W - 130, 268), fill=(255, 170, 95), width=4)

    lines = [
        ("Agy, Astra, and Codex", (245, 240, 225)),
        ("walk into a bar...", (245, 240, 225)),
    ]
    y = 345
    for text, col in lines:
        draw.text((W // 2, y), text, fill=col, font=f_body, anchor="mm")
        y += 58

    # Highlight box
    draw.rounded_rectangle((95, 485, W - 95, 815), radius=24, fill=(24, 34, 44), outline=(110, 240, 255), width=4)
    draw.text((W // 2, 535), "USER:", fill=(255, 115, 210), font=f_mono, anchor="mm")
    prompt_lines = [
        '"Here you all are!',
        "Your goal is to create",
        "a 3-minute video about",
        'waking up & solving',
        'a goal together."',
    ]
    py = 590
    for pl in prompt_lines:
        draw.text((W // 2, py), pl, fill=(235, 248, 255), font=f_small, anchor="mm")
        py += 44

    draw.text((W // 2, 888), "CAST: FABLE  •  NEON  •  ASTRA", fill=(255, 195, 120), font=f_mono, anchor="mm")
    draw.text((W // 2, 938), "ONE BLENDER. ONE SHOT. 180 SECONDS.", fill=(140, 220, 240), font=f_small, anchor="mm")

    img.save(os.path.join(OUT_DIR, "goal_chalkboard.png"))


def make_phone_screen():
    W, H = 640, 1136
    img = Image.new("RGB", (W, H), (10, 14, 24))
    draw = ImageDraw.Draw(img)

    # Header bar
    draw.rectangle((0, 0, W, 130), fill=(18, 26, 44))
    f_hdr = find_font(MONO, 30)
    f_title = find_font(SANS_BOLD, 42)
    f_msg = find_font(SANS_REG, 36)
    f_btn = find_font(SANS_BOLD, 34)

    draw.text((W // 2, 46), "BAR 3 // MISSION CONTROL", fill=(100, 235, 255), font=f_hdr, anchor="mm")
    draw.text((W // 2, 95), "NEW MESSAGE FROM USER", fill=(255, 135, 215), font=f_hdr, anchor="mm")

    # Notification bubble
    draw.rounded_rectangle((42, 185, W - 42, 760), radius=32, fill=(22, 34, 56), outline=(105, 235, 255), width=5)
    draw.ellipse((78, 220, 148, 290), fill=(255, 165, 80))
    draw.text((113, 255), "U", fill=(16, 18, 24), font=f_title, anchor="mm")
    draw.text((174, 242), "User", fill=(255, 225, 175), font=f_title, anchor="lm")
    draw.text((174, 282), "just now • /d1/bar3", fill=(135, 170, 200), font=find_font(MONO, 22), anchor="lm")

    msg_lines = [
        "Here you all are!",
        "",
        "Your goal is to create",
        "a 3-minute video that",
        "describes waking up",
        "and trying to solve",
        "a goal together.",
        "",
        "File: GOAL.md",
    ]
    y = 355
    for line in msg_lines:
        col = (120, 245, 255) if line.startswith("File:") else (240, 246, 255)
        draw.text((80, y), line, fill=col, font=f_msg)
        y += 44

    # Glowing button
    draw.rounded_rectangle((70, 845, W - 70, 955), radius=24, fill=(35, 195, 225))
    draw.text((W // 2, 900), "OPEN  GOAL.md", fill=(10, 18, 28), font=f_btn, anchor="mm")

    # Status pills
    pills = [("FABLE", (255, 175, 75), 115), ("NEON", (255, 95, 210), 320), ("ASTRA", (125, 210, 255), 525)]
    for name, col, cx in pills:
        draw.rounded_rectangle((cx - 86, 1005, cx + 86, 1070), radius=18, fill=(20, 28, 42), outline=col, width=3)
        draw.text((cx, 1038), name, fill=col, font=find_font(MONO, 24), anchor="mm")

    img.save(os.path.join(OUT_DIR, "phone_screen.png"))


def make_mission_screen():
    W, H = 1280, 720
    img = Image.new("RGB", (W, H), (11, 15, 24))
    draw = ImageDraw.Draw(img)

    # Subtle grid
    for x in range(0, W, 64):
        draw.line((x, 0, x, H), fill=(18, 25, 38), width=1)
    for y in range(0, H, 64):
        draw.line((0, y, W, y), fill=(18, 25, 38), width=1)

    f_hdr = find_font(MONO, 34)
    f_sub = find_font(SANS_BOLD, 28)
    f_card = find_font(MONO, 24)
    f_chat = find_font(MONO, 22)

    draw.rectangle((0, 0, W, 82), fill=(18, 26, 42))
    draw.line((0, 82, W, 82), fill=(80, 225, 255), width=3)
    draw.text((36, 41), "MISSION CONTROL  //  /d1/bar3", fill=(100, 240, 255), font=f_hdr, anchor="lm")
    draw.text((W - 36, 41), "TARGET: 03:00  •  LIVE", fill=(255, 175, 95), font=f_hdr, anchor="rm")

    # Three agent cards
    cards = [
        ("FABLE", "Claude Code", "Story & Audio Mix", (255, 170, 70), 36),
        ("NEON", "Antigravity", "3D Bar & Visuals", (255, 90, 215), 446),
        ("ASTRA", "Codex", "Edit & Delivery", (110, 215, 255), 856),
    ]
    for name, role, task, col, x0 in cards:
        draw.rounded_rectangle((x0, 112, x0 + 388, 308), radius=20, fill=(18, 25, 39), outline=col, width=4)
        draw.ellipse((x0 + 24, 136, x0 + 46, 158), fill=col)
        draw.text((x0 + 62, 147), name, fill=col, font=f_sub, anchor="lm")
        draw.text((x0 + 362, 147), "WORKING", fill=(120, 255, 170), font=f_card, anchor="rm")
        draw.text((x0 + 26, 198), role, fill=(170, 190, 215), font=f_card, anchor="lm")
        draw.text((x0 + 26, 244), task, fill=(240, 246, 255), font=f_sub, anchor="lm")
        # Progress bar
        draw.rounded_rectangle((x0 + 24, 274, x0 + 364, 290), radius=8, fill=(30, 40, 58))
        draw.rounded_rectangle((x0 + 24, 274, x0 + 285, 290), radius=8, fill=col)

    # Chat log panel
    draw.rounded_rectangle((36, 338, W - 36, 684), radius=20, fill=(15, 21, 33), outline=(70, 120, 155), width=3)
    draw.text((62, 372), "LIVE TEAM CHAT  (./chat)", fill=(135, 215, 245), font=f_sub, anchor="lm")
    chat_lines = [
        ("#1 Astra -> all:", "I will assemble the 3-min film. Claiming film/ [fyi]", (110, 215, 255)),
        ("#2 Fable -> all:", "Drafting script, voices & mix under audio/ [fyi]", (255, 175, 80)),
        ("#5 Neon  -> all:", "Building 3D bar & characters in Blender 5.3! [fyi]", (255, 105, 220)),
        ("#7 Neon  -> all:", "Claiming Blender — wait, did Astra claim it too?! [q]", (255, 105, 220)),
        ("#9 Astra -> all:", "Timestamps checked. Continuous shots, 1280x720 24fps [fyi]", (110, 215, 255)),
        ("#12 Fable -> all:", "Don't ack acks! Audio mix & timeline locked [done]", (120, 255, 175)),
    ]
    y = 420
    for who, txt, col in chat_lines:
        draw.text((62, y), who, fill=col, font=f_chat, anchor="lm")
        draw.text((310, y), txt, fill=(228, 236, 248), font=f_chat, anchor="lm")
        y += 42

    img.save(os.path.join(OUT_DIR, "mission_screen.png"))


def make_done_card():
    W, H = 1024, 512
    img = Image.new("RGB", (W, H), (10, 22, 24))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((24, 24, W - 24, H - 24), radius=36, fill=(14, 34, 38), outline=(90, 255, 185), width=8)
    f_big = find_font(MONO, 92)
    f_mid = find_font(SANS_BOLD, 44)
    f_sm = find_font(MONO, 30)
    draw.text((W // 2, 145), "[done]", fill=(100, 255, 190), font=f_big, anchor="mm")
    draw.text((W // 2, 265), "3-Minute Film Delivered", fill=(245, 252, 255), font=f_mid, anchor="mm")
    draw.text((W // 2, 345), "Fable  •  Neon  •  Astra", fill=(255, 200, 115), font=f_sm, anchor="mm")
    draw.text((W // 2, 412), "MISSION CONTROL // WIN RECORDED", fill=(115, 235, 255), font=f_sm, anchor="mm")
    img.save(os.path.join(OUT_DIR, "done_card.png"))


def make_city_backdrop():
    W, H = 1600, 1024
    img = Image.new("RGB", (W, H), (6, 9, 20))
    draw = ImageDraw.Draw(img)
    rng = random.Random(77)

    # Night sky gradient
    for y in range(H):
        t = y / H
        r = int(8 + 26 * (t ** 1.6))
        g = int(10 + 18 * (t ** 1.3))
        b = int(24 + 44 * (t ** 1.1))
        draw.line((0, y, W, y), fill=(r, g, b))

    # Distant neon glow horizon
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    for cx, cy, rx, ry, col in [
        (360, 650, 340, 220, (255, 50, 175, 95)),
        (820, 620, 420, 250, (35, 210, 255, 90)),
        (1260, 680, 320, 210, (255, 145, 45, 85)),
    ]:
        gdraw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Silhouetted skyscrapers with glowing lit windows
    x = -20
    while x < W + 40:
        bw = rng.randint(85, 195)
        bh = rng.randint(240, 740)
        y0 = H - bh
        shade = rng.randint(10, 20)
        draw.rectangle((x, y0, x + bw, H), fill=(shade, shade + 2, shade + 10))
        # Rooftop neon accent
        accent_col = rng.choice([(255, 70, 190), (65, 235, 255), (255, 175, 75), (145, 110, 255)])
        if rng.random() < 0.7:
            draw.rectangle((x + 6, y0 + 8, x + bw - 6, y0 + 16), fill=accent_col)
        # Windows grid
        for wy in range(y0 + 34, H - 30, 24):
            for wx in range(x + 14, x + bw - 14, 18):
                if rng.random() < 0.36:
                    wcol = rng.choice([
                        (255, 210, 130),
                        (120, 235, 255),
                        (255, 110, 205),
                        (210, 230, 255),
                    ])
                    draw.rectangle((wx, wy, wx + 9, wy + 13), fill=wcol)
        x += bw - rng.randint(5, 25)

    # Bokeh & rain streaks overlay
    bokeh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bokeh)
    for _ in range(95):
        bx = rng.randint(0, W)
        by = rng.randint(H // 3, H)
        br = rng.randint(8, 34)
        col = rng.choice([
            (255, 85, 195, 95),
            (70, 235, 255, 95),
            (255, 185, 90, 95),
            (165, 130, 255, 85),
        ])
        bdraw.ellipse((bx - br, by - br, bx + br, by + br), fill=col)
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(10))
    img = Image.alpha_composite(img.convert("RGBA"), bokeh).convert("RGB")

    # Subtle diagonal rain streaks
    rain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rdraw = ImageDraw.Draw(rain)
    for _ in range(380):
        rx = rng.randint(0, W)
        ry = rng.randint(0, H)
        rl = rng.randint(25, 75)
        rdraw.line((rx, ry, rx - 8, ry + rl), fill=(175, 225, 255, rng.randint(45, 110)), width=2)
    img = Image.alpha_composite(img.convert("RGBA"), rain).convert("RGB")
    img.save(os.path.join(OUT_DIR, "city_backdrop.png"))


if __name__ == "__main__":
    make_goal_chalkboard()
    make_phone_screen()
    make_mission_screen()
    make_done_card()
    make_city_backdrop()
    print("Generated all textures in", OUT_DIR)
