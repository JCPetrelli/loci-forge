"""Small things used all over the Archive: books, frames, lamps, candles."""
import math

from mathutils import Vector

from common import BINDINGS, PI, WARM, rng
from loci_build import point_light
from loci_build.batch import frame


def book(b, m, center, t, h, d, colour, facing=0.0, lean=0.0, detail=True):
    """An upright book, spine towards local -y. t thick, h high, d deep."""
    f = frame(center, facing)
    r = (0, lean, 0)
    b.box((0, 0, h / 2), (t, d, h), m["leather"], rot=r, frame=f, tint=colour)
    if not detail:
        return
    b.box((0, 0.006, h / 2), (t - 0.008, d - 0.004, h + 0.0015), m["paper"], rot=r, frame=f)
    if lean == 0:
        bands = rng.choice(((0.2, 0.35, 0.65, 0.8), (0.14, 0.86), (0.12, 0.3, 0.88), (0.25, 0.75)))
        for z in bands:  # raised, gilded bands on the spine
            b.box((0, -d / 2 - 0.001, h * z), (t + 0.003, 0.005, 0.006), m["gilt"], frame=f)
        if t > 0.035 and rng.random() < 0.7:  # title label
            label = rng.choice(((0.42, 0.05, 0.04), (0.05, 0.05, 0.05), (0.06, 0.15, 0.08)))
            b.box((0, -d / 2 - 0.0005, h * 0.55), (t * 0.86, 0.003, h * 0.13), m["leather"], frame=f, tint=label)


def shelf_of_books(b, m, start, end, z, height, depth_y, axis, facing, detail=True, gaps=0.05):
    """Fill a shelf from `start` to `end` along `axis` ('x' or 'y')."""
    p = start + 0.01
    while p < end - 0.075:
        if rng.random() < gaps:
            if rng.random() < 0.5 and end - p > 0.4:  # a flat pile
                zz = z
                for _ in range(rng.randint(2, 4)):
                    t = rng.uniform(0.03, 0.06)
                    c = (p + 0.14, depth_y, zz + t / 2) if axis == 'x' else (depth_y, p + 0.14, zz + t / 2)
                    size = (0.26, 0.2, t) if axis == 'x' else (0.2, 0.26, t)
                    b.box(c, size, m["leather"], rot=(0, 0, rng.uniform(-0.12, 0.12)), tint=rng.choice(BINDINGS))
                    zz += t
                p += 0.3
            else:
                p += rng.uniform(0.06, 0.2)
            continue
        run = rng.choice((1, 1, 2, 4, 6))  # sets of matching volumes
        colour = rng.choice(BINDINGS)
        t, h, d = rng.uniform(0.028, 0.07), rng.uniform(0.62, 0.93) * height, rng.uniform(0.17, 0.24)
        for _ in range(run):
            if p + t > end - 0.01:
                return
            lean = rng.uniform(0.06, 0.16) if run == 1 and rng.random() < 0.1 else 0.0
            p += lean * h * 0.5
            c = (p + t / 2, depth_y, z) if axis == 'x' else (depth_y, p + t / 2, z)
            book(b, m, c, t, h, d, colour, facing, lean, detail)
            p += t + 0.002 + lean * h * 0.5


def closed_book(b, m, center, size, yaw, colour):
    f = frame(center, yaw)
    w, d, t = size
    for s in (-1, 1):
        b.box((0, 0, s * (t / 2 - 0.002)), (w, d, 0.004), m["leather"], frame=f, tint=colour)
    b.box((-w / 2 + 0.002, 0, 0), (0.005, d, t), m["leather"], frame=f, tint=colour)
    b.box((0.0, 0, 0), (w - 0.012, d - 0.012, t - 0.006), m["paper"], frame=f)


def open_book(b, m, center, yaw, colour, scale=1.0):
    """Pages curl up from the spine; writing on both."""
    f = frame(center, yaw)
    w, d = 0.2 * scale, 0.29 * scale
    b.box((0, 0, 0.003), (2 * w + 0.02, d + 0.02, 0.006), m["leather"], frame=f, tint=colour)
    for s in (-1, 1):
        def page(u, v, s=s):
            x = u if s > 0 else 1 - u
            z = 0.008 + 0.032 * scale * math.sin(min(1, x * 1.25) * PI * 0.62) ** 0.7 * (1 - 0.55 * x)
            return (s * w * x, (v - 0.5) * d, z)
        b.grid(page, 10, 1, m["script"], frame=f, uv=lambda u, v: (u, v))
        b.box((s * w * 0.52, 0, 0.011), (w * 0.95, d - 0.005, 0.012), m["paper"], frame=f)


def candle(b, m, live, coll, base, height=0.14, power=9, name=None):
    base = Vector(base)
    b.lathe(base, [(0.045, 0), (0.05, 0.006), (0.02, 0.014), (0.014, 0.022), (0.02, 0.04), (0.016, 0.045)], m["brass"], segments=18)
    b.lathe(base + Vector((0, 0, 0.03)), [(0.0125, 0), (0.0125, height * 0.96), (0.009, height), (0.002, height - 0.004)], m["wax"], segments=12)
    tip = base + Vector((0, 0, height + 0.03))
    b.rod(tip - Vector((0, 0, 0.006)), tip + Vector((0, 0, 0.01)), 0.0012, m["iron"], segments=5)
    live["flames"].append([*tip, 0.055])
    if name:
        point_light(coll, name, tip + Vector((0, 0, 0.035)), power, (1.0, 0.56, 0.24), radius=0.02)


