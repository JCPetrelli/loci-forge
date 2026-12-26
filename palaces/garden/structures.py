"""Ground, walls and the built loci of the garden."""
import math


from mathutils import Matrix, Vector

from common import HALF_X, HALF_Y, PATH_N, PATH_S, PATH_W, PATH_X, PI, POND, WALL_H, path_distance, rng
from loci_build import Batch, collider, place, point_light
from loci_build.batch import frame, smooth
from loci_build.kawara import gable


# -- ground ---------------------------------------------------------------------------

FLAT = [(-4.5, -9.4, 1.5), (-9.4, -4.8, 0.7), (-9.7, -0.6, 1.2), (-9.2, 8.3, 1.1), (-3.2, 8.4, 2.9), (3.6, 8.2, 2.9),
        (9.3, 8.3, 0.8), (9.7, 4.3, 0.5), (9.6, 0.2, 0.6), (9.3, -4.1, 1.0), (5.0, -8.9, 1.5), (8.6, -9.6, 1.3)]


def ground_height(x, y):
    """Moss mounds that die away at paths, walls, furniture and the pond."""
    e = math.hypot(x / POND[0], y / POND[1])
    if e < 1.12:
        return -0.78 * smooth((1.08 - e) / 0.45) - 0.015
    keep = smooth(path_distance(x, y) / 1.1) * smooth((e - 1.12) * 2.2)
    keep *= smooth((HALF_X - abs(x)) / 0.8 + 0.2) * smooth((HALF_Y - abs(y)) / 0.8 + 0.2)
    keep *= smooth((abs(x) - 0.9) / 0.9) if abs(y) < 6.6 else 1  # stepping stones to the bridge
    for fx, fy, r in FLAT:
        keep *= smooth((math.hypot(x - fx, y - fy) - r) / 0.8)
    bump = 0.5 + 0.5 * math.sin(x * 1.1 + 0.7) * math.cos(y * 0.9 + 0.3) + 0.25 * math.sin(x * 2.3 + y * 1.7)
    return 0.26 * keep * max(0, bump)


def ground(coll, m):
    b = Batch("Gdn_Ground")
    w, d = 2 * HALF_X + 0.4, 2 * HALF_Y + 0.4
    b.grid(lambda u, v: ((u - 0.5) * w, (v - 0.5) * d, ground_height((u - 0.5) * w, (v - 0.5) * d)), 122, 102, m["moss"],
           uv=lambda u, v: (u * w, v * d))
    b.build(coll, recalc=False)
    # dark pebbled bed under the water
    b = Batch("Gdn_PondBed")
    b.grid(lambda u, v: (math.cos(u * 2 * PI) * POND[0] * 1.07 * v, -math.sin(u * 2 * PI) * POND[1] * 1.07 * v,
                         ground_height(math.cos(u * 2 * PI) * POND[0] * 1.07 * v, -math.sin(u * 2 * PI) * POND[1] * 1.07 * v) + 0.03),
           48, 12, m["bed"], uv=lambda u, v: (math.cos(u * 2 * PI) * POND[0] * v, -math.sin(u * 2 * PI) * POND[1] * v))
    b.build(coll, nocollide=True, recalc=False)
    # you can cross the water as if it were ice, as before
    collider(coll, "Gdn_WaterFloor", (0, 0, -0.17), (2 * POND[0] * 0.98, 2 * POND[1] * 0.98, 0.1))


def paths(coll, m):
    b = Batch("Gdn_Paths")
    z, h = 0.004, 0.05
    for (cx, cy), (sx, sy) in (((0, PATH_S), (2 * PATH_X + 2 * PATH_W, 2 * PATH_W)), ((0, PATH_N), (2 * PATH_X + 2 * PATH_W, 2 * PATH_W)),
                               ((-PATH_X, (PATH_S + PATH_N) / 2), (2 * PATH_W, PATH_N - PATH_S - 2 * PATH_W)),
                               ((PATH_X, (PATH_S + PATH_N) / 2), (2 * PATH_W, PATH_N - PATH_S - 2 * PATH_W)),
                               ((0, (-HALF_Y + PATH_S - PATH_W) / 2), (2.0, HALF_Y + PATH_S - PATH_W + 0.02))):
        b.box((cx, cy, z), (sx, sy, h), m["gravel"], tint=(1, 1, 1))
    b.build(coll)

    # river stones set along both edges of the gravel
    b = Batch("Gdn_Kerb")
    edges = []
    for s in (-1, 1):
        o = PATH_W * s
        edges += [((-PATH_X - o, PATH_S - o), (PATH_X + o, PATH_S - o)), ((-PATH_X - o, PATH_N + o), (PATH_X + o, PATH_N + o)),
                  ((-PATH_X - o, PATH_S - o), (-PATH_X - o, PATH_N + o)), ((PATH_X + o, PATH_S - o), (PATH_X + o, PATH_N + o))]
        edges.append(((s * 1.02, -HALF_Y + 0.5), (s * 1.02, PATH_S - PATH_W)))
    for p, q in edges:
        p, q = Vector((*p, 0)), Vector((*q, 0))
        n = int((q - p).length / 0.27)
        for i in range(n + 1):
            c = p.lerp(q, (i + rng.uniform(-0.25, 0.25)) / n)
            if abs(c.x) < 0.98 and (c.y < -6.3 or 5.3 < c.y < 5.7):
                continue  # openings to the gate, the bridge
            if c.y > 7.0 and (1.0 < c.x < 6.2 or -4.1 < c.x < -2.3):
                continue  # the raked garden, the tea house's step
            r = rng.uniform(0.09, 0.15)
            b.rock(c + Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0.015)), (r * 1.2, r, r * 0.62), m["rock"],
                   rot=(0, 0, rng.uniform(0, PI)), detail=1, rough=0.2)
    b.build(coll, nocollide=True)

    b = Batch("Gdn_SteppingStones")
    for y in (-6.0, -5.2, -4.45, 4.45, 5.2):
        b.rock((rng.uniform(-0.12, 0.12), y, 0.0), (0.42, 0.33, 0.12), m["step"], rot=(0, 0, rng.uniform(-0.4, 0.4)), detail=3,
               rough=0.12, flat=0.45)
    b.build(coll)


