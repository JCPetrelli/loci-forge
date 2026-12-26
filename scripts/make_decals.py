"""Draw the small images the palaces need and Poly Haven can't give: labels,
clock faces, a globe map, sheet music, raked sand, station signs.

    python3 scripts/make_decals.py

Writes textures/decals/*.png (diffuse as <name>_diff.png, normals as
<name>_nor.png). Deterministic: re-running gives the same images.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "textures", "decals")
JP = "/System/Library/Fonts/ヒラギノ明朝 ProN.ttc"
SERIF = "/System/Library/Fonts/Supplemental/Didot.ttc"
BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
SCRIPT = "/System/Library/Fonts/Supplemental/Apple Chancery.ttf"
SANS = "/System/Library/Fonts/Supplemental/Futura.ttc"
rng = random.Random(4)
nrng = np.random.default_rng(4)


def font(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except OSError:
        return ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia.ttf", size)


def noise(w, h, cells, octaves=4):
    out = np.zeros((h, w))
    amp = 1.0
    for _ in range(octaves):
        g = nrng.random((max(2, cells * h // w + 2), cells + 2)) * 255
        im = Image.fromarray(g.astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(im, dtype=np.float64) / 255 * amp
        amp *= 0.5
        cells *= 2
    lo, hi = out.min(), out.max()
    return (out - lo) / (hi - lo)


def paper(w, h, colour=(226, 212, 178), stain=0.22):
    n = noise(w, h, 5)
    f = nrng.normal(0, 0.012, (h, w))
    y, x = np.mgrid[0:h, 0:w]
    edge = np.minimum(np.minimum(x, w - x) / w, np.minimum(y, h - y) / h)
    k = 1 - stain * (n - 0.3).clip(0, 1) - 0.25 * np.exp(-edge * 26) + f
    a = np.stack([k ** (1 + 0.25 * i) * c for i, c in enumerate(colour)], axis=-1)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def save(im, name):
    im.convert("RGB").save(os.path.join(OUT, name + ".png"))


def centred(d, xy, text, f, fill, spacing=0):
    if spacing:
        widths = [d.textlength(c, font=f) + spacing for c in text]
        x = xy[0] - (sum(widths) - spacing) / 2
        for c, w in zip(text, widths):
            d.text((x, xy[1]), c, font=f, fill=fill, anchor="lm")
            x += w
    else:
        d.text(xy, text, font=f, fill=fill, anchor="mm")


# -- shared -------------------------------------------------------------------------

def clock(name, face, ink, roman, brand):
    s = 1024
    im = paper(s, s, face, 0.12)
    d = ImageDraw.Draw(im)
    c = s / 2
    d.ellipse((14, 14, s - 14, s - 14), outline=ink, width=8)
    d.ellipse((52, 52, s - 52, s - 52), outline=ink, width=3)
    for m in range(60):
        a = math.radians(m * 6)
        r0, r1 = (430, 456) if m % 5 else (418, 458)
        d.line([(c + math.sin(a) * r0, c - math.cos(a) * r0), (c + math.sin(a) * r1, c - math.cos(a) * r1)], fill=ink,
               width=4 if m % 5 else 13)
    num = "XII I II III IIII V VI VII VIII IX X XI".split()
    for h in range(12):
        a = math.radians(h * 30)
        if roman:
            g = Image.new("L", (240, 130), 0)
            ImageDraw.Draw(g).text((120, 65), num[h], font=font(SERIF, 100, 2), fill=255, anchor="mm")
            g = g.rotate(-h * 30, expand=True, resample=Image.BICUBIC)
            x, y = c + math.sin(a) * 350, c - math.cos(a) * 350
            im.paste(Image.new("RGB", g.size, ink), (int(x - g.width / 2), int(y - g.height / 2)), g)
        else:
            d.text((c + math.sin(a) * 348, c - math.cos(a) * 348), str(h or 12), font=font(SANS, 104), fill=ink, anchor="mm")
    centred(d, (c, c - 150), brand, font(SCRIPT, 46), ink)
    save(im, name)


# -- garden ----------------------------------------------------------------------------

def sake():
    for i, (kanji, red) in enumerate((("雪山", False), ("寿", True), ("松竹", False), ("月", True), ("菊", False))):
        im = paper(512, 512, (238, 230, 208), 0.1)
        d = ImageDraw.Draw(im)
        ink = (168, 26, 18) if red else (24, 20, 20)
        if red:
            d.ellipse((66, 66, 446, 446), outline=ink, width=16)
        size = 300 if len(kanji) == 1 else 210
        for k, ch in enumerate(kanji):
            y = 256 if len(kanji) == 1 else 146 + k * 220
            d.text((256, y), ch, font=font(JP, size, 2), fill=ink, anchor="mm")
        d.rectangle((10, 10, 502, 502), outline=ink, width=6)
        save(im, f"sake_{i}_diff")


def scroll():
    im = paper(512, 1280, (232, 224, 204), 0.08)
    a = np.asarray(im, dtype=np.float64)
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w] / w
    for base, height, dark, seed in ((1.15, 0.55, 0.25, 3), (1.4, 0.42, 0.45, 5), (1.7, 0.3, 0.75, 9)):
        ridge = base - height * (0.5 + 0.5 * np.sin(x * 5 + seed)) * (0.6 + 0.4 * np.sin(x * 11 + seed * 2)) ** 2
        m = np.clip((y - ridge) * 40, 0, 1) * np.exp(-np.clip(y - ridge, 0, 9) * 4.5) * dark
        a *= (1 - m)[..., None]
    im = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4))
    d = ImageDraw.Draw(im)
    for k, ch in enumerate("静寂"):
        d.text((400, 130 + 120 * k), ch, font=font(JP, 104, 2), fill=(26, 22, 22), anchor="mm")
    d.rectangle((372, 330, 428, 386), fill=(176, 34, 24))
    save(im, "scroll_diff")


def tomoe():
    s = 1024
    im = paper(s, s, (222, 200, 160), 0.2)
    d = ImageDraw.Draw(im)
    c = s / 2
    for i in range(3):
        a0 = i * 2 * math.pi / 3
        for k in range(160):
            t = k / 159
            a = a0 + t * 2.3
            r = 125 + 120 * t
            rad = 66 * (1 - t) ** 0.8 + 3
            x, y = c + math.cos(a) * r, c + math.sin(a) * r
            d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=(22, 18, 18))
    d.ellipse((c - 300, c - 300, c + 300, c + 300), outline=(22, 18, 18), width=18)
    save(im.filter(ImageFilter.GaussianBlur(1)), "tomoe_diff")


def raked_sand():
    """4.6 x 2.6 m; rocks at (dx, dy, radius) from the centre as in the garden script."""
    w, h = 1472, 832
    px = w / 4.6
    y, x = np.mgrid[0:h, 0:w]
    X, Y = x / px - 2.3, 1.3 - y / px
    period = 0.085
    line = np.sin(Y / period * 2 * math.pi)
    height = line.copy()
    for dx, dy, r in ((-1.3, 0.2, 0.62), (-0.55, -0.45, 0.36), (0.95, 0.3, 0.5)):
        d = np.hypot(X - dx, (Y - dy) * 1.15)
        inside = np.clip((r + 0.42 - d) * 60, 0, 1)
        height = height * (1 - inside) + np.sin(d / period * 2 * math.pi) * inside
    grain = nrng.normal(0, 0.5, (h, w))
    grain = np.asarray(Image.fromarray((grain * 40 + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)),
                       dtype=np.float64) / 40 - 3.2
    z = height * 0.011 + grain * 0.0035
    gy, gx = np.gradient(z, 1 / px)
    n = np.stack([-gx, gy, np.ones_like(z)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    save(Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)), "raked_nor")
    k = 0.86 + 0.09 * height + grain * 0.09 + 0.05 * noise(w, h, 6)
    save(Image.fromarray(np.stack([k * c for c in (214, 208, 194)], axis=-1).clip(0, 255).astype(np.uint8)), "raked_diff")


# -- archive ----------------------------------------------------------------------------

def globe():
    w, h = 2048, 1024
    # noise on the sphere, so the seam closes
    lon, lat = np.meshgrid(np.linspace(-math.pi, math.pi, w), np.linspace(math.pi / 2, -math.pi / 2, h))
    p = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=-1)
    v = np.zeros((h, w))
    for k in range(46):
        d = nrng.normal(size=3)
        f = nrng.uniform(1.5, 5) if k < 26 else nrng.uniform(6, 22)
        v += np.sin((p @ d) * f + nrng.uniform(0, 6.3)) / f
    land = np.clip((v - np.percentile(v, 64)) * 26, 0, 1)
    coast = np.exp(-np.abs(v - np.percentile(v, 64)) * 30)
    sea, soil = np.array([112, 132, 118.0]), np.array([206, 172, 108.0])
    a = sea * (1 - land[..., None]) + soil * land[..., None]
    a *= (1 - 0.55 * coast * (1 - 0.3 * land))[..., None]
    a *= (0.8 + 0.3 * noise(w, h, 9))[..., None]
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(0, 24):
        d.line([(i * w / 24, 0), (i * w / 24, h)], fill=(96, 78, 50), width=1)
    for i in range(1, 12):
        d.line([(0, i * h / 12), (w, i * h / 12)], fill=(96, 78, 50), width=4 if i == 6 else 1)
    for text, x, y, s in (("MARE MEMORIÆ", 420, 420, 46), ("TERRA INCOGNITA", 1380, 640, 40), ("OCEANVS", 1050, 300, 54),
                          ("SIMONIDES", 760, 700, 34)):
        centred(d, (x, y), text, font(SERIF, s, 1), (62, 44, 26), 10)
    save(im, "globe_diff")


def score():
    w, h = 724, 1024
    im = paper(w, h, (234, 224, 196), 0.15)
    d = ImageDraw.Draw(im)
    ink = (30, 24, 20)
    centred(d, (w / 2, 62), "Nocturne", font(SCRIPT, 50), ink)
    for s in range(5):
        for staff in (0, 1):
            y0 = 130 + s * 172 + staff * 76
            for k in range(5):
                d.line([(56, y0 + k * 9), (w - 46, y0 + k * 9)], fill=ink, width=1)
            x = 110
            while x < w - 70:
                n = rng.choice((2, 3, 4))
                ys = [y0 + 36 - rng.randint(0, 9) * 4.5 for _ in range(n)]
                for i, yy in enumerate(ys):
                    d.ellipse((x + i * 17 - 5, yy - 4, x + i * 17 + 5, yy + 4), fill=ink)
                    d.line([(x + i * 17 + 5, yy), (x + i * 17 + 5, min(ys) - 26)], fill=ink, width=2)
                d.line([(x + 5, min(ys) - 26), (x + (n - 1) * 17 + 5, min(ys) - 26)], fill=ink, width=5)
                x += n * 17 + 16
        for bx in (56, 56 + (w - 102) / 3, 56 + (w - 102) * 2 / 3, w - 46):
            d.line([(bx, 130 + s * 172), (bx, 130 + s * 172 + 112)], fill=ink, width=2)
    save(im, "score_diff")


def manuscript():
    w, h = 724, 1024
    im = paper(w, h, (222, 204, 164), 0.28)
    d = ImageDraw.Draw(im)
    ink = (52, 36, 24)
    d.text((70, 70), "Ars Memoriæ", font=font(SCRIPT, 62), fill=(120, 26, 18))
    y = 190
    while y < h - 90:
        x = 74
        while x < w - 90:
            word = rng.randint(18, 70)
            pts = [(x + i * 3, y + 6 * math.sin(i * 1.9 + x) * rng.uniform(0.4, 1)) for i in range(word // 3)]
            if len(pts) > 1 and x + word < w - 70:
                d.line(pts, fill=ink, width=2)
            x += word + 14
        y += 27
    save(im, "manuscript_diff")


# -- station ---------------------------------------------------------------------------------

def enamel(name, w, h, lines, bg, fg, border=True):
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rounded_rectangle((12, 12, w - 12, h - 12), 18, outline=fg, width=max(4, h // 40))
    for text, y, size, f, sp in lines:
        centred(d, (w / 2, y * h), text, font(f, int(size * h)), fg, sp)
    a = np.asarray(im, dtype=np.float64)
    a *= (0.88 + 0.16 * noise(w, h, 7))[..., None]
    chips = noise(w, h, 40, 2) > 0.93
    a[chips] = (58, 38, 28)
    save(Image.fromarray(a.clip(0, 255).astype(np.uint8)), name)


def timetable():
    w, h = 768, 1024
    im = paper(w, h, (236, 226, 198), 0.12)
    d = ImageDraw.Draw(im)
    ink = (28, 24, 24)
    d.rectangle((0, 0, w, 130), fill=(24, 44, 74))
    centred(d, (w / 2, 66), "DEPARTURES", font(SANS, 70), (240, 230, 205), 8)
    towns = ["Mnemosyne", "Keos", "Simonides", "Herennium", "Ricci", "Camillo", "Bruno", "Ravenna", "Lullus", "Quintilian", "Tullio", "Metrodoro"]
    t = 5 * 60 + 12
    for i, town in enumerate(towns):
        y = 188 + i * 66
        d.text((56, y), f"{t // 60:02d}.{t % 60:02d}", font=font(BOLD, 40), fill=ink, anchor="lm")
        d.text((226, y), town, font=font(SERIF, 44), fill=ink, anchor="lm")
        d.text((w - 60, y), str(rng.randint(1, 2)), font=font(BOLD, 40), fill=(160, 30, 22), anchor="rm")
        d.line([(46, y + 33), (w - 46, y + 33)], fill=(150, 136, 110), width=2)
        t += rng.randint(47, 96)
    save(im, "timetable_diff")


def poster(name, sky, far, near, title, sub, sun):
    w, h = 720, 1024
    im = Image.new("RGB", (w, h), sky[0])
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(a * (1 - k) + b * k) for a, b in zip(*sky)))
    d.ellipse((sun[0] - 90, sun[1] - 90, sun[0] + 90, sun[1] + 90), fill=sun[2])
    for colour, base, amp, seed in ((far, 560, 250, 1), (near, 720, 150, 4)):
        pts = [(0, h)]
        r = random.Random(seed)
        x = 0
        while x <= w + 60:
            pts.append((x, base - amp * r.random()))
            x += r.randint(50, 120)
        d.polygon(pts + [(w, h)], fill=colour)
        for (x0, y0), (x1, y1), (x2, y2) in zip(pts[1:], pts[2:], pts[3:]):
            if y1 < y0 and y1 < y2:
                d.polygon([(x1, y1), (x1 + (x2 - x1) * 0.35, y1 + (y2 - y1) * 0.35), (x1, y1 + 40),
                           (x1 + (x0 - x1) * 0.3, y1 + (y0 - y1) * 0.3)], fill=(246, 244, 238))
    d.rectangle((0, h - 210, w, h), fill=(246, 236, 210))
    centred(d, (w / 2, h - 138), title, font(SANS, 84), near, 6)
    centred(d, (w / 2, h - 58), sub, font(SERIF, 38, 1), (60, 46, 40))
    d.rectangle((0, 0, w - 1, h - 1), outline=(246, 236, 210), width=22)
    a = np.asarray(im, dtype=np.float64) * (0.86 + 0.16 * noise(w, h, 6))[..., None]
    save(Image.fromarray(a.clip(0, 255).astype(np.uint8)), name)


def sundial():
    """Roman hours on brass, noon at the top."""
    n = 768
    im = Image.new("RGB", (n, n), (176, 140, 78))
    d = ImageDraw.Draw(im)
    ink, c = (44, 34, 22), n / 2
    for r, w in ((370, 7), (352, 3), (262, 4), (110, 4)):
        d.ellipse((c - r, c - r, c + r, c + r), outline=ink, width=w)
    hours = ["VI", "VII", "VIII", "IX", "X", "XI", "XII", "I", "II", "III", "IIII", "V", "VI"]
    for i, h in enumerate(hours):
        a = math.radians(180 - i * 15)
        x, y = math.cos(a), -math.sin(a)
        d.line([(c + x * 110, c + y * 110), (c + x * 262, c + y * 262)], fill=ink, width=4)
        tile = Image.new("L", (150, 90), 0)
        ImageDraw.Draw(tile).text((75, 45), h, font=font(SERIF, 56), fill=255, anchor="mm")
        tile = tile.rotate(math.degrees(a) - 90, expand=True, resample=Image.BICUBIC)
        im.paste(ink, (int(c + x * 307 - tile.width / 2), int(c + y * 307 - tile.height / 2)), tile)
        for k in range(1, 4):
            q = a - math.radians(k * 3.75)
            if i < 12:
                d.line([(c + math.cos(q) * 240, c - math.sin(q) * 240), (c + math.cos(q) * 262, c - math.sin(q) * 262)], fill=ink, width=2)
    d.text((c, c + 190), "HORAS NON NUMERO", font=font(SERIF, 34), fill=ink, anchor="mm")
    d.text((c, c + 234), "NISI SERENAS", font=font(SERIF, 34), fill=ink, anchor="mm")
    a = np.asarray(im, dtype=np.float64) * (0.72 + 0.4 * noise(n, n, 6))[..., None]
    green = (noise(n, n, 9) > 0.66)[..., None] * 0.45
    a = a * (1 - green) + np.array((92, 142, 118)) * green
    save(Image.fromarray(a.clip(0, 255).astype(np.uint8)), "sundial_diff")


def cafe_board():
    w, h = 512, 853
    im = Image.new("RGB", (w, h), (30, 38, 36))
    d = ImageDraw.Draw(im)
    chalk = (232, 228, 214)
    centred(d, (w / 2, 96), "Caffè del Porto", font(SCRIPT, 62), chalk)
    d.line([(70, 158), (w - 70, 158)], fill=chalk, width=4)
    for i, (a, b) in enumerate((("espresso", "1"), ("granita", "2"), ("limonata", "2"), ("sardine", "6"), ("polpo", "9"))):
        y = 240 + i * 92
        d.text((64, y), a, font=font(SCRIPT, 56), fill=chalk, anchor="lm")
        d.text((w - 64, y), b, font=font(SCRIPT, 56), fill=(240, 196, 96), anchor="rm")
    d.arc((w / 2 - 70, 700, w / 2 + 70, 800), 0, 180, fill=(150, 200, 214), width=5)
    a = np.asarray(im, dtype=np.float64) + (18 * noise(w, h, 6))[..., None]
    save(Image.fromarray(a.clip(0, 255).astype(np.uint8)), "sign_cafe_diff")


def main():
    os.makedirs(OUT, exist_ok=True)
    clock("clock_archive_diff", (228, 214, 180), (26, 20, 18), True, "Horologium")
    clock("clock_station_diff", (244, 240, 226), (18, 18, 22), False, "Loci")
    sake()
    scroll()
    tomoe()
    raked_sand()
    globe()
    score()
    manuscript()
    sundial()
    cafe_board()
    enamel("sign_fish_diff", 1280, 256, [("PESCE FRESCO", 0.5, 0.46, SANS, 14)], (22, 74, 112), (244, 238, 218))
    enamel("sign_nautilus_diff", 768, 171, [("NAUTILUS", 0.52, 0.5, SERIF, 14)], (188, 146, 74), (44, 30, 18))
    enamel("sign_station_diff", 1536, 256, [("MNEMOSYNE", 0.44, 0.46, SANS, 26), ("1 5 0 0  M", 0.8, 0.14, SANS, 6)],
           (20, 44, 82), (240, 234, 214))
    enamel("sign_tickets_diff", 1024, 192, [("TICKETS", 0.5, 0.52, SANS, 24)], (120, 24, 20), (242, 232, 206))
    enamel("sign_telephone_diff", 1024, 160, [("TELEPHONE", 0.5, 0.56, SANS, 22)], (244, 238, 220), (24, 20, 20), False)
    enamel("sign_number_diff", 512, 256, [("52 · 477", 0.5, 0.42, BOLD, 4)], (120, 20, 16), (232, 196, 110))
    enamel("sign_platform_diff", 256, 256, [("2", 0.5, 0.7, SANS, 0)], (20, 44, 82), (240, 234, 214))
    enamel("sign_chestnuts_diff", 768, 256, [("Hot chestnuts", 0.5, 0.34, SCRIPT, 0)], (44, 28, 20), (244, 214, 150))
    timetable()
    poster("poster_alps_diff", ((52, 92, 142), (240, 196, 150)), (96, 118, 160), (30, 50, 84), "ALPINA", "by night train to the snow", (520, 250, (252, 226, 170)))
    poster("poster_sea_diff", ((238, 160, 92), (250, 224, 160)), (52, 120, 140), (22, 70, 92), "ADRIA", "the sea in nine hours", (220, 300, (246, 90, 60)))
    print(f"wrote {len(os.listdir(OUT))} images to {OUT}")


main()
