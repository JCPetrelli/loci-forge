"""Ground-floor stations: entrance, sphere, reading table, catalogue,
paintings, display cases, piano, lamps."""
import math

from mathutils import Euler, Vector

from common import BINDINGS, FOREST, OXBLOOD, PI, TAN, WARM, Y0, rng
from loci_build import Batch, place, point_light
from loci_build.batch import frame
from parts import banker_lamp, candle, chair, closed_book, open_book, picture


def ring(n, radius, phase=0.0):
    return [(math.cos(phase + i * 2 * PI / n) * radius, math.sin(phase + i * 2 * PI / n) * radius) for i in range(n)]


# -- 1 entrance --------------------------------------------------------------------

def entrance(coll, m):
    b = Batch("Arc_Entrance")
    y = Y0
    for sx in (-1, 1):
        # fluted pilasters with base and capital
        b.box((sx * 1.46, y + 0.1, 1.9), (0.34, 0.2, 3.4), m["stone"])
        for k in range(4):
            b.box((sx * 1.46 - 0.105 + k * 0.07, y + 0.205, 1.95), (0.035, 0.02, 2.8), m["stone"])
        b.box((sx * 1.46, y + 0.13, 0.16), (0.42, 0.28, 0.32), m["stone"])
        b.box((sx * 1.46, y + 0.13, 3.62), (0.42, 0.28, 0.14), m["stone"])
        cx = sx * 0.65
        b.box((cx, y - 0.08, 1.8), (1.28, 0.08, 3.6), m["cherry"])
        for zc, h in ((0.62, 0.8), (1.55, 0.7), (2.75, 1.3)):  # raised and fielded panels
            b.box((cx, y - 0.03, zc), (1.0, 0.03, h), m["cherry"])
            b.box((cx, y - 0.012, zc), (0.8, 0.03, h - 0.2), m["cherry"])
            for s in (-1, 1):
                b.box((cx + s * 0.5, y - 0.02, zc), (0.04, 0.06, h + 0.04), m["dark"])
                b.box((cx, y - 0.02, zc + s * h / 2), (1.04, 0.06, 0.04), m["dark"])
        b.box((sx * 0.14, y - 0.02, 1.3), (0.09, 0.012, 0.34), m["brass"])
        b.sphere((sx * 0.14, y + 0.045, 1.36), (0.038, 0.032, 0.038), m["brass"], segments=16)
        b.torus((sx * 0.3, y + 0.02, 1.95), 0.085, 0.014, m["brass"], rot=(PI / 2 - 0.12, 0, 0), segments=28, ring=8)
        b.sphere((sx * 0.3, y + 0.0, 2.035), (0.045, 0.035, 0.05), m["brass"], segments=14)  # lion-head knocker, simplified
        b.box((cx, y - 0.025, 0.14), (1.2, 0.02, 0.24), m["old_brass"])
    b.box((0, y + 0.12, 3.82), (3.4, 0.26, 0.22), m["stone"])
    b.box((0, y + 0.16, 3.98), (3.6, 0.36, 0.1), m["stone"])
    b.prism([(-1.8, 0), (1.8, 0), (0, 0.72)], 0.16, m["stone"], center=(0, y + 0.08, 4.03), rot=(PI / 2, 0, PI))
    for s in (-1, 1):
        b.box((s * 0.92, y + 0.17, 4.42), (1.98, 0.36, 0.09), m["stone"], rot=(0, s * 0.38, 0))
    b.sphere((0, y + 0.18, 4.25), (0.16, 0.06, 0.16), m["gilt"], segments=20)
    b.box((0, y + 0.0, 0.015), (2.6, 0.6, 0.03), m["stone"])
    b.build(coll, bevel=0.008)

    # A stopped clock: 3:47. Read from inside the room, facing -Y, where +X is
    # on the viewer's left: clockwise from 12 therefore runs towards -X.
    c = Vector((0, y + 0.06, 5.95))
    b = Batch("Arc_Clock")
    b.cyl(c, 0.86, 0.86, 0.12, m["dark"], rot=(PI / 2, 0, 0), segments=64)
    b.decal(c + Vector((0, 0.063, 0)), (1.56, 1.56), m["dial"], rot=(PI / 2, 0, PI))
    for r, w in ((0.86, 0.07), (0.79, 0.025)):
        b.torus(c + Vector((0, 0.055, 0)), r, w, m["brass"], rot=(PI / 2, 0, 0), segments=72, ring=12)
    for angle, length, width, dy in (((3 + 47 / 60) * PI / 6, 0.42, 0.05, 0.08), (47 * PI / 30, 0.64, 0.03, 0.092)):
        d = Vector((-math.sin(angle), 0, math.cos(angle)))
        rot = (0, -angle, 0)
        b.box(c + d * (length / 2 - 0.08) + Vector((0, dy, 0)), (width * 0.55, 0.008, length), m["iron"], rot=rot)
        b.box(c + d * length * 0.72 + Vector((0, dy, 0)), (width * 1.6, 0.008, width * 1.6), m["iron"], rot=(0, -angle + PI / 4, 0))
    b.sphere(c + Vector((0, 0.1, 0)), (0.045, 0.02, 0.045), m["brass"], segments=16)
    b.build(coll)

    b = Batch("Arc_Runner")
    b.box((0, -7.45, 0.005), (1.6, 3.0, 0.012), m["rug_border"])
    b.box((0, -7.45, 0.009), (1.42, 2.82, 0.012), m["rug_blue"])
    b.box((0, -7.45, 0.013), (1.24, 2.64, 0.012), m["rug"])
    for s in (-1, 1):
        for k in range(48):  # fringe
            b.box((-0.78 + k * 0.0332, -7.45 + s * 1.54, 0.004), (0.012, 0.09, 0.006), m["paper"], rot=(0, 0, rng.uniform(-0.25, 0.25)))
    b.build(coll)