def walls(coll, m):
    t = 0.34
    b = Batch("Gdn_Walls")
    sides = (((0, HALF_Y + t / 2), 2 * HALF_X + 2 * t, 0.0), ((0, -HALF_Y - t / 2), 2 * HALF_X + 2 * t, PI),
             ((-HALF_X - t / 2, 0), 2 * HALF_Y, PI / 2), ((HALF_X + t / 2, 0), 2 * HALF_Y, -PI / 2))
    roof = Batch("Gdn_WallRoof")
    for (cx, cy), length, yaw in sides:
        f = frame((cx, cy, 0), yaw)  # local -y faces the garden
        b.box((0, 0, 0.21), (length, t + 0.14, 0.42), m["footing"], frame=f)
        b.box((0, 0, WALL_H / 2 + 0.2), (length, t, WALL_H - 0.4), m["plaster"], frame=f, tint=(1, 1, 1))
        n = round(length / 3.0)
        for i in range(n + 1):  # timber frame
            b.box((-length / 2 + length * i / n, -0.015, WALL_H / 2 + 0.2), (0.15, t + 0.03, WALL_H - 0.4), m["dark_wood"], frame=f)
        for z in (WALL_H - 0.06, 0.5):
            b.box((0, -0.01, z), (length, t + 0.04, 0.12), m["dark_wood"], frame=f)
        gable(roof, (cx, cy, WALL_H + 0.34), length + 0.3, 0.46, 0.24, m["tile"], m["dark_wood"], yaw=yaw, pitch=0.235,
              ridge=0.13, seg=3, radius=0.045)
    b.build(coll, bevel=0.012)
    roof.build(coll)


# -- 1 entry gate -----------------------------------------------------------------------

def strap(b, x, y, z, length, side, mat):
    """An iron hinge strap with a leaf-shaped end and studs."""
    b.box((x, y, z), (length, 0.014, 0.07), mat)
    b.cyl((x + side * length / 2, y, z), 0.055, 0.055, 0.014, mat, rot=(PI / 2, 0, 0), segments=4, smooth=False)
    for k in range(4):
        b.sphere((x + (k / 3 - 0.5) * length * 0.85, y + 0.012, z), (0.018, 0.012, 0.018), mat, segments=8)


def entry_gate(coll, m):
    y = -HALF_Y
    b = Batch("Gdn_EntryGate")
    for sx in (-1, 1):
        b.lathe((sx * 1.3, y, 0), [(0.24, 0), (0.24, 0.12), (0.2, 0.2), (0.15, 0.2), (0.15, 3.05)], m["dark_wood"], segments=20)
        b.box((sx * 1.3, y - 0.85, 1.35), (0.2, 0.2, 2.7), m["dark_wood"])
        b.box((sx * 1.3, y - 0.42, 2.45), (0.12, 1.0, 0.16), m["dark_wood"])
        for i in range(5):  # door leaf of planks
            b.box((sx * (0.12 + i * 0.226), y + 0.02, 1.32), (0.22, 0.07, 2.5), m["hinoki"])
        for z in (0.35, 1.32, 2.3):
            b.box((sx * 0.57, y - 0.05, z), (1.12, 0.07, 0.13), m["dark_wood"])
            strap(b, sx * 0.72, y + 0.062, z, 0.78, -sx, m["iron"])
        b.torus((sx * 0.12, y + 0.1, 1.42), 0.075, 0.011, m["iron"], rot=(PI / 2, 0, 0), segments=20, ring=6)
        b.sphere((sx * 0.12, y + 0.075, 1.495), (0.035, 0.03, 0.035), m["iron"], segments=10)
        b.cyl((sx * 1.3, y + 0.19, 2.72), 0.09, 0.09, 0.02, m["bronze"], rot=(PI / 2, 0, 0), segments=16)
    b.box((0, y, 2.74), (3.4, 0.24, 0.26), m["dark_wood"])
    b.box((0, y, 3.02), (3.7, 0.3, 0.14), m["dark_wood"])
    b.box((0, y + 0.03, 0.03), (2.4, 0.34, 0.07), m["step"])
    for i in range(11):  # rafters
        x = -1.75 + i * 0.35
        for s in (-1, 1):
            b.box((x, y + s * 0.5, 3.14), (0.07, 1.15, 0.08), m["dark_wood"], rot=(-s * 0.42, 0, 0))
    b.build(coll, bevel=0.008)
    b = Batch("Gdn_EntryRoof")
    gable(b, (0, y, 3.52), 4.1, 1.12, 0.56, m["tile"], m["dark_wood"], ridge=0.22)
    b.build(coll)


# -- 2 arched bridge over the koi pond ------------------------------------------------------

def pond_and_bridge(coll, m):
    rx, ry = POND
    n = 58
    b = Batch("Gdn_PondRim")
    for i in range(n):
        a = i * 2 * PI / n + rng.uniform(-0.02, 0.02)
        k = 1.05 + rng.uniform(-0.02, 0.03)
        p = Vector((math.cos(a) * rx * k, math.sin(a) * ry * k, 0.0))
        if abs(p.x) < 0.98:
            continue  # the bridge lands here
        s = rng.uniform(0.2, 0.4)
        b.rock(p, (s * 1.1, s * 0.85, rng.uniform(0.15, 0.3)), m["rock"], rot=(rng.uniform(-0.15, 0.15), 0, a + PI / 2), detail=2,
               rough=0.28, flat=0.15)
    for dx, dy, s, h in ((-3.0, 1.5, 0.5, 0.55), (3.2, -1.3, 0.42, 0.42), (2.8, 1.7, 0.3, 0.32)):  # islets
        b.rock((dx, dy, -0.25), (s, s * 0.8, h), m["rock"], rot=(0, 0.1, rng.uniform(0, PI)), detail=3, rough=0.3)
    b.build(coll)

    half, top, width = 4.0, 0.85, 1.5

    def arc(y):
        return top * (1 - (y / half) ** 2) + 0.06

    b = Batch("Gdn_Bridge")
    boards = 44
    run = 2 * half / boards
    for i in range(boards):
        y = -half + run * (i + 0.5)
        tilt = math.atan(-2 * top * y / half ** 2)
        b.box((rng.uniform(-0.008, 0.008), y, arc(y) - 0.03), (width, run / math.cos(tilt) - 0.012, 0.06), m["hinoki"], rot=(tilt, 0, 0))
    ys = [-half - 0.12 + (2 * half + 0.24) * i / 24 for i in range(25)]
    for sx in (-1, 1):
        x = sx * (width / 2 + 0.03)
        for y0, y1 in zip(ys, ys[1:]):  # curved side beam
            ym = (y0 + y1) / 2
            tilt = math.atan(-2 * top * ym / half ** 2)
            b.box((x, ym, arc(ym) - 0.12), (0.1, (y1 - y0) / math.cos(tilt) + 0.012, 0.24), m["vermilion"], rot=(tilt, 0, 0),
                  tint=(1, 1, 1))
        for lift, r in ((0.84, 0.045), (0.46, 0.03)):
            b.tube([(x, y, arc(y) + lift) for y in ys], r, m["vermilion"], segments=10, tint=(1, 1, 1))
        for i in range(7):
            y = -half + 0.05 + (2 * half - 0.1) * i / 6
            z = arc(y)
            end = i in (0, 6)
            w = 0.085 if end else 0.062
            b.lathe((x, y, z - 0.3), [(w, 0), (w, 1.18), (w * 1.15, 1.18), (w * 1.15, 1.24)], m["vermilion"], segments=16)
            # onion-shaped bronze finial
            b.lathe((x, y, z + 0.94), [(w * 1.05, 0), (w * 1.05, 0.05), (w * 0.72, 0.075), (w * 0.72, 0.1), (w * 1.12, 0.15),
                                       (w * 0.95, 0.2), (w * 0.4, 0.245), (0.002, 0.28)], m["bronze"], segments=16)
        for y in (-2.3, 0.0, 2.3):  # piers stand in the water
            b.cyl((x * 0.86, y, (arc(y) - 0.9) / 2 - 0.05), 0.075, 0.07, arc(y) + 0.72, m["dark_wood"], segments=12)
    for y in (-2.3, 0.0, 2.3):
        b.box((0, y, arc(y) - 0.2), (width - 0.1, 0.12, 0.14), m["dark_wood"])
    b.build(coll, bevel=0.006)


