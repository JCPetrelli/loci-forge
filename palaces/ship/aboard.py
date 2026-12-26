"""Loci 7 to 11: the breach's litter, hammock, treasure, wheel, lantern."""
import math

from mathutils import Matrix, Vector

from common import BREACH_X, DECK, KEEL_Y, PI, QUARTER, rng
from loci_build import Batch, models, point_light
from loci_build.batch import frame
from seabed import starfish, staghorn, tubes


def breach(coll, m):
    """7: what lies round the hole in the hull."""
    b = Batch("Shp_BreachLitter")
    for dx, dy, yaw, n, tilt in ((-2.3, 4.6, 0.5, 1.9, 0.08), (2.5, 5.2, -0.7, 1.6, 0.1), (2.2, 4.4, 0.2, 1.3, 0.3), (-2.7, 5.7, -0.2, 1.2, 0.02)):
        b.box((BREACH_X + dx, KEEL_Y + dy, 0.07 + tilt * 0.5), (n, 0.26, 0.07), m["hull"], rot=(0, -tilt, yaw))
    for s in (-1, 1):  # splinters pointing in from the edges
        for i in range(7):
            z = 0.25 + i * 0.33
            k = math.sqrt(max(0.05, 1 - (max(0, z - 0.6) / 2.2) ** 2))
            x = BREACH_X + s * 1.6 * k
            y = KEEL_Y + 3.45
            b.rod((x + s * 0.3, y - 0.05, z), (x - s * rng.uniform(0.1, 0.4), y + rng.uniform(-0.05, 0.12), z + rng.uniform(-0.08, 0.08)), 0.06, m["inner"], segments=5, top=0.008)
    tubes(b, m["yellow"], m["dark"], (BREACH_X + 2.15, KEEL_Y + 3.95, 0), 0.7, 6)
    staghorn(b, m["orange"], (BREACH_X - 2.2, KEEL_Y + 4.0, 0), 0.2, 3)
    b.build(coll)
    point_light(coll, "Shp_BreachGlow", (BREACH_X + 0.6, KEEL_Y + 0.9, 2.3), 60, (0.55, 1.0, 0.9), radius=0.5)


def barrel(b, m, f, r=0.33, h=0.9):
    n = 16
    profile = [(r * 0.82, 0), (r * 0.94, h * 0.2), (r, h * 0.5), (r * 0.94, h * 0.8), (r * 0.82, h)]
    b.lathe((0, 0, 0), profile + [(r * 0.74, h), (r * 0.74, h - 0.05), (0, h - 0.05)], m["hull"], frame=f, segments=n * 2)
    for z, k in ((0.06, 0.86), (0.27, 0.975), (0.73, 0.975), (0.94, 0.86)):
        b.torus((0, 0, z * h), r * k, 0.017, m["rust"], frame=f, segments=32, ring=5)