# -- 2 armillary sphere, 3 bench --------------------------------------------------------

def armillary(coll, m):
    cx, cy = 0.0, -3.9
    b = Batch("Arc_RoundRug")
    for r, z, mat in ((2.35, 0.006, "rug_border"), (2.2, 0.01, "rug_blue"), (1.98, 0.014, "rug"), (1.0, 0.018, "rug_border"), (0.93, 0.022, "rug_blue")):
        b.cyl((cx, cy, z), r, r, 0.012, m[mat], segments=80, smooth=False)
    b.build(coll)

    b = Batch("Arc_Armillary")
    b.lathe((cx, cy, 0.02), [(0.66, 0), (0.66, 0.1), (0.6, 0.13), (0.5, 0.15), (0.48, 0.24), (0.36, 0.28), (0.24, 0.36), (0.2, 0.5), (0.23, 0.6), (0.3, 0.7),
                             (0.27, 0.78), (0.2, 0.84), (0.24, 0.92), (0.38, 0.99), (0.42, 1.04), (0.42, 1.09), (0.1, 1.1)], m["stone"], segments=48)
    center = Vector((cx, cy, 2.05))

    def band(radius, width, thick, mat, rot, off=(0, 0, 0)):
        """A flat engraved ring of brass, not a wire."""
        r0, r1 = radius - thick / 2, radius + thick / 2
        b.lathe(center + Vector(off), [(r0, -width / 2), (r1, -width / 2), (r1, width / 2), (r0, width / 2), (r0, -width / 2)], mat, rot=rot, segments=96,
                smooth=True, cap=False)
    # horizon: a broad ring on four scrolled arms
    b.lathe(center, [(0.95, -0.02), (1.12, -0.02), (1.12, 0.02), (0.95, 0.02), (0.95, -0.02)], m["brass"], segments=96, cap=False)
    for i in range(72):
        a = i * PI / 36
        b.box(center + Vector((math.cos(a) * 1.075, math.sin(a) * 1.075, 0.021)), (0.05 if i % 6 == 0 else 0.025, 0.006, 0.004), m["iron"], rot=(0, 0, a))
    for i in range(4):
        a = PI / 4 + i * PI / 2
        pts = [(0.12, 1.12), (0.34, 1.2), (0.62, 1.36), (0.9, 1.62), (1.04, 1.86), (1.05, 2.03)]
        b.tube([Vector((cx + math.cos(a) * r, cy + math.sin(a) * r, z)) for r, z in pts], [0.034, 0.03, 0.026, 0.026, 0.028, 0.03], m["brass"], segments=12)
        b.sphere((cx + math.cos(a) * 1.05, cy + math.sin(a) * 1.05, 2.09), (0.035, 0.035, 0.05), m["brass"], segments=14)
    tilt = Euler((0.45, 0, 0.3)).to_matrix()
    ob = math.radians(23.4)
    for rot, r, w in (((0, 0, 0), 0.86, 0.05), ((PI / 2, 0, 0), 0.92, 0.045), ((PI / 2, 0, PI / 2), 0.89, 0.045), ((PI / 2, 0, PI / 4), 0.875, 0.02)):
        band(r, w, 0.012, m["brass"], tilt @ Euler(rot).to_matrix())
    band(0.835, 0.13, 0.01, m["old_brass"], tilt @ Euler((ob, 0, 0)).to_matrix())  # zodiac
    for i in range(36):
        a = i * PI / 18
        q = tilt @ Euler((ob, 0, 0)).to_matrix()
        b.box(center + q @ Vector((math.cos(a) * 0.842, math.sin(a) * 0.842, 0)), (0.006, 0.006, 0.12 if i % 3 == 0 else 0.05), m["brass"],
              rot=q @ Euler((0, 0, a)).to_matrix())
    for z, lat in ((1, ob), (-1, ob), (1, PI / 2 - ob), (-1, PI / 2 - ob)):  # tropics and polar circles
        band(0.86 * math.cos(lat), 0.025, 0.01, m["brass"], tilt, tilt @ Vector((0, 0, z * 0.86 * math.sin(lat))))
    axis = tilt @ Vector((0, 0, 1))
    b.rod(center - axis * 1.08, center + axis * 1.08, 0.013, m["steel"])
    for s in (-1, 1):
        b.sphere(center + axis * 1.09 * s, (0.035, 0.035, 0.035), m["brass"], segments=16)
    globe_ball(b, m, center, 0.24, tilt)
    # the Sun and the Moon ride on thin arms
    b.sphere(center + tilt @ Vector((0.52, 0.1, 0.18)), (0.06, 0.06, 0.06), m["gilt"], segments=20)
    b.rod(center + axis * 0.18, center + tilt @ Vector((0.52, 0.1, 0.18)), 0.005, m["brass"], segments=6)
    b.sphere(center + tilt @ Vector((-0.38, 0.22, -0.1)), (0.035, 0.035, 0.035), m["marble"], segments=18)
    b.rod(center - axis * 0.1, center + tilt @ Vector((-0.38, 0.22, -0.1)), 0.004, m["brass"], segments=6)
    b.build(coll)

    b = Batch("Arc_Benches")
    for sx in (-1, 1):
        f = frame((cx + sx * 3.0, cy, 0))
        b.box((0, 0, 0.4), (0.54, 1.75, 0.08), m["cherry"], frame=f)
        for iy in range(6):  # tufted leather
            for ix in range(2):
                c = (-0.125 + ix * 0.25, -0.7 + iy * 0.28, 0.455)
                b.sphere(c, (0.145, 0.16, 0.055), m["seat"], frame=f, segments=14, tint=(1, 1, 1))
        b.box((0, 0, 0.445), (0.5, 1.69, 0.06), m["seat"], frame=f)
        for lx in (-0.21, 0.21):
            for ly in (-0.8, 0.8):
                b.lathe((lx, ly, 0), [(0.02, 0), (0.028, 0.03), (0.02, 0.07), (0.038, 0.2), (0.026, 0.27), (0.04, 0.31), (0.036, 0.37)], m["cherry"], frame=f, segments=14)
        for iy in range(18):
            for s in (-1, 1):
                b.sphere((s * 0.272, -0.82 + iy * 0.0965, 0.42), (0.006, 0.011, 0.011), m["brass"], frame=f, segments=6)
    b.build(coll, bevel=0.01)


