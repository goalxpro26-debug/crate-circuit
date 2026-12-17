#!/usr/bin/env python3
"""Crate Circuit art: original, drawn in code with PIL. No AI images,
no copied assets. A drained public pool in Java: teal tiles, lane
lines, puddles, an alarm clock on the starting block, crate carts
built from workshop parts. Full colour, pool teal in charge.

Outputs art/*.png + art/atlas.atlas.
Run: python3 tools/make_art.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), "art")
os.makedirs(ART, exist_ok=True)
random.seed(29)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

TEAL_D = (8, 92, 102)
TEAL = (16, 140, 150)
TEAL_L = (120, 210, 205)
CREAM = (250, 243, 222)
INK = (24, 34, 44)
CORAL = (228, 84, 60)
AMBER = (245, 178, 49)
GREEN = (74, 160, 90)
BROWN = (146, 96, 52)
SKIN = (198, 138, 96)
SKIN2 = (160, 104, 68)


def save(im, name):
    im.save(os.path.join(ART, name + ".png"))
    print(name, im.size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def figure(d, x, y, s, skin, shirt, hair=(40, 28, 20)):
    """Simple standing family figure, feet at (x, y), height ~s."""
    d.line([x, y - s * 0.42, x - s * 0.13, y], fill=INK, width=max(3, int(s * 0.07)))
    d.line([x, y - s * 0.42, x + s * 0.13, y], fill=INK, width=max(3, int(s * 0.07)))
    d.rounded_rectangle([x - s * 0.17, y - s * 0.78, x + s * 0.17, y - s * 0.38],
                        radius=int(s * 0.08), fill=shirt)
    d.line([x - s * 0.15, y - s * 0.70, x - s * 0.34, y - s * 0.45],
           fill=skin, width=max(3, int(s * 0.07)))
    d.line([x + s * 0.15, y - s * 0.70, x + s * 0.34, y - s * 0.92],
           fill=skin, width=max(3, int(s * 0.07)))
    r = s * 0.16
    d.ellipse([x - r, y - s - r * 0.2, x + r, y - s + r * 1.8], fill=skin)
    d.pieslice([x - r, y - s - r * 0.35, x + r, y - s + r * 1.65],
               180, 360, fill=hair)


def alarm_clock(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill=CREAM, outline=CORAL,
              width=max(4, int(r * 0.16)))
    for a in range(0, 360, 30):
        rad = math.radians(a)
        d.line([x + math.cos(rad) * r * 0.78, y + math.sin(rad) * r * 0.78,
                x + math.cos(rad) * r * 0.9, y + math.sin(rad) * r * 0.9],
               fill=INK, width=3)
    d.line([x, y, x + r * 0.55, y - r * 0.3], fill=INK, width=5)
    d.line([x, y, x - r * 0.2, y - r * 0.68], fill=CORAL, width=5)
    d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=INK)
    d.pieslice([x - r * 1.25, y - r * 1.45, x - r * 0.35, y - r * 0.55],
               90, 270, fill=AMBER, outline=INK, width=3)
    d.pieslice([x + r * 0.35, y - r * 1.45, x + r * 1.25, y - r * 0.55],
               270, 90, fill=AMBER, outline=INK, width=3)
    d.line([x - r * 0.5, y + r * 0.9, x - r * 0.75, y + r * 1.3],
           fill=INK, width=5)
    d.line([x + r * 0.5, y + r * 0.9, x + r * 0.75, y + r * 1.3],
           fill=INK, width=5)


def background():
    W, H = 1136, 640
    im = Image.new("RGB", (W, H), TEAL_D)
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(H):
        t = y / H
        d.line([0, y, W, y], fill=lerp((255, 214, 150), (140, 220, 210), t)
               if y < 190 else lerp((140, 220, 210), TEAL_D, (y - 190) / (H - 190)))
    # sun + clouds
    d.ellipse([W - 190, 24, W - 90, 124], fill=(255, 205, 80))
    for cx, cy, s in [(180, 70, 60), (520, 48, 44), (830, 86, 52)]:
        for dx, dy, r in [(-s, 8, s * 0.55), (0, -10, s * 0.75), (s, 8, s * 0.55)]:
            d.ellipse([cx + dx - r, cy + dy - r * 0.55, cx + dx + r,
                       cy + dy + r * 0.55], fill=(255, 250, 235, 220))
    # rooftops + palms silhouette band
    d.rectangle([0, 150, W, 196], fill=(30, 110, 110))
    for x in range(-20, W, 130):
        d.polygon([(x, 152), (x + 55, 112), (x + 110, 152)], fill=(24, 92, 96))
        d.rectangle([x + 18, 152, x + 92, 196], fill=(36, 122, 120))
    for x in range(70, W, 260):
        d.line([x, 196, x + 8, 128], fill=(20, 84, 78), width=7)
        for a in range(-160, -10, 28):
            rad = math.radians(a)
            ex, ey = x + 8 + math.cos(rad) * 62, 128 + math.sin(rad) * 34
            d.line([x + 8, 128, ex, ey], fill=(28, 130, 96), width=6)
    # drained pool basin
    d.rounded_rectangle([26, 204, W - 26, H - 18], radius=42, fill=(196, 238, 232))
    d.rounded_rectangle([46, 222, W - 46, H - 36], radius=34, fill=(168, 226, 220))
    for x in range(46, W - 46, 46):
        d.line([x, 222, x, H - 36], fill=(140, 205, 198), width=2)
    for y in range(222, H - 36, 42):
        d.line([46, y, W - 46, y], fill=(140, 205, 198), width=2)
    # lane lines (dark teal, dashed)
    for ly in (300, 392, 484):
        for x in range(70, W - 90, 64):
            d.rectangle([x, ly, x + 38, ly + 9], fill=(18, 110, 122))
    # puddles
    for cx, cy, rx, ry in [(300, 540, 130, 26), (820, 258, 110, 20),
                           (640, 560, 90, 18), (180, 262, 70, 14)]:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(90, 190, 215, 190))
        d.ellipse([cx - rx * 0.6, cy - ry * 0.5, cx + rx * 0.2, cy + ry * 0.2],
                  fill=(190, 235, 245, 170))
    # starting checker strip + alarm clock on a block
    for i in range(10):
        for j in range(2):
            col = INK if (i + j) % 2 == 0 else CREAM
            d.rectangle([86 + i * 16, 232 + j * 16, 102 + i * 16, 248 + j * 16],
                        fill=col)
    d.rectangle([52, 300, 118, 340], fill=(230, 225, 205), outline=INK, width=3)
    alarm_clock(d, 85, 272, 30)
    save(im, "background")


def title():
    im = Image.new("RGBA", (720, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(SERIF, 84)
    text = "CRATE CIRCUIT"
    while d.textbbox((0, 0), text, font=font, stroke_width=10)[2] > 700:
        font = ImageFont.truetype(SERIF, font.size - 4)
    d.text((360, 78), text, font=font, anchor="mm", fill=CREAM,
           stroke_width=10, stroke_fill=TEAL_D)
    d.text((360, 152), "build it . race it . beat the refill",
           font=ImageFont.truetype(SANS, 30), anchor="mm", fill=AMBER,
           stroke_width=5, stroke_fill=TEAL_D)
    save(im, "title")


def card():
    im = Image.new("RGBA", (280, 360), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, 276, 356], radius=22, fill=CREAM,
                        outline=TEAL_D, width=5)
    d.rounded_rectangle([4, 4, 276, 64], radius=22, fill=TEAL)
    d.rectangle([4, 40, 276, 64], fill=TEAL)
    save(im, "card")


def driver(d, x, y, s, skin, shirt, cap):
    d.rounded_rectangle([x - s * 0.34, y - s * 0.62, x + s * 0.34, y],
                        radius=int(s * 0.16), fill=shirt)
    r = s * 0.34
    d.ellipse([x - r, y - s * 1.28, x + r, y - s * 0.6], fill=skin)
    d.pieslice([x - r, y - s * 1.36, x + r, y - s * 0.68], 180, 360, fill=cap)
    d.rectangle([x + r * 0.4, y - s * 1.04, x + r * 1.7, y - s * 0.94], fill=cap)
    d.ellipse([x + r * 0.34, y - s * 0.98, x + r * 0.56, y - s * 0.76], fill=INK)
    d.arc([x - r * 0.2, y - s * 0.92, x + r * 0.75, y - s * 0.58], 15, 120,
          fill=INK, width=3)
    d.line([x + s * 0.2, y - s * 0.45, x + s * 0.85, y - s * 0.28],
           fill=skin, width=max(4, int(s * 0.14)))


def cart_body(kind):
    im = Image.new("RGBA", (260, 180), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == 1:  # cardboard crate
        d.polygon([(40, 92), (215, 92), (200, 158), (55, 158)],
                  fill=(206, 164, 104), outline=(140, 104, 58))
        for x in range(70, 205, 34):
            d.line([x, 94, x - 6, 156], fill=(170, 128, 74), width=4)
        d.line([42, 122, 210, 122], fill=(170, 128, 74), width=4)
        d.polygon([(40, 92), (18, 62), (66, 78)], fill=(222, 184, 122),
                  outline=(140, 104, 58))
        d.polygon([(215, 92), (240, 64), (196, 78)], fill=(222, 184, 122),
                  outline=(140, 104, 58))
        d.text((128, 126), "FRAGILE", font=ImageFont.truetype(SANS, 19),
               anchor="mm", fill=(150, 60, 44))
        driver(d, 112, 96, 52, SKIN, CORAL, TEAL)
    elif kind == 2:  # wooden crate
        d.polygon([(34, 86), (222, 86), (208, 162), (48, 162)],
                  fill=(160, 108, 60), outline=(104, 68, 34))
        for y in (104, 124, 144):
            d.line([38, y, 218, y], fill=(122, 80, 42), width=5)
        for x in (66, 128, 190):
            d.line([x, 88, x - 4, 160], fill=(122, 80, 42), width=6)
        d.rectangle([34, 78, 222, 92], fill=(186, 130, 76), outline=(104, 68, 34))
        for x in (52, 204):
            d.ellipse([x - 5, 80, x + 5, 90], fill=(90, 90, 96))
        driver(d, 116, 84, 54, SKIN, AMBER, CORAL)
    else:  # bamboo frame, sleek
        d.polygon([(30, 128), (96, 84), (196, 84), (236, 128), (222, 156),
                   (48, 156)], fill=(96, 168, 92), outline=(52, 112, 58))
        for x in range(56, 224, 28):
            d.line([x, 150, x + 18, 92], fill=(70, 140, 72), width=6)
        d.line([34, 128, 232, 128], fill=(52, 112, 58), width=6)
        d.polygon([(196, 84), (236, 128), (196, 128)], fill=(240, 200, 90),
                  outline=(52, 112, 58))
        d.line([52, 84, 52, 40], fill=INK, width=4)
        d.polygon([(52, 40), (92, 50), (52, 62)], fill=CORAL)
        driver(d, 122, 90, 52, SKIN, TEAL, AMBER)
    save(im, "body%d" % kind)


def rival_cart():
    im = Image.new("RGBA", (260, 180), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(34, 88), (220, 88), (206, 160), (48, 160)],
              fill=(120, 92, 170), outline=(74, 54, 116))
    for y in (108, 130, 148):
        d.line([38, y, 216, y], fill=(92, 68, 138), width=5)
    d.rectangle([34, 80, 220, 94], fill=(146, 116, 196), outline=(74, 54, 116))
    d.line([60, 80, 60, 34], fill=INK, width=4)
    d.polygon([(60, 34), (102, 44), (60, 56)], fill=AMBER)
    d.text((128, 124), "RIVAL", font=ImageFont.truetype(SANS, 20),
           anchor="mm", fill=CREAM)
    driver(d, 118, 86, 54, SKIN2, (70, 60, 140), AMBER)
    save(im, "rival_cart")


def wheel(kind):
    im = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = 48
    if kind == 1:  # bottle cap
        pts = []
        for i in range(28):
            a = i * math.pi / 14
            r = 40 if i % 2 == 0 else 34
            pts.append((c + math.cos(a) * r, c + math.sin(a) * r))
        d.polygon(pts, fill=(220, 84, 60), outline=(150, 48, 34))
        d.ellipse([c - 24, c - 24, c + 24, c + 24], fill=(240, 120, 92))
        d.ellipse([c - 7, c - 7, c + 7, c + 7], fill=(150, 48, 34))
    elif kind == 2:  # bicycle rim
        d.ellipse([c - 42, c - 42, c + 42, c + 42], outline=(52, 56, 64), width=9)
        d.ellipse([c - 33, c - 33, c + 33, c + 33], outline=(180, 190, 198), width=4)
        for a in range(0, 360, 30):
            rad = math.radians(a)
            d.line([c, c, c + math.cos(rad) * 36, c + math.sin(rad) * 36],
                   fill=(150, 160, 170), width=3)
        d.ellipse([c - 8, c - 8, c + 8, c + 8], fill=(52, 56, 64))
    else:  # rubber ring
        d.ellipse([c - 44, c - 44, c + 44, c + 44], fill=(30, 34, 40))
        d.ellipse([c - 44, c - 44, c + 44, c + 44], outline=TEAL, width=7)
        d.ellipse([c - 20, c - 20, c + 20, c + 20], fill=(210, 228, 228))
        for a in range(0, 360, 45):
            rad = math.radians(a)
            d.line([c + math.cos(rad) * 24, c + math.sin(rad) * 24,
                    c + math.cos(rad) * 40, c + math.sin(rad) * 40],
                   fill=TEAL_L, width=5)
        d.ellipse([c - 8, c - 8, c + 8, c + 8], fill=(52, 56, 64))
    save(im, "wheel%d" % kind)


def icon(name, draw_fn):
    im = Image.new("RGBA", (110, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_fn(d)
    save(im, name)


def part_icons():
    # wheels reuse wheel art at icon size via separate draws
    for k in (1, 2, 3):
        src = Image.open(os.path.join(ART, "wheel%d.png" % k))
        save(src.resize((110, 110), Image.LANCZOS), "icon_w%d" % k)
        src = Image.open(os.path.join(ART, "body%d.png" % k))
        canvas = Image.new("RGBA", (110, 110), (0, 0, 0, 0))
        small = src.resize((108, 75), Image.LANCZOS)
        canvas.alpha_composite(small, (1, 18))
        save(canvas, "icon_b%d" % k)

    def sandal(d):
        d.polygon([(22, 78), (88, 62), (94, 78), (30, 94)], fill=CORAL,
                   outline=(150, 48, 34))
        d.line([44, 76, 62, 46], fill=AMBER, width=8)
        d.line([70, 70, 62, 46], fill=AMBER, width=8)
        d.line([30, 96, 96, 80], fill=INK, width=5)

    def rope(d):
        for r in (38, 28, 18):
            d.ellipse([55 - r, 55 - r, 55 + r, 55 + r], outline=BROWN, width=8)
        d.line([82, 78, 100, 100], fill=BROWN, width=8)

    def disc(d):
        d.ellipse([14, 14, 96, 96], fill=(190, 198, 206), outline=(90, 98, 108),
                  width=4)
        for a in range(0, 360, 45):
            rad = math.radians(a)
            x, y = 55 + math.cos(rad) * 28, 55 + math.sin(rad) * 28
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(90, 98, 108))
        d.ellipse([45, 45, 65, 65], fill=(70, 76, 86))
        d.rounded_rectangle([66, 18, 96, 52], radius=8, fill=CORAL)

    def string(d):
        d.line([16, 88, 52, 40], fill=BROWN, width=6)
        d.line([94, 88, 58, 40], fill=BROWN, width=6)
        d.ellipse([42, 26, 68, 48], outline=BROWN, width=6)
        d.line([16, 88, 30, 96], fill=BROWN, width=6)
        d.line([94, 88, 80, 96], fill=BROWN, width=6)

    def bars(d):
        d.arc([16, 22, 94, 78], 200, 340, fill=(52, 56, 64), width=8)
        d.line([55, 44, 55, 92], fill=(52, 56, 64), width=8)
        d.line([20, 38, 34, 52], fill=CORAL, width=10)
        d.line([90, 38, 76, 52], fill=CORAL, width=10)
        d.ellipse([47, 36, 63, 52], fill=AMBER)

    def kart(d):
        d.ellipse([18, 18, 92, 92], outline=INK, width=11)
        d.line([55, 55, 55, 24], fill=INK, width=8)
        d.line([55, 55, 28, 76], fill=INK, width=8)
        d.line([55, 55, 82, 76], fill=INK, width=8)
        d.ellipse([45, 45, 65, 65], fill=CORAL)
    icon("icon_br1", sandal)
    icon("icon_br2", rope)
    icon("icon_br3", disc)
    icon("icon_s1", string)
    icon("icon_s2", bars)
    icon("icon_s3", kart)


def seg_icons():
    def base(name, fn):
        im = Image.new("RGBA", (120, 90), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([3, 3, 117, 87], radius=14, fill=(240, 250, 246),
                            outline=TEAL_D, width=4)
        fn(d)
        save(im, name)

    def straight(d):
        d.line([18, 58, 88, 58], fill=TEAL, width=10)
        d.polygon([(84, 40), (108, 58), (84, 76)], fill=CORAL)
        for x in (24, 44, 64):
            d.rectangle([x, 30, x + 12, 36], fill=AMBER)
    def hill(d):
        d.polygon([(14, 76), (60, 22), (106, 76)], fill=GREEN,
                  outline=(44, 110, 62))
        d.polygon([(46, 38), (60, 22), (74, 38), (64, 44), (56, 44)],
                  fill=CREAM)
        d.line([24, 76, 96, 76], fill=INK, width=5)
    def slick(d):
        d.ellipse([16, 44, 104, 80], fill=(90, 190, 215))
        d.ellipse([34, 50, 74, 66], fill=(190, 235, 245))
        d.line([30, 34, 52, 26], fill=TEAL, width=6)
        d.line([62, 38, 90, 28], fill=TEAL, width=6)
    def turn(d):
        d.arc([24, 14, 100, 84], 300, 130, fill=TEAL, width=11)
        d.polygon([(88, 66), (106, 84), (76, 86)], fill=CORAL)
        d.ellipse([50, 38, 70, 58], fill=AMBER, outline=INK, width=3)
    def ramp(d):
        d.polygon([(14, 78), (92, 78), (92, 30)], fill=AMBER,
                  outline=(170, 116, 24))
        d.line([20, 72, 86, 38], fill=CORAL, width=6)
        d.polygon([(86, 24), (106, 34), (86, 44)], fill=CORAL)
    base("seg_straight", straight)
    base("seg_hill", hill)
    base("seg_slick", slick)
    base("seg_turn", turn)
    base("seg_ramp", ramp)


def misc():
    im = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 44 if i % 2 == 0 else 19
        pts.append((48 + math.cos(a) * r, 48 + math.sin(a) * r))
    d.polygon(pts, fill=(255, 196, 40), outline=(180, 120, 10))
    save(im, "star")

    im = Image.new("RGBA", (80, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.arc([18, 8, 62, 58], 180, 360, fill=(90, 98, 108), width=10)
    d.rounded_rectangle([12, 42, 68, 94], radius=10, fill=AMBER,
                        outline=(170, 116, 24), width=4)
    d.ellipse([34, 58, 46, 72], fill=INK)
    d.rectangle([37, 66, 43, 82], fill=INK)
    save(im, "lock")

    im = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([14, 44, 34, 64], fill=GREEN, width=13)
    d.line([34, 64, 68, 18], fill=GREEN, width=13)
    save(im, "check")

    im = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 4, 36, 36], fill=(255, 255, 255))
    save(im, "particle")

    im = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    alarm_clock(d, 75, 82, 46)
    save(im, "clock")

    im = Image.new("RGBA", (300, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    figure(d, 70, 208, 150, SKIN, CORAL)
    figure(d, 150, 208, 118, SKIN2, TEAL)
    figure(d, 222, 208, 138, SKIN, AMBER)
    save(im, "family")

    im = Image.new("RGBA", (300, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    figure(d, 80, 208, 146, SKIN2, (120, 92, 170))
    figure(d, 168, 208, 122, SKIN, (70, 60, 140))
    figure(d, 240, 208, 104, SKIN2, CORAL)
    save(im, "rival_family")


IMAGES = (["background", "title", "card", "body1", "body2", "body3",
           "rival_cart", "wheel1", "wheel2", "wheel3"]
          + ["icon_w%d" % k for k in (1, 2, 3)]
          + ["icon_b%d" % k for k in (1, 2, 3)]
          + ["icon_br%d" % k for k in (1, 2, 3)]
          + ["icon_s%d" % k for k in (1, 2, 3)]
          + ["seg_straight", "seg_hill", "seg_slick", "seg_turn", "seg_ramp"]
          + ["star", "lock", "check", "particle", "clock", "family",
             "rival_family"])


def atlas():
    lines = []
    for name in IMAGES:
        lines.append("images {")
        lines.append('  image: "/art/%s.png"' % name)
        lines.append("}")
    with open(os.path.join(ART, "atlas.atlas"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("atlas.atlas", len(IMAGES), "images")


if __name__ == "__main__":
    background()
    title()
    card()
    for k in (1, 2, 3):
        cart_body(k)
        wheel(k)
    rival_cart()
    part_icons()
    seg_icons()
    misc()
    atlas()