def hammock(coll, m):
    """8: a sailor's hammock, slung in the hold."""
    b = Batch("Shp_Hammock")
    a, c = Vector((-4.6, KEEL_Y - 1.75, 1.95)), Vector((-0.9, KEEL_Y - 1.75, 1.95))
    for p in (a, c):
        b.lathe((p.x, p.y, -0.1), [(0.11, 0), (0.09, 0.2), (0.09, 3.0), (0.13, 3.1)], m["frame"], segments=12)
        b.torus((p.x, p.y, p.z), 0.11, 0.025, m["rope"], segments=20, ring=6)
    p0, p1 = a + Vector((0.8, 0, -0.42)), c - Vector((0.8, 0, 0.42))

    def cloth(u, v, lift=0.0):
        p = p0.lerp(p1, u)
        sag = 0.5 * math.sin(PI * u)
        w = 0.24 + 0.32 * math.sin(PI * u) ** 0.7
        s = (v - 0.5) * 2
        return p + Vector((0, s * w, -sag + 0.34 * s * s * math.sin(PI * u) ** 0.6 + lift + 0.012 * math.sin(u * 40 + v * 9)))
    b.sheet(cloth, 44, 16, m["canvas"])
    for end, post, u in ((p0, a, 0.0), (p1, c, 1.0)):
        for i in range(8):
            q = Vector(cloth(u, i / 7))
            b.rod(post, q, 0.009, m["rope"], segments=5)
    b.pillow(Vector(cloth(0.2, 0.5)) + Vector((0, 0, 0.12)), (0.42, 0.55, 0.18), m["cloth_red"], yaw=0.1)

    def blanket(u, v):  # hangs over the near side
        q = Vector(cloth(0.42 + 0.34 * u, 0.25 + 0.75 * min(1, v * 1.6), 0.05))
        return q + Vector((0, 0.05 * max(0, v - 0.6), -1.1 * max(0, v - 0.62)))
    b.sheet(blanket, 20, 20, m["cloth_red"])
    b.build(coll)
    b = Batch("Shp_HoldLamp")  # a lamp still burning on the beam over the hammock
    lx, ly, lz = -2.7, KEEL_Y - 0.15, 2.32
    b.rod((lx, ly, DECK - 0.25), (lx, ly, lz + 0.36), 0.012, m["rust"], segments=6)
    b.lathe((lx, ly, lz), [(0.1, 0), (0.13, 0.03), (0.13, 0.05), (0.09, 0.06)], m["brass"], segments=18)
    b.lathe((lx, ly, lz + 0.06), [(0.07, 0), (0.095, 0.07), (0.08, 0.18), (0, 0.2)], m["lamp"], segments=18)
    b.lathe((lx, ly, lz + 0.25), [(0.13, 0), (0.06, 0.07), (0.05, 0.11), (0, 0.12)], m["brass"], segments=18)
    b.build(coll)
    point_light(coll, "Shp_HoldLight", (lx, ly, lz - 0.2), 80, (1.0, 0.7, 0.38), radius=0.2)
    b = Batch("Shp_HoldStores")
    for x, y, r, h in ((-8.0, 2.1, 0.33, 0.95), (-8.3, 1.35, 0.33, 0.95), (-7.55, 0.2, 0.3, 0.85), (5.6, 3.0, 0.34, 0.95), (4.9, 3.25, 0.34, 0.95), (6.1, 2.2, 0.3, 0.85)):
        barrel(b, m, frame((x, y, 0), rng.uniform(0, 6)), r, h)
    barrel(b, m, Matrix.Translation((5.2, 3.0, 1.28)) @ Matrix.Rotation(PI / 2, 4, 'Y') @ Matrix.Translation((0, 0, -0.45)), 0.32, 0.9)
    barrel(b, m, Matrix.Translation((-7.2, -1.1, 0.3)) @ Matrix.Rotation(0.6, 4, 'Z') @ Matrix.Rotation(PI / 2, 4, 'Y') @ Matrix.Translation((0, 0, -0.45)), 0.32, 0.9)
    for x, y, s, yaw in ((3.1, 3.4, 0.7, 0.1), (2.35, 3.5, 0.6, -0.15), (3.0, 3.45, 0.5, 0.5)):  # crates
        z = 0.7 if s == 0.5 else 0
        f = frame((x, y, z), yaw)
        b.box((0, 0, s / 2), (s * 0.96, s * 0.96, s * 0.96), m["inner"], frame=f)
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box((sx * s * 0.45, sy * s * 0.45, s / 2), (s * 0.13, s * 0.13, s), m["frame"], frame=f)
        for z1 in (0.06, 0.94):
            for q in (0, PI / 2):
                for sy in (-1, 1):
                    b.box((0, sy * s * 0.48, s * z1), (s, 0.03, s * 0.12), m["frame"], frame=f @ Matrix.Rotation(q, 4, 'Z'))
    b.lathe((-2.9, KEEL_Y - 1.0, 0), [(0.2, 0), (0.17, 0.04), (0.15, 0.3), (0.19, 0.36), (0, 0.36)], m["frame"], segments=16)  # stool
    b.build(coll, bevel=0.006)