def globe_ball(b, m, center, r, rot):
    """A ball wearing the printed world map."""
    def surface(u, v):
        a, t = u * 2 * PI, (v - 0.5) * PI
        return center + rot @ Vector((math.cos(t) * math.cos(a), math.cos(t) * math.sin(a), math.sin(t))) * r
    b.grid(surface, 48, 24, m["globe"], uv=lambda u, v: (u, v))


# -- 4 ivy: see greenery.py. 5 card catalogue -----------------------------------------------

def card_catalogue(coll, m):
    back, depth = -8.96, 0.55
    front = back + depth
    y0, width, cols, rows = -8.85, 2.3, 6, 7
    cx, cy = back + depth / 2, y0 + width / 2
    b = Batch("Arc_CardCatalogue")
    b.box((cx, cy, 0.08), (depth + 0.03, width + 0.04, 0.16), m["cherry"])
    b.box((cx - 0.02, cy, 0.85), (depth - 0.04, width, 1.4), m["cherry"])
    b.box((cx + 0.02, cy, 1.56), (depth + 0.08, width + 0.1, 0.045), m["cherry"])
    b.box((cx + 0.01, cy, 1.525), (depth + 0.04, width + 0.05, 0.03), m["cherry"])
    cell_w, cell_h = (width - 0.08) / cols, 1.33 / rows
    pulled = {(1, 3): 0.34, (4, 1): 0.22, (2, 5): 0.4, (5, 4): 0.16}
    for c in range(cols):
        for r in range(rows):
            y, z = y0 + 0.04 + cell_w * (c + 0.5), 0.18 + cell_h * (r + 0.5)
            out = pulled.get((c, r), 0.0)
            fx = front + 0.005 + out
            b.box((fx, y, z), (0.03, cell_w - 0.018, cell_h - 0.018), m["wood"])
            b.box((fx + 0.017, y, z + 0.028), (0.006, 0.115, 0.05), m["brass"])  # label holder
            b.box((fx + 0.021, y, z + 0.028), (0.003, 0.1, 0.036), m["paper"])
            b.torus((fx + 0.022, y, z - 0.034), 0.022, 0.005, m["brass"], rot=(0, PI / 2 - 0.5, 0), segments=16, ring=6)
            b.sphere((fx + 0.018, y, z - 0.015), (0.01, 0.014, 0.01), m["brass"], segments=8)
            if out:
                for s in (-1, 1):
                    b.box((fx - out / 2 - 0.015, y + s * (cell_w / 2 - 0.018), z - 0.03), (out, 0.012, cell_h - 0.08), m["wood"])
                b.box((fx - out / 2 - 0.015, y, z - cell_h / 2 + 0.02), (out, cell_w - 0.04, 0.01), m["wood"])
                for k in range(int(out / 0.009)):
                    b.box((fx - 0.025 - k * 0.0088, y, z - 0.005 + rng.uniform(-0.004, 0.012)), (0.0016, cell_w - 0.065, cell_h - 0.06), m["paper"],
                          rot=(0, rng.uniform(-0.1, 0.16), 0))
    for _ in range(16):  # index cards spilled on the floor
        b.box((front + rng.uniform(0.35, 1.5), -7.6 + rng.uniform(-1, 1), rng.uniform(0.004, 0.012)), (0.13, 0.08, 0.0016), m["paper"],
              rot=(rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), rng.uniform(0, PI)))
    for i in range(3):
        closed_book(b, m, (cx, -8.4, 1.605 + i * 0.05), (0.2, 0.28, 0.048), rng.uniform(-0.4, 0.4), rng.choice(BINDINGS))
    b.build(coll, bevel=0.003)
    place(coll, "Arc_CatalogueVase", "brass_pot_01", (cx, -7.0, 1.585), yaw=0.4, height=0.3, tris=2500)

    b = Batch("Arc_FloorLamp")
    x, y = -8.3, -6.15
    b.lathe((x, y, 0), [(0.2, 0), (0.2, 0.02), (0.15, 0.045), (0.05, 0.07), (0.025, 0.12), (0.015, 0.2), (0.013, 0.8), (0.024, 0.83), (0.013, 0.86),
                        (0.012, 1.5)], m["brass"], segments=32)
    b.lathe((x, y, 1.46), [(0.27, 0), (0.262, 0.0), (0.155, 0.32), (0.163, 0.32), (0.27, 0)], m["shade"], segments=40, cap=False)
    for r, z in ((0.268, 1.462), (0.16, 1.778)):
        b.torus((x, y, z), r, 0.006, m["old_brass"], segments=40, ring=6)
    b.sphere((x, y, 1.56), (0.035, 0.035, 0.05), m["bulb"], segments=12)
    b.build(coll)
    point_light(coll, "Arc_FloorLamp", (x + 0.02, y, 1.62), 85, WARM, radius=0.08)


