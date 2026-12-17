#!/usr/bin/env python3
"""Crate Circuit GD thumbnails from a real gameplay screenshot.
JPG only; exact sizes 512x384 / 512x512 / 200x120 / 1280x720 /
1280x550; no squeezing (crops match target aspect exactly); bold
outlined CRATE CIRCUIT title ONLY on 512x384, 512x512, 1280x720;
200x120 and 1280x550 carry NO added text/logo/buttons.
Usage: python3 tools/make_thumbnails.py [source.png]
Default source: verify/04-fit.png (fallbacks 03-play, 08-endless,
01-title). Source is 1136x640 gameplay: pool track top, workshop
part cards bottom right, info card left.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
OUT = os.path.join(PROJ, "dist", "gd-upload")
TITLE = "CRATE CIRCUIT"


def crop_exact(im, frac_box, tw, th):
    W, H = im.size
    x0, y0, x1, y1 = (int(frac_box[0] * W), int(frac_box[1] * H),
                      int(frac_box[2] * W), int(frac_box[3] * H))
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    w, h = x1 - x0, y1 - y0
    want = tw / th
    if w / h > want:
        nw = int(h * want)
        cx = (x0 + x1) // 2
        x0, x1 = cx - nw // 2, cx + nw // 2
    else:
        nh = int(w / want)
        cy = (y0 + y1) // 2
        y0, y1 = cy - nh // 2, cy + nh // 2
    return im.crop((x0, y0, x1, y1)).resize((tw, th), Image.LANCZOS)


def add_title(im, y_frac, scale=0.11):
    d = ImageDraw.Draw(im)
    W, H = im.size
    fs = int(W * scale)
    while fs > 10:
        font = ImageFont.truetype(FONT, fs)
        width = d.textbbox((0, 0), TITLE, font=font,
                           stroke_width=max(2, fs // 9))[2]
        if width <= int(W * 0.94):
            break
        fs = int(fs * 0.92)
    d.text((W // 2, int(H * y_frac)), TITLE, font=font, anchor="mm",
           fill=(250, 243, 222), stroke_width=max(2, fs // 9),
           stroke_fill=(8, 92, 102))
    return im


def main():
    src = None
    if len(sys.argv) > 1:
        src = sys.argv[1]
    else:
        for cand in ("verify/04-fit.png", "verify/03-play.png",
                     "verify/08-endless.png", "verify/01-title.png"):
            p = os.path.join(PROJ, cand)
            if os.path.exists(p):
                src = p
                break
    if not src or not os.path.exists(src):
        print("no source screenshot found; run verify first")
        sys.exit(1)
    im = Image.open(src).convert("RGB")
    print("source", src, im.size)
    os.makedirs(OUT, exist_ok=True)
    jobs = [
        # name, w, h, frac crop box, title y frac or None
        ("thumb-512x384.jpg", 512, 384, (0.0, 0.06, 0.80, 0.98), 0.10),
        ("thumb-512x512.jpg", 512, 512, (0.02, 0.03, 0.72, 0.98), 0.08),
        ("thumb-200x120.jpg", 200, 120, (0.05, 0.08, 0.62, 0.42), None),
        ("thumb-1280x720.jpg", 1280, 720, (0.0, 0.0, 1.0, 1.0), 0.09),
        ("thumb-1280x550.jpg", 1280, 550, (0.0, 0.08, 1.0, 0.92), None),
    ]
    for name, w, h, box, title_y in jobs:
        out = crop_exact(im, box, w, h)
        if title_y is not None:
            out = add_title(out, title_y)
        path = os.path.join(OUT, name)
        out.save(path, "JPEG", quality=90)
        print(name, out.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