def treasure(coll, m):
    """9: the chest, its gold spilled over the sand."""
    x, y = 0.3, 2.75
    chest = models.place(coll, "Shp_Chest", "treasure_chest", (x, y, 0.16), yaw=0.12, height=0.95, tris=9000)
    hinge = Matrix.Translation((0, 0.26, 0.42))
    for obj in chest:
        if len(obj.data.polygons) and any(k in obj.data.name for k in ("lid", "lock")):
            obj.matrix_world = obj.matrix_world @ hinge @ Matrix.Rotation(-1.75, 4, 'X') @ hinge.inverted()
    b = Batch("Shp_Treasure")
    inside = chest[0].matrix_world.copy()

    def full(u, v):  # gold up to the brim
        p = Vector((0.86 * (u - 0.5), 0.42 * (v - 0.5), 0.36 + 0.09 * math.sin(PI * u) * math.sin(PI * v)))
        return inside @ p
    b.grid(full, 16, 10, m["gold"], tint=(0.8, 0.8, 0.8), keep=True)
    for i in range(110):
        u, v = rng.uniform(0.04, 0.96), rng.uniform(0.06, 0.94)
        b.lathe(full(u, v) + Vector((0, 0, 0.012)), [(0.0, -0.006), (0.048, -0.006), (0.05, 0), (0.048, 0.006), (0.036, 0.006), (0.034, 0.003), (0, 0.003)], m["silver" if i % 11 == 0 else "gold"], rot=(rng.gauss(0, 0.5), rng.gauss(0, 0.5), 0), segments=12)

    def heap(u, v):
        a, r = 2 * PI * u, 1.25 * (1 - v)
        return x + math.cos(a) * r * 1.25, y - 0.25 + math.sin(a) * r * 0.95, 0.0 + 0.24 * (1 - (r / 1.25) ** 1.6)
    b.grid(heap, 40, 10, m["gold"], tint=(0.8, 0.8, 0.8), keep=True)
    for i in range(330):
        a = i * 2.39996
        r = 1.42 * math.sqrt((i + 1) / 330)
        px, py = x + math.cos(a) * r * 1.25, y - 0.25 + math.sin(a) * r * 0.95
        if (py - KEEL_Y) > 2.9:
            continue
        z = max(0.015, 0.24 * (1 - min(1, r / 1.25) ** 1.6)) + 0.012
        b.lathe((px, py, z), [(0.0, -0.006), (0.048, -0.006), (0.05, 0), (0.048, 0.006), (0.036, 0.006), (0.034, 0.003), (0, 0.003)], m["silver" if i % 9 == 0 else "gold"], rot=(rng.gauss(0, 0.45), rng.gauss(0, 0.45), 0), segments=12)
    b.lathe((x - 1.0, y - 0.75, 0.05), [(0.11, 0), (0.1, 0.02), (0.025, 0.05), (0.022, 0.15), (0.045, 0.17), (0.022, 0.19), (0.1, 0.27), (0.115, 0.4), (0.1, 0.4), (0.085, 0.28), (0, 0.22)], m["gold"], rot=(0.25, -0.15, 0), segments=28)  # goblet
    f = Matrix.Translation((x + 0.95, y - 0.8, 0.13)) @ Matrix.Rotation(0.5, 4, 'Z') @ Matrix.Rotation(0.3, 4, 'X')  # crown
    b.torus((0, 0, 0), 0.15, 0.018, m["gold"], frame=f, segments=36, ring=7)
    for i in range(8):
        a = i * PI / 4
        p = Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 0))
        b.rod(f @ p, f @ (p * 1.18 + Vector((0, 0, 0.16))), 0.03, m["gold"], segments=6, top=0.008)
        b.sphere(p * 1.2 + Vector((0, 0, 0.175)), (0.02,) * 3, m["pearl"], frame=f, segments=10)
        b.sphere(p * 1.1, (0.02,) * 3, m["glow_blue" if i % 2 else "pink"], frame=f, segments=8)
    pts = [(x - 0.35 + 0.06 * i, y - 1.05 + 0.13 * math.sin(i * 0.7), 0.13 - 0.004 * i) for i in range(18)]
    for p in pts:
        b.sphere(p, (0.026,) * 3, m["pearl"], segments=9)
    b.build(coll)
    point_light(coll, "Shp_TreasureGlow", (x - 0.1, y - 0.75, 1.35), 95, (1.0, 0.72, 0.36), radius=0.25)