# -- 6 reading table ------------------------------------------------------------------------

def reading_table(coll, m, live):
    x0, z = -7.3, 0.785
    b = Batch("Arc_ReadingTable")
    b.box((x0, -2.5, 0.755), (1.24, 6.4, 0.06), m["cherry"])
    b.box((x0, -2.5, 0.788), (0.92, 6.0, 0.006), m["blotter"])  # inset green leather
    for s in (-1, 1):
        b.box((x0 + s * 0.5, -2.5, 0.68), (0.04, 6.1, 0.1), m["cherry"])
    for ly in (-5.45, -2.5, 0.45):
        for lx in (-0.46, 0.46):
            b.lathe((x0 + lx, ly, 0), [(0.03, 0), (0.045, 0.03), (0.03, 0.08), (0.05, 0.16), (0.034, 0.24), (0.034, 0.4), (0.06, 0.52), (0.04, 0.6), (0.055, 0.64),
                                       (0.05, 0.73)], m["cherry"], segments=20)
        b.box((x0, ly, 0.2), (0.9, 0.05, 0.05), m["cherry"])
        b.box((x0, ly, 0.68), (0.96, 0.05, 0.1), m["cherry"])
    b.box((x0, -2.5, 0.2), (0.05, 5.9, 0.05), m["cherry"])
    b.build(coll, bevel=0.01)

    b = Batch("Arc_Chairs")
    for i, y in enumerate((-4.8, -2.6, -0.4)):
        chair(b, m, (x0 - 0.98, y + rng.uniform(-0.1, 0.1), 0), -PI / 2 + rng.uniform(-0.1, 0.1))
        if i == 1:  # one chair pushed back and turned, as if someone just stood up
            chair(b, m, (x0 + 1.3, y + 0.3, 0), PI / 2 + 0.6)
        else:
            chair(b, m, (x0 + 0.98, y + rng.uniform(-0.1, 0.1), 0), PI / 2 + rng.uniform(-0.1, 0.1))
    b.build(coll, bevel=0.004)

    b = Batch("Arc_TableLamps")
    for i, y in enumerate((-4.6, -1.5, 0.2)):
        banker_lamp(b, m, x0, y, z, coll, f"Arc_TableLamp_{i}")
    b.build(coll, nocollide=True)

    b = Batch("Arc_TableBooks")
    open_book(b, m, (x0 + 0.28, -3.6, z + 0.005), PI / 2 + 0.15, OXBLOOD, 1.25)
    open_book(b, m, (x0 - 0.28, -0.7, z + 0.005), -PI / 2 - 0.2, FOREST, 1.1)
    h = z + 0.006
    for i in range(5):
        t = rng.uniform(0.035, 0.06)
        closed_book(b, m, (x0 + 0.22, -5.15, h + t / 2), (0.2, 0.28, t), rng.uniform(-0.3, 0.3), BINDINGS[(i * 5) % 12])
        h += t
    closed_book(b, m, (x0 - 0.25, -2.2, z + 0.03), (0.2, 0.28, 0.045), 1.2, TAN)
    closed_book(b, m, (x0 - 0.23, -2.2, z + 0.072), (0.17, 0.25, 0.035), 0.9, OXBLOOD)
    for i in range(4):
        b.decal((x0 + 0.05 + i * 0.06, -2.75 + i * 0.08, z + 0.007 + i * 0.001), (0.21, 0.3), m["script"], rot=(0, 0, PI / 2 + rng.uniform(-0.5, 0.5)))
    # inkwell and quill
    b.lathe((x0 + 0.1, -4.05, z + 0.003), [(0.035, 0), (0.04, 0.02), (0.032, 0.045), (0.016, 0.052), (0.02, 0.06)], m["iron"], segments=18)
    q = Vector((x0 + 0.1, -4.05, z + 0.04))

    def quill(u, v):
        w = 0.022 * math.sin(PI * min(1, max(0, v - 0.25) / 0.75) ** 0.7) if v > 0.25 else 0.0015
        return q + Vector((0.06 * v + 0.09 * v * v, 0.02 * v + (u - 0.5) * 2 * w, 0.26 * v))
    b.grid(quill, 4, 14, m["ivory"])
    b.build(coll, recalc=False)
    b = Batch("Arc_TableCandle")
    candle(b, m, live, coll, (x0 - 0.15, -3.1, z), name="Arc_TableCandle")
    b.build(coll)