# -- 3 sake barrels ---------------------------------------------------------------------

def sake_barrels(coll, m):
    x0, y = -4.5, -HALF_Y + 0.62
    b = Batch("Gdn_SakeBarrels")
    for dy in (-0.28, 0.28):
        b.box((x0, y + dy, 0.09), (2.6, 0.12, 0.14), m["dark_wood"])
    for i in range(6):
        b.box((x0 - 1.1 + i * 0.44, y, 0.19), (0.3, 0.82, 0.05), m["dark_wood"])

    def barrel(c, r, h, label):
        half = h / 2
        prof = [(r * 0.86, -half), (r * 0.95, -half + 0.03), (r, -half * 0.45), (r * 1.015, 0), (r, half * 0.45), (r * 0.95, half - 0.03),
                (r * 0.86, half), (r * 0.8, half - 0.015)]
        b.lathe(c, prof, m["straw"], segments=36)
        b.cyl(c + Vector((0, 0, half - 0.02)), r * 0.8, r * 0.8, 0.03, m["hinoki"], segments=28)
        for dz in (-half * 0.86, -half * 0.62, half * 0.62, half * 0.86):
            rr = r * (0.975 if abs(dz) > half * 0.7 else 1.0)
            b.torus(c + Vector((0, 0, dz)), rr, 0.017, m["rope"], segments=36, ring=6)
            b.torus(c + Vector((0, 0, dz + 0.026)), rr, 0.013, m["rope"], segments=36, ring=6)
        for a in range(6):  # ropes tied over the lid
            t = a * PI / 3 + 0.2
            b.tube([c + Vector((math.cos(t) * r * k, math.sin(t) * r * k, half + dz)) for k, dz in
                    ((0.05, 0.035), (0.6, 0.022), (0.93, 0.0), (1.01, -0.12))], 0.009, m["rope"], segments=5)
        b.sphere(c + Vector((0, 0, half + 0.035)), (0.05, 0.05, 0.03), m["rope"], segments=10)
        # the label follows the barrel's curve, facing the garden
        span, tall = 0.62, h * 0.52

        def face(u, v):
            a = PI / 2 - (0.5 - u) * 2 * span
            return c + Vector((math.cos(a) * (r * 1.02 + 0.008), math.sin(a) * (r * 1.02 + 0.008), (v - 0.5) * tall))
        b.grid(face, 10, 2, m[f"label{label}"], uv=lambda u, v: (u, v))

    for i, dx in enumerate((-0.82, 0.0, 0.82)):
        barrel(Vector((x0 + dx, y, 0.22 + 0.36)), 0.37, 0.72, i)
    for i, dx in enumerate((-0.41, 0.41)):
        barrel(Vector((x0 + dx, y, 0.95 + 0.34)), 0.35, 0.66, 3 + i)
    b.build(coll, recalc=False)


# -- 4 stone lantern --------------------------------------------------------------------

def hexagon(b, c, profile, mat, sides=6, turn=0.0):
    b.lathe(c, profile, mat, rot=(0, 0, turn), segments=sides, smooth=False)


def stone_lantern(coll, m):
    x, y = -9.4, -4.8
    c = Vector((x, y, 0))
    b = Batch("Gdn_StoneLantern")
    hexagon(b, c, [(0.52, 0), (0.52, 0.12), (0.44, 0.2), (0.3, 0.3)], m["stone"])
    b.lathe(c, [(0.24, 0.28), (0.17, 0.4), (0.15, 0.62), (0.19, 0.66), (0.2, 0.71), (0.19, 0.76), (0.15, 0.8), (0.155, 1.05), (0.2, 1.18)],
            m["stone"], segments=24)
    hexagon(b, c, [(0.24, 1.16), (0.42, 1.3), (0.44, 1.4), (0.33, 1.42)], m["stone"])
    for i in range(6):  # fire box: corner posts, sill and lintel, glowing paper within
        a = i * PI / 3
        b.box(c + Vector((math.cos(a) * 0.255, math.sin(a) * 0.255, 1.62)), (0.07, 0.07, 0.4), m["stone"], rot=(0, 0, a))
        a += PI / 6
        for z in (1.45, 1.8):
            b.box(c + Vector((math.cos(a) * 0.235, math.sin(a) * 0.235, z)), (0.05, 0.25, 0.06), m["stone"], rot=(0, 0, a))
    hexagon(b, c, [(0.19, 1.44), (0.19, 1.82)], m["flame"], turn=0)
    # roof with upturned corners
    ring = 24
    levels = ((0.63, 1.9, 0.09), (0.64, 1.95, 0.09), (0.44, 2.03, 0.05), (0.26, 2.13, 0.02), (0.13, 2.24, 0.0))

    def roof(u, v):
        k = v * (len(levels) - 1)
        i = min(int(k), len(levels) - 2)
        t = k - i
        r, z, up = (levels[i][n] * (1 - t) + levels[i + 1][n] * t for n in range(3))
        a = u * 2 * PI
        corner = abs(math.cos(3 * a)) ** 6
        rr = r * math.cos(PI / 6) / math.cos((a + PI / 6) % (PI / 3) - PI / 6) if r > 0.2 else r
        return c + Vector((math.cos(a) * rr, math.sin(a) * rr, z + up * corner))
    b.grid(roof, ring, 8, m["stone"])
    hexagon(b, c, [(0.28, 1.84), (0.6, 1.9)], m["stone"])
    b.lathe(c, [(0.15, 2.22), (0.17, 2.27), (0.11, 2.31), (0.13, 2.37), (0.12, 2.44), (0.05, 2.52), (0.002, 2.57)], m["stone"], segments=20)
    b.build(coll, bevel=0.008)
    point_light(coll, "Gdn_LanternLight", (x + 0.0, y, 1.62), 0.1, (1.0, 0.7, 0.35), radius=0.1)