def wheel(coll, m):
    """10: the ship's wheel."""
    x, y = 9.1, KEEL_Y
    b = Batch("Shp_Wheel")
    for s in (-1, 1):  # pedestal
        b.box((x + s * 0.2, y, QUARTER + 0.5), (0.09, 0.3, 1.0), m["frame"])
        b.box((x + s * 0.2, y, QUARTER + 0.05), (0.14, 0.62, 0.1), m["frame"])
    b.cyl((x, y, QUARTER + 1.1), 0.13, 0.13, 0.62, m["frame"], rot=(0, PI / 2, 0), segments=20)
    for i in range(7):
        b.torus((x - 0.12 + i * 0.04, y, QUARTER + 1.1), 0.135, 0.018, m["rope"], rot=(0, PI / 2, 0), segments=24, ring=5)
    f = Matrix.Translation((x - 0.34, y, QUARTER + 1.1)) @ Matrix.Rotation(PI / 2, 4, 'Y') @ Matrix.Rotation(0.2, 4, 'Z')
    b.torus((0, 0, 0), 0.6, 0.05, m["frame"], frame=f, segments=56, ring=10)
    b.torus((0, 0, -0.045), 0.6, 0.014, m["brass"], frame=f, segments=56, ring=6)
    b.torus((0, 0, 0), 0.4, 0.028, m["frame"], frame=f, segments=44, ring=8)
    b.lathe((0, 0, -0.1), [(0.0, 0), (0.07, 0.0), (0.12, 0.04), (0.16, 0.05), (0.16, 0.15), (0.0, 0.18)], m["brass"], frame=f, segments=28)
    for i in range(8):
        a = i * PI / 4
        d = Vector((math.cos(a), math.sin(a), 0))
        g = f @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        b.lathe((0, 0, 0), [(0.03, 0.12), (0.045, 0.2), (0.026, 0.27), (0.04, 0.36), (0.026, 0.45), (0.042, 0.53), (0.036, 0.64), (0.022, 0.67), (0.034, 0.74), (0.036, 0.84), (0.02, 0.9), (0, 0.91)], m["frame"], frame=g, segments=12)
    b.build(coll)
    b = Batch("Shp_DeckLitter")
    starfish(b, m["purple"], (8.6, -0.9, QUARTER + 0.04), 0.2)
    barrel(b, m, frame((-9.3, 1.4, DECK), 0), 0.32, 0.9)
    for i in range(4):  # a coil of rope and a hatch forward
        b.torus((-4.2, -1.3, DECK + 0.05 + i * 0.07), 0.36 - 0.02 * (i % 2), 0.04, m["rope"], segments=36, ring=7)
    for i in range(7):
        b.box((-5.2 + i * 0.26, 1.6, DECK + 0.14), (0.05, 1.6, 0.06), m["frame"])
        b.box((-4.42, 0.85 + i * 0.25, DECK + 0.13), (1.7, 0.05, 0.05), m["frame"])
    for s in (-1, 1):
        b.box((-4.42 + s * 0.9, 1.6, DECK + 0.1), (0.1, 1.9, 0.22), m["inner"])
        b.box((-4.42, 1.6 + s * 0.9, DECK + 0.1), (1.9, 0.1, 0.22), m["inner"])
    staghorn(b, m["pink"], (-7.6, -1.2, DECK), 0.17, 3)
    tubes(b, m["teal"], m["dark"], (7.0, 3.4, DECK), 0.6, 6)
    staghorn(b, m["yellow"], (0.4, 3.5, DECK), 0.15, 3)
    b.build(coll)


def lantern(coll, m):
    """11: the great stern lantern, still burning."""
    x, y = 10.4, KEEL_Y + 1.85
    b = Batch("Shp_Lantern")
    z = QUARTER
    b.lathe((x, y, z), [(0.3, 0), (0.3, 0.1), (0.22, 0.14), (0.2, 0.7), (0.28, 0.76), (0.28, 0.84), (0.1, 0.9), (0.08, 1.02), (0.16, 1.1)], m["frame"], segments=8, smooth=False)
    base = z + 1.1
    b.lathe((x, y, base), [(0.1, 0), (0.3, 0.05), (0.33, 0.1), (0.28, 0.14), (0, 0.14)], m["gilt"], segments=6, smooth=False)
    for i in range(6):
        a = i * PI / 3
        lo, hi = Vector((x + math.cos(a) * 0.27, y + math.sin(a) * 0.27, base + 0.12)), Vector((x + math.cos(a) * 0.38, y + math.sin(a) * 0.38, base + 0.88))
        b.rod(lo, hi, 0.024, m["gilt"], segments=8)
        b.sphere(hi + Vector((0, 0, 0.12)), (0.04, 0.04, 0.07), m["gilt"], segments=10)
        a2 = a + PI / 3
        lo2, hi2 = Vector((x + math.cos(a2) * 0.27, y + math.sin(a2) * 0.27, base + 0.12)), Vector((x + math.cos(a2) * 0.38, y + math.sin(a2) * 0.38, base + 0.88))
        b.rod(lo.lerp(hi, 0.5), lo2.lerp(hi2, 0.5), 0.012, m["gilt"], segments=6)
    b.lathe((x, y, base + 0.88), [(0.42, 0), (0.44, 0.05), (0.36, 0.1), (0.28, 0.24), (0.12, 0.34), (0.1, 0.42), (0.15, 0.47), (0.05, 0.56), (0.03, 0.72), (0, 0.76)], m["gilt"], segments=6, smooth=False)
    b.lathe((x, y, base + 0.14), [(0.1, 0), (0.12, 0.1), (0.13, 0.3), (0.08, 0.45), (0.0, 0.55)], m["lamp"], segments=18)
    b.build(coll)
    g = Batch("Shp_LanternGlass")
    g.lathe((x, y, base + 0.13), [(0.262, 0), (0.365, 0.74)], m["glass"], segments=6, smooth=False, cap=False)
    g.build(coll, nocollide=True)
    point_light(coll, "Shp_LanternLight", (x, y, base + 1.75), 60, (1.0, 0.58, 0.24), radius=0.2)
    point_light(coll, "Shp_LanternLow", (x - 0.75, y - 0.6, base + 0.4), 34, (1.0, 0.58, 0.24), radius=0.2)


def build(coll, m):
    breach(coll, m)
    hammock(coll, m)
    treasure(coll, m)
    wheel(coll, m)
    lantern(coll, m)