# -- 7 paintings ----------------------------------------------------------------------------

def paintings(coll, m):
    b = Batch("Arc_Paintings")
    picture(b, m, -2.75, 3.35, 1.2, 1.364, "astronomer")
    picture(b, m, 1.8, 3.35, 1.3, 0.972, "ice")
    for y, h in ((-2.75, 1.364), (1.8, 0.972)):  # brass picture lights
        z = 3.35 + h / 2 + 0.32
        b.tube([(-8.95, y, z - 0.1), (-8.8, y, z + 0.05), (-8.62, y, z)], 0.01, m["brass"], segments=8)
        b.cyl((-8.62, y, z - 0.01), 0.03, 0.03, 0.5, m["brass"], rot=(PI / 2, 0, 0), segments=16)
        point_light(coll, f"Arc_PictureLight_{y:g}", (-8.5, y, z - 0.03), 12, (1.0, 0.8, 0.56), radius=0.06)
    b.build(coll, bevel=0.004, recalc=False)


# -- 9 display cases ---------------------------------------------------------------------------

def display_cases(coll, m):
    # A row in the open hall, north of the round rug. Not under the gallery:
    # a locus directly beneath another one (the telescope) gets confused with it.
    y = -1.1
    stands = (2.3, 3.4, 4.5)
    b = Batch("Arc_DisplayCases")
    g = Batch("Arc_CaseGlass")
    for x in stands:
        b.box((x, y, 0.06), (0.8, 0.8, 0.12), m["cherry"])
        b.box((x, y, 0.5), (0.7, 0.7, 0.8), m["cherry"])
        for a in range(4):
            f = frame((x, y, 0), a * PI / 2)
            b.box((0, -0.355, 0.5), (0.5, 0.02, 0.56), m["wood"], frame=f)
            for s in (-1, 1):
                b.box((s * 0.27, -0.36, 0.5), (0.04, 0.03, 0.64), m["cherry"], frame=f)
                b.box((0, -0.36, 0.5 + s * 0.3), (0.5, 0.03, 0.04), m["cherry"], frame=f)
            b.box((0.345, -0.345, 1.35), (0.022, 0.022, 0.76), m["brass"], frame=f)
            for z in (0.985, 1.72):
                b.box((0, -0.345, z), (0.69, 0.022, 0.022), m["brass"], frame=f)
            g.box((0, -0.345, 1.35), (0.67, 0.004, 0.72), m["case"], frame=f)
        b.box((x, y, 0.93), (0.8, 0.8, 0.06), m["cherry"])
        b.box((x, y, 0.965), (0.66, 0.66, 0.012), m["velvet"])
        b.box((x, y, 1.75), (0.74, 0.74, 0.04), m["cherry"])
        b.box((x, y - 0.3, 0.98), (0.16, 0.05, 0.006), m["paper"], rot=(0.4, 0, 0))
    b.build(coll, bevel=0.006)
    g.build(coll, nocollide=True)

    x, z = stands[0], 0.975
    b = Batch("Arc_Hourglass")
    bulb = Batch("Arc_HourglassBulbs")
    for dz in (0.015, 0.545):
        b.lathe((x, y, z + dz - 0.015), [(0.14, 0), (0.145, 0.012), (0.13, 0.03)], m["cherry"], segments=32)
    for dx, dy in ring(4, 0.115, PI / 4):
        b.lathe((x + dx, y + dy, z + 0.03), [(0.012, 0), (0.014, 0.06), (0.008, 0.1), (0.013, 0.24), (0.008, 0.4), (0.014, 0.44), (0.012, 0.5)], m["brass"], segments=10)
    bulb.lathe((x, y, z + 0.03), [(0.05, 0), (0.088, 0.04), (0.094, 0.09), (0.07, 0.16), (0.02, 0.225), (0.009, 0.25), (0.02, 0.275), (0.07, 0.34), (0.094, 0.41),
                                  (0.088, 0.46), (0.05, 0.5)], m["case"], segments=28)
    b.lathe((x, y, z + 0.034), [(0.078, 0), (0.084, 0.03), (0.06, 0.055), (0.003, 0.1)], m["sand"], segments=24)
    b.lathe((x, y, z + 0.34), [(0.005, -0.06), (0.058, 0.0), (0.07, 0.02), (0.03, 0.008), (0.002, 0.0)], m["sand"], segments=24)
    b.rod((x, y, z + 0.1), (x, y, z + 0.29), 0.0018, m["sand"], segments=5)
    b.build(coll)
    bulb.build(coll, nocollide=True)

    place(coll, "Arc_Bust", "marble_bust_01", (stands[1], y, 0.972), yaw=0.0, height=0.62, tris=9000, metal=0.0, tint=(1.5, 1.45, 1.35))

    x = stands[2]
    b = Batch("Arc_Crystals")
    b.rock((x, y, 1.0), (0.22, 0.2, 0.08), m["rock"], detail=3, rough=0.3)
    for i in range(15):
        a, tilt = rng.uniform(0, 2 * PI), rng.uniform(0.05, 0.75)
        r = rng.uniform(0.014, 0.04)
        length = rng.uniform(0.12, 0.42) * (1.1 - tilt * 0.7)
        d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
        root = Vector((x + math.cos(a) * 0.09 * tilt, y + math.sin(a) * 0.09 * tilt, 1.0))
        b.lathe(root, [(r * 0.85, 0), (r, length * 0.72), (r * 0.98, length * 0.76), (0.001, length)], m["crystal"], rot=d.to_track_quat('Z', 'Y').to_matrix(),
                segments=6, smooth=False)
    b.build(coll)
    for i, x in enumerate(stands):
        point_light(coll, f"Arc_CaseLight_{i}", (x, y - 0.2, 1.69), 7, (1.0, 0.9, 0.75), radius=0.05)
    point_light(coll, "Arc_CrystalGlow", (stands[2], y, 1.4), 5, (0.3, 0.7, 1.0), radius=0.1)