# -- 5 bamboo water spout ------------------------------------------------------------------

def culm(b, p0, p1, r, mat, step=0.24, segments=12):
    """A bamboo pole: slightly waisted between raised nodes."""
    p0, p1 = Vector(p0), Vector(p1)
    n = max(1, round((p1 - p0).length / step))
    pts, radii = [], []
    for i in range(n):
        for t, k in ((0.0, 1.13), (0.05, 1.0), (0.5, 0.95), (0.95, 1.0)):
            pts.append(p0.lerp(p1, (i + t) / n))
            radii.append(r * k)
    pts.append(p1)
    radii.append(r * 1.1)
    b.tube(pts, radii, mat, segments=segments)


def water_spout(coll, m):
    x, y = -9.7, -0.6
    b = Batch("Gdn_WaterSpout")
    # a hollowed boulder for a basin
    seg = 28
    prof = [(0.34, 0.0), (0.5, 0.12), (0.52, 0.34), (0.44, 0.55), (0.33, 0.585), (0.29, 0.56), (0.26, 0.42), (0.002, 0.36)]

    def basin(u, v):
        k = v * (len(prof) - 1)
        i = min(int(k), len(prof) - 2)
        t = k - i
        r = prof[i][0] * (1 - t) + prof[i + 1][0] * t
        z = prof[i][1] * (1 - t) + prof[i + 1][1] * t
        a = u * 2 * PI
        w = 1 + (0.1 * math.sin(2 * a + 0.6) + 0.05 * math.sin(5 * a)) * (1 if v < 0.55 else 0.35)
        return (x + math.cos(a) * r * w, y + math.sin(a) * r * w, z)
    b.grid(basin, seg, 21, m["stone"])
    culm(b, (x - 0.12, y - 0.92, 0), (x - 0.12, y - 0.92, 1.12), 0.06, m["bamboo"])
    culm(b, (x - 0.16, y - 1.02, 1.0), (x, y - 0.2, 0.84), 0.036, m["bamboo"], step=0.3)
    b.torus((x - 0.12, y - 0.92, 0.98), 0.066, 0.012, m["rope"], segments=16, ring=6)
    # shishi-odoshi: a rocking bamboo arm on a frame beside the basin
    for dy in (0.62, 0.92):
        culm(b, (x + 0.1, y + dy, 0), (x + 0.1, y + dy, 0.62), 0.032, m["bamboo"])
    b.rod((x + 0.1, y + 0.58, 0.5), (x + 0.1, y + 0.96, 0.5), 0.016, m["dark_wood"])
    culm(b, (x - 0.4, y + 0.77, 0.33), (x + 0.62, y + 0.77, 0.69), 0.062, m["dry_bamboo"], step=0.3)
    b.rock((x - 0.42, y + 0.77, 0.08), (0.2, 0.16, 0.14), m["rock"], detail=2)
    # ladle across the basin
    b.rod((x - 0.42, y - 0.08, 0.6), (x + 0.3, y + 0.06, 0.62), 0.011, m["dry_bamboo"], segments=8)
    b.lathe((x + 0.35, y + 0.07, 0.6), [(0.05, 0), (0.055, 0.08), (0.048, 0.08), (0.044, 0.012), (0.001, 0.012)], m["dry_bamboo"], segments=16)
    for dx, dy, s in ((0.72, -0.35, 0.24), (0.8, 0.22, 0.18), (0.6, 0.55, 0.13), (-0.3, -0.62, 0.17), (0.35, -0.66, 0.14),
                      (0.95, -0.08, 0.1)):
        b.rock((x + dx, y + dy, 0.02), (s, s * 0.8, s * 0.6), m["rock"], rot=(0, 0, rng.uniform(0, PI)), detail=2)
    for _ in range(60):  # pebbles round the foot
        a, r = rng.uniform(0, 2 * PI), rng.uniform(0.5, 0.95)
        s = rng.uniform(0.025, 0.05)
        b.rock((x + math.cos(a) * r, y + math.sin(a) * r, 0.01), (s, s * 0.8, s * 0.5), m["step"], detail=1)
    b.build(coll)
    b = Batch("Gdn_Basin")
    b.cyl((x, y, 0.5), 0.285, 0.285, 0.01, m["still_water"], segments=24)
    b.build(coll, nocollide=True)


# -- 7 taiko drum -------------------------------------------------------------------------