def picture(b, m, y, z, w, h, image):
    """A painting on the left wall in a moulded gilt frame, tilted a little
    forward as large paintings hang."""
    f = frame((-8.94, y, z), PI / 2)  # local -y looks into the room... local x runs along the wall
    tilt = 0.035
    b.decal((0, -0.022, 0), (w, h), m[image], rot=(PI / 2 + tilt, 0, 0), frame=f)
    for k, (grow, depth, thick) in enumerate(((0.0, 0.035, 0.03), (0.03, 0.06, 0.045), (0.075, 0.04, 0.04), (0.11, 0.065, 0.025))):
        ow, oh = w / 2 + grow, h / 2 + grow
        for s in (-1, 1):
            b.box((s * (ow + thick / 2), -depth / 2, s * 0), (thick, depth, 2 * oh + 2 * thick), m["gilt"], frame=f, rot=(tilt, 0, 0))
            b.box((0, -depth / 2 - s * oh * tilt, s * (oh + thick / 2)), (2 * ow + 2 * thick, depth, thick), m["gilt"], frame=f, rot=(tilt, 0, 0))
    for sx in (-1, 1):  # carved corners
        for sz in (-1, 1):
            c = Vector((sx * (w / 2 + 0.07), -0.055 - sz * h / 2 * tilt, sz * (h / 2 + 0.07)))
            b.sphere(c, (0.07, 0.03, 0.07), m["gilt"], frame=f, segments=12)
            for a in range(6):
                q = c + Vector((math.cos(a * PI / 3) * 0.075, 0, math.sin(a * PI / 3) * 0.075))
                b.sphere(q, (0.035, 0.022, 0.035), m["gilt"], frame=f, segments=8)


def banker_lamp(b, m, x, y, z, coll, name):
    b.lathe((x, y, z), [(0.095, 0), (0.095, 0.012), (0.07, 0.022), (0.03, 0.03), (0.014, 0.045), (0.011, 0.14), (0.018, 0.15), (0.011, 0.16),
                        (0.011, 0.31)], m["brass"], segments=24)
    # half-cylinder shade, open below
    n = 14

    def shade(u, v):
        a = PI * (0.02 + 0.96 * u)
        return (x + math.cos(a) * 0.085, y + (v - 0.5) * 0.34, z + 0.3 + math.sin(a) * 0.075)
    b.grid(shade, n, 1, m["banker"])
    for s in (-1, 1):
        b.prism([(math.cos(PI * k / 10) * 0.085, math.sin(PI * k / 10) * 0.075) for k in range(11)], 0.006, m["banker"],
                center=(x, y + s * 0.17, z + 0.3), rot=(PI / 2, 0, 0))
    b.sphere((x, y, z + 0.385), (0.012, 0.012, 0.014), m["brass"], segments=10)
    b.rod((x, y - 0.09, z + 0.325), (x, y + 0.09, z + 0.325), 0.014, m["bulb"], segments=8)
    b.rod((x + 0.05, y, z + 0.3), (x + 0.05, y, z + 0.2), 0.0025, m["brass"], segments=5)
    b.sphere((x + 0.05, y, z + 0.195), (0.007, 0.007, 0.007), m["brass"], segments=8)
    point_light(coll, name, (x, y, z + 0.27), 26, WARM, radius=0.05)


def chair(b, m, location, yaw):
    """A bentwood-backed reading chair with a leather seat."""
    f = frame(location, yaw)
    b.box((0, 0, 0.445), (0.46, 0.45, 0.045), m["cherry"], frame=f)
    b.lathe((0, 0.01, 0.462), [(0.2, 0), (0.205, 0.02), (0.17, 0.04), (0.002, 0.046)], m["seat"], frame=f, segments=24)
    for lx in (-0.19, 0.19):
        b.tube([(lx, 0.19, 0.43), (lx * 1.02, 0.2, 0.2), (lx * 1.08, 0.215, 0)], [0.022, 0.019, 0.015], m["cherry"], frame=f, segments=8)
        b.tube([(lx * 1.08, -0.25, 0), (lx, -0.2, 0.44), (lx * 0.98, -0.225, 0.75), (lx * 0.95, -0.27, 1.0)], [0.016, 0.021, 0.018, 0.016],
               m["cherry"], frame=f, segments=8)
        b.rod((lx * 1.04, 0.2, 0.17), (lx * 1.04, -0.225, 0.17), 0.011, m["cherry"], frame=f, segments=7)
    b.rod((-0.2, -0.01, 0.17), (0.2, -0.01, 0.17), 0.011, m["cherry"], frame=f, segments=7)

    def rail(z0, z1):
        return lambda u, v: ((u - 0.5) * 0.4, -0.225 - 0.055 * (z0 - 0.75) / 0.25 - 0.035 * math.sin(u * PI), z0 + (z1 - z0) * v)
    for z0, z1 in ((0.9, 1.03), (0.68, 0.74)):
        fn = rail(z0, z1)
        b.grid(fn, 8, 1, m["cherry"], frame=f)
        b.grid(lambda u, v, fn=fn: (lambda p: (p[0], p[1] - 0.018, p[2]))(fn(1 - u, v)), 8, 1, m["cherry"], frame=f)
        for z in (z0, z1):
            b.tube([(lambda p: (p[0], p[1] - 0.009, z))(fn(k / 8, 0)) for k in range(9)], 0.0095, m["cherry"], frame=f, segments=6)
    for k in range(5):
        x = -0.12 + k * 0.06
        b.rod((x, -0.255, 0.7), (x, -0.285, 0.93), 0.006, m["cherry"], frame=f, segments=6)