# -- 10 piano ---------------------------------------------------------------------------------

def piano(coll, m, live):
    cx, back, w = 4.4, -8.94, 1.5
    L = m["lacquer"]
    b = Batch("Arc_Piano")
    b.box((cx, back + 0.2, 0.34), (w - 0.06, 0.36, 0.6), L)
    b.box((cx, back + 0.385, 0.36), (w - 0.3, 0.012, 0.42), L)  # lower panel moulding
    b.box((cx, back + 0.22, 0.04), (w, 0.46, 0.08), L)
    b.box((cx, back + 0.24, 0.98), (w - 0.04, 0.44, 0.6), L)
    for s in (-1, 1):
        b.box((cx + s * (w / 2 - 0.02), back + 0.25, 0.68), (0.045, 0.5, 1.28), L)
        b.box((cx + s * (w / 2 - 0.035), back + 0.62, 0.72), (0.075, 0.34, 0.15), L)
        b.lathe((cx + s * (w / 2 - 0.05), back + 0.73, 0.06), [(0.04, 0), (0.05, 0.04), (0.03, 0.1), (0.05, 0.36), (0.04, 0.5), (0.052, 0.54), (0.05, 0.58)], L, segments=20)
        b.box((cx + s * (w / 2 - 0.05), back + 0.6, 0.03), (0.1, 0.42, 0.06), L)
    b.box((cx, back + 0.25, 1.34), (w + 0.05, 0.56, 0.03), L)
    b.box((cx, back + 0.25, 1.315), (w + 0.02, 0.52, 0.025), L)
    b.box((cx, back + 0.64, 0.655), (w - 0.06, 0.34, 0.05), L)
    b.box((cx, back + 0.815, 0.69), (w - 0.12, 0.02, 0.05), L)
    for s in (-1, 1):  # panels beside the music desk
        b.box((cx + s * 0.52, back + 0.465, 1.05), (0.34, 0.012, 0.36), L)
    keys_w, whites = w - 0.17, 52
    kw, x0 = keys_w / whites, cx - keys_w / 2
    for k in range(whites):
        b.box((x0 + kw * (k + 0.5), back + 0.72, 0.7), (kw - 0.0016, 0.15, 0.022), m["ivory"])
        if k % 7 in (0, 2, 3, 5, 6) and k < whites - 1:
            b.box((x0 + kw * (k + 1), back + 0.692, 0.718), (kw * 0.52, 0.095, 0.02), L)
    b.box((cx, back + 0.632, 0.72), (keys_w, 0.008, 0.012), m["seat"])  # red felt
    b.box((cx, back + 0.565, 0.79), (keys_w + 0.02, 0.015, 0.15), L, rot=(0.3, 0, 0))
    b.box((cx, back + 0.51, 1.09), (0.66, 0.016, 0.34), L, rot=(0.2, 0, 0))
    b.box((cx, back + 0.545, 0.925), (0.66, 0.05, 0.014), L)
    for s in (-1, 1):
        b.decal((cx + s * 0.116, back + 0.524, 1.095), (0.228, 0.32), m["score"], rot=(PI / 2 - 0.2, 0, PI))
    for px in (-0.1, 0.0, 0.1):
        b.box((cx + px, back + 0.47, 0.055), (0.045, 0.18, 0.012), m["brass"], rot=(-0.08, 0, 0))
    b.build(coll, bevel=0.005)
    b = Batch("Arc_PianoCandles")
    for s in (-1, 1):
        p = Vector((cx + s * 0.6, back + 0.47, 1.0))
        b.sphere(p, (0.035, 0.012, 0.035), m["brass"], segments=16)
        b.tube([p, p + Vector((s * 0.03, 0.06, -0.03)), p + Vector((s * 0.05, 0.12, 0.0)), p + Vector((s * 0.05, 0.13, 0.03))], 0.007, m["brass"], segments=8)
        candle(b, m, live, coll, p + Vector((s * 0.05, 0.13, 0.03)), name=f"Arc_PianoCandle_{s}", power=14)
    b.build(coll)

    b = Batch("Arc_PianoStool")
    s = Vector((cx, back + 1.32, 0))
    b.lathe(s, [(0.19, 0.44), (0.205, 0.46), (0.205, 0.49), (0.19, 0.53), (0.12, 0.555), (0.002, 0.56)], m["seat"], segments=36)
    b.lathe(s, [(0.2, 0.41), (0.21, 0.42), (0.21, 0.445), (0.19, 0.45)], L, segments=36)
    b.lathe(s, [(0.05, 0.12), (0.06, 0.16), (0.035, 0.22), (0.028, 0.3), (0.05, 0.36), (0.1, 0.42)], L, segments=20)
    for dx, dy in ring(4, 1.0, PI / 4):
        b.tube([s + Vector((dx * 0.03, dy * 0.03, 0.2)), s + Vector((dx * 0.12, dy * 0.12, 0.17)), s + Vector((dx * 0.2, dy * 0.2, 0.06)), s + Vector((dx * 0.25, dy * 0.25, 0.0))],
               [0.03, 0.025, 0.02, 0.026], L, segments=10)
    b.build(coll)