def taiko_drum(coll, m):
    x, y = -9.2, 8.3
    f = Matrix.Translation((x, y, 1.28)) @ Matrix.Rotation(PI / 2 - 0.0, 4, 'Y')
    b = Batch("Gdn_TaikoDrum")
    prof = [(0.6, -0.5), (0.655, -0.36), (0.7, -0.18), (0.715, 0), (0.7, 0.18), (0.655, 0.36), (0.6, 0.5)]
    b.lathe((0, 0, 0), prof, m["lacquer"], frame=f, segments=48, cap=False)
    for s in (-1, 1):
        b.torus((0, 0, s * 0.485), 0.612, 0.02, m["black"], frame=f, segments=48, ring=8)
        for row, r in ((0.43, 0.638), (0.39, 0.65)):  # two rows of tacks
            for i in range(44):
                a = (i + (0.5 if row == 0.39 else 0)) * 2 * PI / 44
                b.sphere((math.cos(a) * r, math.sin(a) * r, s * row), (0.017, 0.017, 0.017), m["black"], frame=f, segments=6)
        # the skin: a disc carrying the triple-comma crest
        turn = Matrix.Translation((x + s * 0.505, y, 1.28)) @ Matrix.Rotation(s * PI / 2, 4, 'Z') @ Matrix.Rotation(PI / 2, 4, 'X')
        b.grid(lambda u, v: (math.cos(u * 2 * PI) * 0.6 * v, -math.sin(u * 2 * PI) * 0.6 * v, 0), 48, 3, m["skin"], frame=turn,
               uv=lambda u, v: (0.5 + 0.5 * v * math.cos(u * 2 * PI), 0.5 - 0.5 * v * math.sin(u * 2 * PI)))
    for a in (0.8, PI - 0.8):  # carrying rings
        b.torus((math.cos(a) * 0.0 + 0.0, 0.74 * (1 if a < 1 else -1), 0), 0.07, 0.013, m["iron"], frame=f, segments=20, ring=6)
    # stand: curved black legs, cross rails with bronze ends
    for dy in (-0.52, 0.52):
        for sx in (-1, 1):
            b.tube([(x + sx * 0.2, y + dy, 1.02), (x + sx * 0.3, y + dy, 0.7), (x + sx * 0.36, y + dy, 0.3), (x + sx * 0.52, y + dy, 0.0)],
                   [0.05, 0.05, 0.055, 0.07], m["black"], segments=12)
        b.box((x, y + dy, 0.62), (0.95, 0.09, 0.1), m["black"])
        b.box((x, y + dy, 0.98), (0.62, 0.1, 0.09), m["black"])
        for sx in (-1, 1):
            b.box((x + sx * 0.48, y + dy, 0.62), (0.03, 0.105, 0.115), m["gold"])
    for sx in (-0.3, 0.3):
        b.box((x + sx, y, 0.3), (0.08, 1.05, 0.08), m["black"])
    b.rod((x + 0.62, y - 0.3, 0.7), (x + 0.42, y + 0.2, 0.69), 0.02, m["hinoki"], segments=10, top=0.016)
    b.rod((x + 0.66, y - 0.16, 0.7), (x + 0.4, y + 0.3, 0.7), 0.02, m["hinoki"], segments=10, top=0.016)
    b.build(coll, bevel=0.005, recalc=False)


# -- 8 tea house --------------------------------------------------------------------------