# -- lamps ----------------------------------------------------------------------------------

def pendants(coll, m):
    bottom = 4.7
    b = Batch("Arc_Pendants")
    for i, (x, y) in enumerate(((-2.6, -6.0), (2.6, -6.0), (-2.6, -1.5), (2.6, -1.5))):
        b.rod((x, y, 8.4), (x, y, bottom + 0.42), 0.007, m["iron"], segments=6)
        b.lathe((x, y, bottom), [(0.36, 0), (0.365, 0.015), (0.33, 0.07), (0.2, 0.17), (0.09, 0.23), (0.07, 0.3), (0.075, 0.38), (0.03, 0.42)], m["green_enamel"], segments=40, cap=False)
        b.lathe((x, y, bottom - 0.002), [(0.355, 0.002), (0.32, 0.066), (0.19, 0.163), (0.05, 0.2)], m["ivory"], segments=40, cap=False)
        b.torus((x, y, bottom + 0.005), 0.362, 0.008, m["old_brass"], segments=48, ring=6)
        b.sphere((x, y, bottom + 0.06), (0.055, 0.055, 0.075), m["bulb"], segments=16)
        point_light(coll, f"Arc_Pendant_{i}", (x, y, bottom - 0.06), 105, WARM, radius=0.07)
    b.build(coll, nocollide=True, recalc=False)


def build(coll, m, live):
    entrance(coll, m)
    armillary(coll, m)
    card_catalogue(coll, m)
    reading_table(coll, m, live)
    paintings(coll, m)
    display_cases(coll, m)
    piano(coll, m, live)
    pendants(coll, m)