def tea_house(coll, m):
    cx, cy = -3.2, 8.4
    w, d, floor = 4.2, 2.6, 0.45
    front = cy - d / 2
    b = Batch("Gdn_TeaHouse")
    for sx in (-1, 0, 1):  # raised on stones
        for sy in (-1, 1):
            b.rock((cx + sx * (w / 2 - 0.15), cy + sy * (d / 2 - 0.15), 0.05), (0.22, 0.2, 0.12), m["step"], detail=2, flat=0.3)
            b.box((cx + sx * (w / 2 - 0.15), cy + sy * (d / 2 - 0.15), 0.25), (0.14, 0.14, 0.32), m["dark_wood"])
    b.box((cx, cy, 0.2), (w - 0.5, d - 0.5, 0.36), m["black"])  # darkness under the floor
    b.box((cx, cy, floor - 0.06), (w, d, 0.1), m["dark_wood"])
    for i in range(5):  # veranda boards
        b.box((cx, front + 0.07 + i * 0.125, floor + 0.01), (w, 0.118, 0.04), m["hinoki"])
    y0 = front + 0.66
    for i in range(3):  # tatami, bound in dark cloth
        x = cx - 1.24 + i * 1.24
        ym, dd = (y0 + cy + d / 2 - 0.12) / 2, cy + d / 2 - 0.12 - y0
        b.box((x, ym, floor + 0.02), (1.2, dd, 0.05), m["tatami"], tint=(1, 1, 1))
        for s in (-1, 1):
            b.box((x + s * 0.58, ym, floor + 0.022), (0.045, dd, 0.05), m["cloth_dark"])
    b.rock((cx, front - 0.38, 0.05), (0.72, 0.3, 0.2), m["step"], detail=3, rough=0.1, flat=0.45)  # step stone
    top = floor + 2.35
    posts = [(cx + sx * (w / 2 - 0.08), cy + sy * (d / 2 - 0.08)) for sx in (-1, 1) for sy in (-1, 1)]
    posts += [(cx + sx * (w / 2 - 0.08), y0) for sx in (-1, 1)]
    for px, py in posts:
        b.box((px, py, (floor + top) / 2), (0.12, 0.12, top - floor), m["dark_wood"])

    def shoji(p, width, height, yaw, cols, rows):
        f = frame(p, yaw)
        b.box((0, 0, height / 2), (width, 0.012, height), m["paper"], frame=f, tint=(1, 1, 1))
        for s in (-1, 1):
            b.box((s * (width / 2 - 0.025), 0, height / 2), (0.05, 0.045, height), m["dark_wood"], frame=f)
            b.box((0, 0, 0.03 if s < 0 else height - 0.03), (width, 0.045, 0.06), m["dark_wood"], frame=f)
        b.box((0, 0, 0.32), (width, 0.03, 0.045), m["dark_wood"], frame=f)
        b.box((0, 0, 0.17), (width - 0.08, 0.02, 0.28), m["hinoki"], frame=f)
        for i in range(1, cols):
            b.box((-width / 2 + width * i / cols, 0, height / 2 + 0.16), (0.014, 0.03, height - 0.36), m["dark_wood"], frame=f)
        for k in range(1, rows):
            b.box((0, 0, 0.34 + (height - 0.4) * k / rows), (width - 0.06, 0.028, 0.014), m["dark_wood"], frame=f)

    h = top - floor - 0.28
    for i in range(4):
        shoji((cx - 1.5 + i * 1.0, cy + d / 2 - 0.08, floor + 0.04), 1.0, h, 0, 4, 6)
    for sx in (-1, 1):
        ym, dd = (y0 + cy + d / 2) / 2, cy + d / 2 - y0
        for k in (-1, 1):
            shoji((cx + sx * (w / 2 - 0.08), ym + k * dd / 4, floor + 0.04), dd / 2, h, PI / 2, 4, 6)
    # hanging scroll in the middle of the back wall
    b.decal((cx - 0.05, cy + d / 2 - 0.125, floor + 1.25), (0.5, 1.25), m["scroll"], rot=(PI / 2, 0, 0))
    for z in (0.61, 1.89):
        b.rod((cx - 0.34, cy + d / 2 - 0.13, floor + z), (cx + 0.24, cy + d / 2 - 0.13, floor + z), 0.018, m["black"], segments=8)
    for sy in (-1, 1):
        b.box((cx, cy + sy * (d / 2 - 0.08), top - 0.06), (w + 0.5, 0.14, 0.2), m["dark_wood"])
    b.box((cx, y0, top - 0.06), (w, 0.1, 0.16), m["dark_wood"])
    for sx in (-1, 1):
        b.box((cx + sx * (w / 2 - 0.08), cy, top - 0.06), (0.13, d + 0.3, 0.2), m["dark_wood"])
    run, rise = d / 2 + 0.62, 0.95
    for i in range(17):  # rafters show under the eaves
        x = cx - w / 2 - 0.4 + i * (w + 0.8) / 16
        for s in (-1, 1):
            b.box((x, cy + s * run / 2, top + rise * 0.5 + 0.02), (0.06, math.hypot(run, rise), 0.08), m["dark_wood"],
                  rot=(-s * math.atan2(rise, run), 0, 0))
    for sx in (-1, 1):  # plastered gables
        b.prism([(-run * 0.8, 0), (run * 0.8, 0), (0, rise * 0.8)], 0.06, m["plaster"],
                center=(cx + sx * (w / 2 - 0.05), cy, top + 0.04), rot=(PI / 2, 0, PI / 2))
    b.build(coll, bevel=0.005)
    b = Batch("Gdn_TeaRoof")
    gable(b, (cx, cy, top + rise + 0.2), w + 1.1, run, rise, m["tile"], m["dark_wood"], ridge=0.24, sag=0.16, seg=6)
    b.build(coll)

    # tea things: iron kettle on a brazier, a low table with a tea set, a paper lamp
    b = Batch("Gdn_TeaThings")
    k = Vector((cx + 1.15, y0 + 0.5, floor + 0.045))
    b.lathe(k, [(0.16, 0), (0.22, 0.06), (0.24, 0.16), (0.21, 0.24), (0.17, 0.24), (0.16, 0.2), (0.001, 0.2)], m["bronze"], segments=28)
    b.lathe(k + Vector((0, 0, 0.2)), [(0.08, 0), (0.16, 0.05), (0.175, 0.11), (0.14, 0.18), (0.07, 0.205), (0.07, 0.215), (0.012, 0.23),
                                      (0.018, 0.25), (0.002, 0.265)], m["black"], segments=28)
    b.tube([k + Vector((-0.13, 0, 0.38)), k + Vector((-0.12, 0, 0.5)), k + Vector((0, 0, 0.56)), k + Vector((0.12, 0, 0.5)), k + Vector((0.13, 0, 0.38))],
           0.009, m["black"], segments=8)
    b.tube([k + Vector((0, -0.15, 0.31)), k + Vector((0, -0.22, 0.34)), k + Vector((0, -0.26, 0.4))], [0.025, 0.018, 0.013], m["black"], segments=10)
    t = Vector((cx - 0.55, y0 + 0.55, floor + 0.045))
    b.box(t + Vector((0, 0, 0.27)), (1.0, 0.6, 0.04), m["lacquer"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(t + Vector((sx * 0.43, sy * 0.24, 0.125)), (0.05, 0.05, 0.25), m["lacquer"])
    for sx in (-1, 1):
        b.box((t.x + sx * 0.82, t.y, floor + 0.075), (0.46, 0.46, 0.08), m["felt"])
    b.build(coll, bevel=0.012)
    place(coll, "Gdn_TeaSet", "tea_set_01", t + Vector((0, 0, 0.29)), yaw=0.4, scale=0.75, tris=5000)
    b = Batch("Gdn_PaperLamp")
    p = Vector((cx + 1.5, cy + 0.75, floor + 0.045))
    b.box(p + Vector((0, 0, 0.34)), (0.24, 0.24, 0.5), m["flame"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(p + Vector((sx * 0.125, sy * 0.125, 0.32)), (0.018, 0.018, 0.64), m["black"])
    for z in (0.08, 0.34, 0.6):
        for s in (-1, 1):
            b.box(p + Vector((0, s * 0.125, z)), (0.25, 0.014, 0.014), m["black"])
            b.box(p + Vector((s * 0.125, 0, z)), (0.014, 0.25, 0.014), m["black"])
    b.build(coll)
    point_light(coll, "Gdn_TeaHouseLamp", (cx, cy + 0.2, floor + 1.95), 46, (1.0, 0.72, 0.42), radius=0.25)


# -- 9 zen rock garden ------------------------------------------------------------------

def rock_garden(coll, m):
    cx, cy = 3.6, 8.2
    w, d = 4.6, 2.6
    b = Batch("Gdn_RockGarden")
    b.box((cx, cy, 0.0), (w, d, 0.05), m["step"])
    b.decal((cx, cy, 0.045), (w, d), m["raked"])
    for sy in (-1, 1):  # kerb of long granite blocks
        x = cx - w / 2 - 0.16
        while x < cx + w / 2 + 0.1:
            n = min(rng.uniform(0.6, 1.0), cx + w / 2 + 0.16 - x)
            b.box((x + n / 2, cy + sy * (d / 2 + 0.08), 0.07), (n - 0.012, 0.16, 0.17), m["step"])
            x += n
    for sx in (-1, 1):
        for k in range(3):
            b.box((cx + sx * (w / 2 + 0.08), cy - d / 2 + d * (k + 0.5) / 3, 0.07), (0.16, d / 3 - 0.012, 0.17), m["step"])
    b.build(coll, bevel=0.012)
    # three standing stones, each its own shape
    b = Batch("Gdn_ZenRocks")
    for dx, dy, r, h, yaw in ((-1.3, 0.2, 0.52, 1.0, 0.3), (-0.55, -0.45, 0.32, 0.36, 1.2), (0.95, 0.3, 0.46, 0.58, 2.2)):
        b.rock((cx + dx, cy + dy, h * 0.28), (r, r * 0.74, h * 0.78), m["rock"], rot=(0.08, 0.12, yaw), detail=4, rough=0.34)
    b.rock((cx + 1.35, cy + 0.02, 0.05), (0.2, 0.15, 0.14), m["rock"], detail=3)
    b.build(coll)


# -- 11 carp streamers (the pole; the fish are cloth, see plants.py) --------------------------

def carp_pole(coll, m):
    x, y, top = 9.7, 4.3, 6.2
    b = Batch("Gdn_CarpPole")
    for i in range(7):
        a = i * 2 * PI / 7
        b.rock((x + math.cos(a) * 0.27, y + math.sin(a) * 0.27, 0.06), (0.17, 0.13, 0.17), m["rock"], rot=(0, 0, a), detail=2)
    culm(b, (x, y, 0), (x, y, top), 0.058, m["dry_bamboo"], step=0.42, segments=14)
    b.sphere((x, y, top + 0.1), (0.085, 0.085, 0.085), m["gold"], segments=16)
    c = Vector((x, y - 0.02, top - 0.12))
    b.torus(c, 0.26, 0.012, m["gold"], rot=(PI / 2, 0, 0), segments=28, ring=6)
    for i in range(12):  # arrow wheel
        a = i * PI / 6
        d = Vector((math.cos(a), 0, math.sin(a)))
        b.rod(c, c + d * 0.36, 0.007, m["black"], segments=6)
        b.box(c + d * 0.32, (0.12, 0.004, 0.055), m["vermilion"], rot=(0, -a, 0))
    b.build(coll)


# -- 10 bonsai's stand and pot (the tree is in plants.py) ----------------------------------------

def bonsai_stand(coll, m):
    x, y = 9.3, 8.3
    b = Batch("Gdn_BonsaiStand")
    b.box((x, y, 0.05), (0.98, 0.72, 0.1), m["step"])
    b.box((x, y, 0.86), (0.98, 0.66, 0.05), m["dark_wood"])
    b.box((x, y, 0.79), (0.86, 0.54, 0.08), m["dark_wood"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.tube([(x + sx * 0.38, y + sy * 0.22, 0.8), (x + sx * 0.4, y + sy * 0.24, 0.5), (x + sx * 0.37, y + sy * 0.21, 0.25),
                    (x + sx * 0.42, y + sy * 0.26, 0.1)], [0.042, 0.036, 0.034, 0.045], m["dark_wood"], segments=10)
    b.box((x, y, 0.32), (0.74, 0.42, 0.035), m["dark_wood"])
    # oval glazed pot
    ring = 40

    def pot(u, v):
        prof = ((0.3, 0.0), (0.33, 0.02), (0.39, 0.12), (0.41, 0.17), (0.41, 0.19), (0.37, 0.19), (0.36, 0.15), (0.001, 0.15))
        k = v * (len(prof) - 1)
        i = min(int(k), len(prof) - 2)
        t = k - i
        r = prof[i][0] * (1 - t) + prof[i + 1][0] * t
        z = prof[i][1] * (1 - t) + prof[i + 1][1] * t
        a = u * 2 * PI
        sq = 1 / (abs(math.cos(a)) ** 3 + abs(math.sin(a)) ** 3) ** (1 / 3)
        return (x + math.cos(a) * r * sq, y + math.sin(a) * r * sq * 0.62, 0.92 + z)
    b.grid(pot, ring, 14, m["cobalt"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((x + sx * 0.24, y + sy * 0.13, 0.905), (0.08, 0.06, 0.04), m["cobalt"])
    b.build(coll, bevel=0.008)


# -- 12 porcelain urn --------------------------------------------------------------------------

def porcelain_urn(coll, m):
    x, y = 9.6, 0.2
    b = Batch("Gdn_UrnStand")
    b.lathe((x, y, 0), [(0.46, 0), (0.46, 0.06), (0.4, 0.1), (0.36, 0.16), (0.4, 0.22), (0.42, 0.26), (0.001, 0.26)], m["lacquer"], segments=8,
            smooth=False)
    b.build(coll, bevel=0.01)
    place(coll, "Gdn_Urn", "antique_ceramic_vase_01", (x, y, 0.26), yaw=0.5, height=1.28, tris=6000, rough=0.6)


# -- 13 well -----------------------------------------------------------------------------

def well(coll, m):
    x, y = 9.3, -4.1
    b = Batch("Gdn_Well")
    n = 13
    for row in range(3):  # courses of rough blocks
        for i in range(n):
            a = (i + 0.5 * (row % 2)) * 2 * PI / n
            b.box((x + math.cos(a) * 0.66, y + math.sin(a) * 0.66, 0.13 + row * 0.25), (0.22 + rng.uniform(-0.02, 0.03), 0.325, 0.235),
                  m["step"], rot=(0, 0, a))
    b.lathe((x, y, 0), [(0.57, 0.1), (0.57, 0.8)], m["black"], segments=32, cap=False)
    for i in range(4):  # square timber curb
        a = i * PI / 2
        b.box((x + math.cos(a) * 0.62, y + math.sin(a) * 0.62, 0.82), (0.16, 1.5, 0.1), m["old_wood"], rot=(0, 0, a))
    b.cyl((x, y, 0.42), 0.57, 0.57, 0.01, m["still_water"], segments=32)
    for dy in (-0.72, 0.72):
        b.box((x, y + dy, 1.2), (0.12, 0.12, 2.4), m["old_wood"])
        for s in (-1, 1):
            b.box((x + s * 0.2, y + dy, 2.1), (0.5, 0.08, 0.08), m["old_wood"], rot=(0, s * 0.8, 0))
    b.box((x, y, 2.3), (0.14, 1.8, 0.14), m["old_wood"])
    # pulley wheel, rope and bucket
    b.torus((x, y, 2.02), 0.13, 0.028, m["dark_wood"], rot=(PI / 2, 0, 0), segments=28, ring=8)
    for k in range(3):
        b.rod((x + math.cos(k * PI / 3) * 0.13, y, 2.02 + math.sin(k * PI / 3) * 0.13),
              (x - math.cos(k * PI / 3) * 0.13, y, 2.02 - math.sin(k * PI / 3) * 0.13), 0.012, m["dark_wood"], segments=6)
    b.rod((x, y - 0.05, 2.02), (x, y + 0.05, 2.02), 0.03, m["iron"], segments=10)
    b.rod((x, y, 2.23), (x, y, 2.05), 0.016, m["iron"], segments=8)
    b.tube([(x - 0.14, y, 2.02), (x - 0.13, y, 1.4), (x - 0.1, y, 0.5)], 0.013, m["rope"], segments=7)
    b.tube([(x + 0.14, y, 2.02), (x + 0.2, y + 0.1, 1.5), (x + 0.45, y + 0.42, 1.2)], 0.013, m["rope"], segments=7)
    b.build(coll, bevel=0.012)
    b = Batch("Gdn_WellRoof")
    gable(b, (x, y, 2.86), 2.1, 0.72, 0.4, m["tile"], m["dark_wood"], yaw=PI / 2, ridge=0.16)
    b.build(coll)
    place(coll, "Gdn_WellBucket", "wooden_bucket_01", (x + 0.5, y + 0.5, 0.87), yaw=0.6, height=0.4, tris=2500)


# -- 14 red umbrella and bench -----------------------------------------------------------------

def umbrella_bench(coll, m):
    x, y = 5.0, -8.9
    b = Batch("Gdn_UmbrellaBench")
    for i in range(4):
        b.box((x, y - 0.27 + i * 0.18, 0.4), (1.95, 0.165, 0.05), m["dark_wood"])
    for sx in (-0.82, 0.82):
        b.box((x + sx, y, 0.19), (0.09, 0.62, 0.38), m["dark_wood"])
    b.box((x, y, 0.2), (1.6, 0.06, 0.1), m["dark_wood"])

    def cloth(u, v):  # felt laid over the seat, falling over the front and back
        s = (v - 0.5) * 1.2
        over = max(0, abs(s) - 0.385)
        yy = math.copysign(min(abs(s), 0.385 + 0.02), s)
        return (x + (u - 0.5) * 1.72, y + yy + math.sin(u * 40) * 0.006 * (over > 0), 0.437 - over)
    b.grid(cloth, 60, 24, m["felt"])
    b.build(coll, bevel=0.008)
    b = Batch("Gdn_UmbrellaTray")
    b.box((x - 0.45, y, 0.452), (0.44, 0.32, 0.02), m["lacquer"])
    for dx, dy in ((-0.1, 0.03), (0.09, -0.04)):
        b.lathe((x - 0.45 + dx, y + dy, 0.462), [(0.025, 0), (0.04, 0.03), (0.042, 0.075), (0.036, 0.075), (0.032, 0.02), (0.001, 0.02)],
                m["cobalt"], segments=18)
    b.build(coll, bevel=0.005)

    px, py, top = x - 1.2, y + 0.05, 2.75
    b = Batch("Gdn_UmbrellaPole")
    b.lathe((px, py, 0), [(0.3, 0), (0.3, 0.08), (0.1, 0.12), (0.07, 0.3), (0.035, 0.3)], m["step"], segments=28)
    culm(b, (px, py, 0.2), (px, py, top), 0.03, m["dry_bamboo"], step=0.5)
    b.lathe((px, py, top - 0.12), [(0.05, 0), (0.075, 0.06), (0.06, 0.2), (0.02, 0.26), (0.002, 0.3)], m["black"], segments=18)
    b.build(coll)
    b = Batch("Gdn_UmbrellaCanopy")
    ribs, radius = 32, 1.65
    for i in range(ribs):  # paper panels sag between the ribs
        a0, a1 = i * 2 * PI / ribs, (i + 1) * 2 * PI / ribs

        def panel(u, v, a0=a0, a1=a1):
            a = a0 + (a1 - a0) * u
            r = 0.05 + (radius - 0.05) * v
            return (px + math.cos(a) * r, py + math.sin(a) * r, top + 0.05 - 0.52 * v ** 1.15 - 0.03 * v * math.sin(PI * u))
        b.grid(panel, 2, 6, m["umbrella"])
        d = Vector((math.cos(a0), math.sin(a0), 0))
        b.tube([Vector((px, py, top + 0.035)) + d * radius * v + Vector((0, 0, -0.52 * v ** 1.15 - 0.012)) for v in (0.03, 0.35, 0.7, 1.02)],
               0.007, m["dry_bamboo"], segments=5)
        b.rod(Vector((px, py, top - 0.5)), Vector((px, py, top - 0.18)) + d * radius * 0.5, 0.006, m["dry_bamboo"], segments=5)
    for v, r in ((0.5, 0.004), (0.995, 0.009)):
        b.torus((px, py, top + 0.05 - 0.52 * v ** 1.15), 0.05 + (radius - 0.05) * v, r, m["black"], segments=64, ring=5)
    b.build(coll, nocollide=True)


# -- 15 moon gate -------------------------------------------------------------------------

def moon_gate(coll, m):
    """The way on: a round, closed door in the south wall, framed in stone.
    Round where the entry gate is square and roofed."""
    x, y, r = 8.6, -HALF_Y, 1.15
    c = Vector((x, y + 0.02, r + 0.15))
    b = Batch("Gdn_MoonGate")
    b.cyl(c + Vector((0, 0.03, 0)), r + 0.34, r + 0.34, 0.12, m["plaster"], rot=(PI / 2, 0, 0), segments=48, smooth=False)
    n = 22
    for i in range(n):  # ring of dressed stones
        a = i * 2 * PI / n
        if c.z + math.sin(a) * (r + 0.13) < 0.05:
            continue
        b.box(c + Vector((math.cos(a) * (r + 0.13), 0.12, math.sin(a) * (r + 0.13))), (0.27, 0.3, 2 * PI * (r + 0.13) / n - 0.014),
              m["step"], rot=(0, -a, 0))
    for sx in (-1, 1):  # leaves made of boards cut to the circle
        k = 6
        for i in range(k):
            x0, x1 = 0.012 + (r - 0.02) * i / k, 0.012 + (r - 0.02) * (i + 1) / k - 0.006
            z0, z1 = math.sqrt(max(0, r * r - x0 * x0)), math.sqrt(max(0, r * r - x1 * x1))
            outline = [(sx * x0, -z0), (sx * x1, -z1), (sx * x1, z1), (sx * x0, z0)]
            b.prism(outline if sx > 0 else outline[::-1], 0.06, m["vermilion"], center=c + Vector((0, 0.13, 0)), rot=(PI / 2, 0, 0))
        for z in (-0.55, 0.0, 0.55):  # rows of bronze studs
            half = math.sqrt(r * r - z * z) - 0.1
            for j in range(5):
                b.sphere(c + Vector((sx * (0.1 + (half - 0.1) * j / 4), 0.165, z)), (0.034, 0.025, 0.034), m["bronze"], segments=12)
        b.lathe(c + Vector((sx * 0.17, 0.16, 0.24)), [(0.075, 0), (0.07, 0.02), (0.03, 0.035), (0.001, 0.04)], m["bronze"], rot=(-PI / 2, 0, 0),
                segments=20)
        b.torus(c + Vector((sx * 0.17, 0.2, 0.17)), 0.075, 0.011, m["bronze"], rot=(PI / 2 - 0.15, 0, 0), segments=24, ring=8)
    b.box((x, y + 0.42, 0.03), (2.1, 0.55, 0.1), m["step"])
    b.build(coll, bevel=0.008)


def build(coll, m):
    for step in (ground, paths, walls, entry_gate, pond_and_bridge, sake_barrels, stone_lantern, water_spout, taiko_drum, tea_house,
                 rock_garden, bonsai_stand, carp_pole, porcelain_urn, well, umbrella_bench, moon_gate):
        step(coll, m)

