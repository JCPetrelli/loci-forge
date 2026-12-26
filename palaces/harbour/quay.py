"""The quay itself and its loci: fish stall, café table, lobster pots, lemon
tree, drying nets, treadwheel crane, rowing boat."""
import math

from mathutils import Matrix, Vector

import boats
from common import FACADE, HEAD, HEAD_R, MOLE_X0, MOLE_X1, MOLE_Y1, PI, QUAY_X0, QUAY_X1, QUAY_Y0, SEA, STEPS, STEP_Y, UPPER, rng
from loci_build import Batch, Foliage, collider, models, point_light
from loci_build.batch import frame


def ground(coll, m):
    b = Batch("Hbr_Quay")
    y1 = -0.42
    b.grid(lambda u, v: (QUAY_X0 + (MOLE_X0 - QUAY_X0) * u, FACADE + (y1 - FACADE) * v, 0), 1, 1, m["paving"], uv=lambda u, v: (u * 26, v * 6.3), tint=(1, 1, 1))
    y2 = STEP_Y
    x0, x1 = MOLE_X0 + 0.42, MOLE_X1 - 0.55
    b.grid(lambda u, v: (MOLE_X0 + (x1 - MOLE_X0) * u, FACADE + (y1 - FACADE) * v, 0), 1, 1, m["paving"], uv=lambda u, v: (26 + u * 5.45, v * 6.3), tint=(1, 1, 1))
    b.grid(lambda u, v: (x0 + (x1 - x0) * u, y1 + (y2 - y1) * v, 0), 1, 1, m["paving"], uv=lambda u, v: (26.42 + u * 5.03, 6.3 + v * 6.0), tint=(1, 1, 1))
    top = STEP_Y + STEPS * 0.32
    b.grid(lambda u, v: (x0 + (x1 - x0) * u, top + (MOLE_Y1 - top) * v, UPPER), 1, 1, m["paving"], uv=lambda u, v: (u * 5.03, v * 9), tint=(1, 1, 1))
    n = 40  # the round head
    ring = [(HEAD[0] + math.cos(2 * PI * i / n) * (HEAD_R - 0.4), HEAD[1] + math.sin(2 * PI * i / n) * (HEAD_R - 0.4), UPPER + 0.004) for i in range(n)]
    b._add(ring, [tuple(range(n))], Matrix.Identity(4), m["paving"], False, [[(x, y) for x, y, _ in ring]], (1, 1, 1))
    b.build(coll, recalc=False)

    b = Batch("Hbr_QuayWalls")
    # coping stones along the water, walls below them, green where the tide reaches
    x = QUAY_X0
    while x < QUAY_X1 - 0.05:
        w = min(rng.uniform(0.9, 1.3), QUAY_X1 - x)
        b.box((x + w / 2, -0.2, -0.13), (w - 0.012, 0.46, 0.29 + rng.uniform(-0.008, 0.008)), m["edge"])
        x += w
    b.box(((QUAY_X0 + QUAY_X1) / 2, -0.25, -0.65), (QUAY_X1 - QUAY_X0, 0.4, 0.8), m["wall"], tint=(1, 1, 1))
    b.box(((QUAY_X0 + QUAY_X1) / 2, -0.23, -2.2), (QUAY_X1 - QUAY_X0, 0.4, 2.4), m["wet"], tint=(1, 1, 1))
    for lo, hi, z in ((0.0, STEP_Y, 0.0), (STEP_Y, HEAD[1] - 4.4, UPPER)):
        y = lo
        while y < hi - 0.05:
            w = min(rng.uniform(0.9, 1.3), hi - y)
            b.box((MOLE_X0 + 0.2, y + w / 2, z - 0.13), (0.46, w - 0.012, 0.29 + rng.uniform(-0.008, 0.008)), m["edge"])
            y += w
        b.box((MOLE_X0 + 0.25, (lo + hi) / 2, (z - 0.27 - 1.0) / 2), (0.4, hi - lo, z + 0.73), m["wall"], tint=(1, 1, 1))
        b.box((MOLE_X0 + 0.23, (lo + hi) / 2, -2.2), (0.4, hi - lo, 2.4), m["wet"], tint=(1, 1, 1))
    # the parapet on the sea side
    for lo, hi, z in ((FACADE - 1.0, STEP_Y, 0.0), (STEP_Y, HEAD[1] - 4.3, UPPER)):
        b.box((MOLE_X1 - 0.25, (lo + hi) / 2, z / 2 - 1.1), (0.6, hi - lo, z + 4.0), m["wall"], tint=(1, 1, 1))
        y = lo
        while y < hi - 0.05:
            w = min(rng.uniform(1.0, 1.4), hi - y)
            b.box((MOLE_X1 - 0.25, y + w / 2, z + 0.98), (0.74, w - 0.012, 0.17), m["edge"])
            y += w
    n = 44
    for i in range(n):  # the head: coping, wall, tide line
        a = 2 * PI * (i + 0.5) / n
        d = Vector((math.cos(a), math.sin(a), 0))
        if d.y < -0.8:
            continue
        w = 2 * PI * HEAD_R / n
        p = Vector((*HEAD, 0)) + d * (HEAD_R - 0.2)
        b.box(p + Vector((0, 0, UPPER - 0.13)), (0.46, w - 0.012, 0.29 + rng.uniform(-0.008, 0.008)), m["edge"], rot=(0, 0, a))
        b.box(p + Vector((0, 0, -0.14)) - d * 0.03, (0.4, w, 1.75), m["wall"], rot=(0, 0, a), tint=(1, 1, 1))
        b.box(p + Vector((0, 0, -2.2)) - d * 0.02, (0.4, w, 2.4), m["wet"], rot=(0, 0, a), tint=(1, 1, 1))
    b.build(coll, bevel=0.014)

    b = Batch("Hbr_Breakwater")  # boulders outside the mole
    for i in range(74):
        if i < 46:
            p = (MOLE_X1 + rng.uniform(0.5, 2.8), rng.uniform(-9, 17))
        else:
            a = rng.uniform(-0.9, 1.9)
            r = HEAD_R + rng.uniform(0.4, 2.4)
            p = (HEAD[0] + math.cos(a) * r, HEAD[1] + math.sin(a) * r)
        s = rng.uniform(0.6, 1.25)
        b.rock((*p, SEA - 0.1 + rng.uniform(-0.3, 0.45)), (s, s * rng.uniform(0.7, 1), s * rng.uniform(0.6, 0.9)), m["rock"], rot=(rng.uniform(0, 6), rng.uniform(0, 6), 0), detail=2)
    b.build(coll, nocollide=True)
    b = Batch("Hbr_Seabed")
    b.grid(lambda u, v: (-32 + 62 * u, -9 + 52 * v, -3.3 - 0.9 * v + 0.2 * math.sin(u * 17 + v * 9)), 16, 14, m["seabed"], uv=lambda u, v: (u * 62, v * 52), tint=(1, 1, 1))
    b.build(coll, nocollide=True, recalc=False)


def edges(coll):
    """Invisible rails: nobody falls in."""
    mid = (QUAY_X0 + QUAY_X1) / 2
    collider(coll, "Hbr_RailQuay", (mid, -0.02, 1.3), (QUAY_X1 - QUAY_X0, 0.08, 3.4))
    collider(coll, "Hbr_RailMole", (MOLE_X0 + 0.02, 7.8, 1.6), (0.08, 15.7, 4.4))
    collider(coll, "Hbr_RailSea", (MOLE_X1 - 0.3, 4.6, 1.6), (0.5, 24.0, 4.4))
    collider(coll, "Hbr_Houses", (0, FACADE - 0.1, 2), (34, 0.3, 5))
    n = 40
    for i in range(n):
        a = 2 * PI * i / n
        if math.sin(a) < -0.78:
            continue
        collider(coll, "Hbr_RailHead", (HEAD[0] + math.cos(a) * (HEAD_R - 0.05), HEAD[1] + math.sin(a) * (HEAD_R - 0.05), 2.4), (0.55, 0.55, 3.6))


def fish(b, f, length, mat, belly):
    """A fish along local x, head at +x, lying on its side."""
    s = f @ Matrix.Diagonal((length, length, length * 0.42, 1))

    def body(u, v):
        a = 2 * PI * v
        w = 0.15 * math.sin(PI * min(1, u * 0.93 + 0.07)) ** 0.75 * (1 - 0.35 * (1 - u)) + 0.012
        return -0.5 + u, math.cos(a) * w, math.sin(a) * w
    b.grid(body, 12, 10, mat, frame=s)
    for y in (-1, 1):
        b._add([(-0.47, 0, 0), (-0.66, y * 0.15, 0.03), (-0.58, 0, 0)], [(0, 1, 2)], s, mat, False)
        b._add([(-0.47, 0, 0.01), (-0.58, 0, 0.01), (-0.66, y * 0.15, 0.04)], [(0, 1, 2)], s, mat, False)
    b.prism([(0.1, 0.1), (-0.05, 0.24), (-0.2, 0.11)], 0.02, mat, frame=s)
    b.sphere((0.36, 0.03, 0.12), (0.022, 0.022, 0.03), belly, frame=s, segments=8)


def lobster(b, f, m, s=1.0):
    k = f @ Matrix.Scale(s, 4)
    b.sphere((0.02, 0, 0.04), (0.1, 0.045, 0.04), m["lobster"], frame=k, segments=14)
    for i in range(6):
        b.sphere((-0.09 - i * 0.032, 0, 0.036 - i * 0.003), (0.026, 0.04 - i * 0.003, 0.03 - i * 0.002), m["lobster"], frame=k, segments=10)
    for t in (-0.5, 0, 0.5):
        b.box((-0.3, t * 0.06, 0.018), (0.07, 0.03, 0.008), m["lobster"], rot=(0, 0, -t), frame=k)
    for y in (-1, 1):
        b.tube([(0.07, y * 0.03, 0.04), (0.13, y * 0.1, 0.045), (0.2, y * 0.1, 0.04)], [0.012, 0.012, 0.014], m["lobster"], frame=k, segments=6)
        b.sphere((0.25, y * 0.095, 0.04), (0.065, 0.032, 0.022), m["lobster"], frame=k, segments=10)
        b.rod((0.28, y * 0.075, 0.04), (0.35, y * 0.08, 0.04), 0.013, m["lobster"], frame=k, segments=6, top=0.003)
        b.tube([(0.1, y * 0.015, 0.05), (0.25, y * 0.05, 0.16), (0.1, y * 0.2, 0.2)], 0.003, m["lobster"], frame=k, segments=4)
        for i in range(4):
            b.tube([(0.05 - i * 0.03, y * 0.035, 0.03), (0.06 - i * 0.045, y * 0.1, 0.06), (0.05 - i * 0.06, y * 0.15, 0.004)], 0.005, m["lobster"], frame=k, segments=5)


def awning(b, m, f, w, d, z, drop, colours, stripes=9):
    for i in range(stripes):
        mat = m[colours[i % 2]]

        def cloth(u, v, i=i):
            return -w / 2 + w * (i + u) / stripes, d * v, z - drop * v - 0.07 * math.sin(PI * v)

        def valance(u, v, i=i):
            return -w / 2 + w * (i + u) / stripes, d + 0.02 * v, z - drop - v * (0.12 + 0.09 * math.sin(PI * u))
        b.sheet(cloth, 2, 8, mat, frame=f)
        b.sheet(valance, 8, 2, mat, frame=f)


def fish_stall(coll, m):
    """2: ice, fish in rows, lobsters, and a striped awning."""
    x, y = -12.2, -5.0
    f = frame((x, y, 0))
    b = Batch("Hbr_FishStall")
    w, d = 3.0, 1.15
    slope = 0.24
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * (w / 2 - 0.08), sy * (d / 2 - 0.08), 0.42), (0.09, 0.09, 0.84), m["wood"], frame=f)
        b.rod((sx * (w / 2 + 0.03), d / 2 + 0.12, 0), (sx * (w / 2 + 0.03), d / 2 + 0.12, 2.2), 0.032, m["door_blue"], frame=f, segments=10)
        b.rod((sx * (w / 2 + 0.03), -d / 2 - 0.35, 0), (sx * (w / 2 + 0.03), -d / 2 - 0.35, 2.75), 0.032, m["door_blue"], frame=f, segments=10)
        b.rod((sx * (w / 2 + 0.03), -d / 2 - 0.35, 2.72), (sx * (w / 2 + 0.03), d / 2 + 0.45, 2.24), 0.022, m["door_blue"], frame=f, segments=8)
    for i in range(12):
        b.box((-w / 2 + (i + 0.5) * w / 12, d / 2 + 0.01, 0.42), (w / 12 - 0.012, 0.03, 0.72), m["door_blue"], frame=f)
    b.box((0, 0, 0.8), (w, d, 0.05), m["wood"], frame=f)
    awning(b, m, f @ Matrix.Translation((0, -d / 2 - 0.35, 0)), w + 0.25, d + 0.85, 2.76, 0.52, ("cream_cloth", "blue_cloth"))

    def bed(u, v):
        e = min(u, 1 - u, v, 1 - v)
        return -w / 2 + 0.05 + (w - 0.1) * u, d / 2 - 0.05 - (d - 0.1) * v, 0.84 + 0.05 * min(1, e / 0.05) + slope * v + 0.012 * math.sin(u * 61) * math.sin(v * 37)
    b.grid(lambda u, v: bed(1 - u, v), 44, 18, m["ice"], frame=f, tint=(1, 1, 1), keep=True)
    for s in (-1, 1):
        b.box((s * w / 2, 0, 0.93), (0.035, d + 0.03, 0.2), m["wood"], frame=f, rot=(-0.2, 0, 0))
    b.box((0, d / 2, 0.87), (w + 0.05, 0.035, 0.13), m["wood"], frame=f)
    lie = Matrix.Rotation(-math.atan2(slope, d), 4, 'X')

    def put(u, v, yaw, length, mat):
        px, py, pz = bed(1 - u, v)
        fish(b, f @ Matrix.Translation((px, py, pz + 0.025)) @ lie @ Matrix.Rotation(yaw, 4, 'Z'), length, m[mat], m["black"])
    for k in range(3):
        for i in range(9):
            put(0.04 + i * 0.031, 0.2 + k * 0.27, PI / 2 + rng.uniform(-0.12, 0.12), 0.3, "silver_fish" if (i + k) % 5 else "blue_fish")
    for k in range(3):
        for i in range(5):
            put(0.365 + i * 0.055, 0.2 + k * 0.27, PI / 2 + rng.uniform(-0.1, 0.1), 0.34, "red_fish")
    for i in range(2):
        put(0.75, 0.24 + i * 0.27, rng.uniform(-0.1, 0.1) + 0.1, 0.72, "blue_fish" if i else "silver_fish")
    for i in range(4):
        px, py, pz = bed(1 - (0.69 + i * 0.075), 0.76)
        lobster(b, f @ Matrix.Translation((px, py, pz + 0.01)) @ lie @ Matrix.Rotation(PI / 2 + rng.uniform(-0.3, 0.3) + PI, 4, 'Z'), m, 0.95)
    # a hanging scale, a price board, baskets
    b.rod((0.95, -0.1, 2.5), (0.95, -0.1, 2.02), 0.006, m["black"], frame=f, segments=5)
    b.cyl((0.95, -0.1, 1.94), 0.13, 0.13, 0.06, m["white"], rot=(PI / 2, 0, 0), frame=f, segments=28)
    b.torus((0.95, -0.1, 1.94), 0.13, 0.016, m["brass"], rot=(PI / 2, 0, 0), frame=f, segments=28, ring=6)
    b.rod((0.95, -0.065, 1.94), (0.99, -0.065, 2.02), 0.005, m["red"], frame=f, segments=5)
    for s in (-1, 0, 1):
        b.rod((0.95, -0.1, 1.82), (0.95 + s * 0.16, -0.1 + (0.12 if s == 0 else -0.05), 1.55), 0.004, m["black"], frame=f, segments=4)
    b.lathe((0.95, -0.1, 1.5), [(0.02, 0), (0.12, 0.015), (0.19, 0.06), (0.185, 0.06), (0.11, 0.022), (0.002, 0.012)], m["brass"], frame=f, segments=28)
    b.box((0, 0.66 + 0.5, 2.36), (1.5, 0.035, 0.34), m["wood"], frame=f)
    b.decal((0, 0.66 + 0.519, 2.36), (1.44, 0.29), m["fish_sign"], rot=(PI / 2, 0, PI), frame=f)
    b.build(coll, bevel=0.004)
    for i, (dx, dy, yaw) in enumerate(((2.0, 0.35, 0.2), (2.05, -0.35, 1.7))):
        models.place(coll, f"Hbr_Basket_{i}", "wicker_basket_01", (x + dx, y + dy, 0.0), yaw, scale=1.25, tris=2600)
    b = Batch("Hbr_BasketFish")
    for i in range(12):
        a = rng.uniform(0, 6.28)
        fish(b, frame((x + 2.0 + rng.uniform(-0.14, 0.14), y + 0.35 + rng.uniform(-0.09, 0.09), 0.1 + i * 0.008), a), 0.26, m["silver_fish"], m["black"])
    b.build(coll)


def parasol(b, m, x, y, z0, r, height, colours):
    n = 8
    for i in range(n):
        def gore(u, v, i=i):
            a = 2 * PI * (i + u) / n
            rr = r * (0.01 + 0.99 * v) * (1 - 0.055 * math.sin(PI * u) * v)
            return x + math.cos(a) * rr, y + math.sin(a) * rr, z0 + height - 0.52 * v ** 1.25 * (r / 1.5)

        def fringe(u, v, i=i):
            a = 2 * PI * (i + u) / n
            rr = r * (1 - 0.055 * math.sin(PI * u))
            return x + math.cos(a) * rr, y + math.sin(a) * rr, z0 + height - 0.52 * (r / 1.5) - v * (0.1 + 0.07 * abs(math.sin(PI * u * 2)))
        b.sheet(gore, 6, 7, m[colours[i % 2]])
        b.sheet(fringe, 10, 1, m[colours[i % 2]])
        a = 2 * PI * i / n
        b.rod((x, y, z0 + height - 0.75), (x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62, z0 + height - 0.31 * (r / 1.5)), 0.007, m["oak"], segments=5)
    b.rod((x, y, z0), (x, y, z0 + height + 0.1), 0.024, m["oak"], segments=10)
    b.sphere((x, y, z0 + height + 0.12), (0.035, 0.035, 0.05), m["oak"], segments=12)


def cafe(coll, m):
    """3: a table for two under a parasol, coffee and an open book."""
    x, y = -7.9, -2.2
    b = Batch("Hbr_Cafe")
    b.lathe((x, y, 0), [(0.3, 0), (0.3, 0.05), (0.12, 0.1), (0.05, 0.16), (0.045, 0.66), (0.09, 0.7)], m["black"], segments=24)
    b.lathe((x, y, 0.7), [(0.0, 0), (0.46, 0), (0.48, 0.012), (0.48, 0.03), (0.002, 0.034)], m["edge"], segments=40)

    def cloth(u, v):
        a = 2 * PI * u
        k = min(v / 0.62, 1.0)
        over = max(0.0, v - 0.62) / 0.38
        r = 0.5 * k + over * (0.035 + 0.03 * math.sin(a * 9))
        return x + math.cos(a) * r, y + math.sin(a) * r, 0.742 - over * 0.24
    b.grid(cloth, 72, 12, m["gingham"], uv=lambda u, v: (math.cos(2 * PI * u) * v * 0.8, math.sin(2 * PI * u) * v * 0.8), tint=(1, 1, 1))
    # chairs: bentwood, one turned out as if someone just left
    for cx, cy, yaw in ((x - 0.82, y - 0.12, -PI / 2 + 0.1), (x + 0.85, y + 0.28, PI / 2 + 0.45)):
        f = frame((cx, cy, 0), yaw)  # seat faces +y
        b.lathe((0, 0, 0.44), [(0.19, 0), (0.205, 0.015), (0.2, 0.035), (0.0, 0.03)], m["wicker"], frame=f, segments=28)
        b.torus((0, 0, 0.455), 0.2, 0.018, m["timber"], frame=f, segments=32, ring=8)
        b.torus((0, 0, 0.2), 0.165, 0.01, m["timber"], frame=f, segments=28, ring=6)
        for s in (-1, 1):
            b.tube([(s * 0.13, 0.14, 0.45), (s * 0.15, 0.17, 0.2), (s * 0.17, 0.2, 0)], 0.015, m["timber"], frame=f, segments=8)
        b.tube([(-0.17, -0.21, 0), (-0.16, -0.17, 0.44), (-0.17, -0.22, 0.75), (-0.1, -0.25, 0.92), (0, -0.255, 0.95), (0.1, -0.25, 0.92), (0.17, -0.22, 0.75), (0.16, -0.17, 0.44), (0.17, -0.21, 0)], 0.016, m["timber"], frame=f, segments=8)
        b.tube([(-0.09, -0.17, 0.45), (-0.095, -0.21, 0.7), (0, -0.235, 0.84), (0.095, -0.21, 0.7), (0.09, -0.17, 0.45)], 0.011, m["timber"], frame=f, segments=8)
    t = 0.746
    for cx, cy, yaw in ((x - 0.24, y - 0.1, 0.4), (x + 0.25, y + 0.14, 2.6)):  # coffee cups
        b.lathe((cx, cy, t), [(0.03, 0), (0.07, 0.006), (0.075, 0.012), (0.03, 0.006), (0.001, 0.006)], m["white"], segments=24)
        b.lathe((cx, cy, t + 0.006), [(0.018, 0), (0.034, 0.02), (0.04, 0.05), (0.037, 0.05), (0.03, 0.02), (0.001, 0.01)], m["white"], segments=24)
        b.lathe((cx, cy, t + 0.045), [(0.0365, 0), (0.001, 0.0005)], m["tar"], segments=20)
        b.torus((cx + math.cos(yaw) * 0.046, cy + math.sin(yaw) * 0.046, t + 0.032), 0.013, 0.004, m["white"], rot=(PI / 2, 0, yaw), segments=16, ring=6)
        b.rod((cx + 0.045, cy - 0.04, t + 0.014), (cx - 0.04, cy - 0.055, t + 0.014), 0.004, m["steel"], segments=6)
    for s in (-1, 1):  # an open book
        b.grid(lambda u, v, s=s: (x + 0.02 + s * 0.13 * (u if s > 0 else 1 - u), y - 0.29 + 0.19 * v, t + 0.012 + 0.018 * math.sin(PI * (u if s > 0 else 1 - u)) ** 0.7), 8, 2, m["white"], tint=(1, 0.97, 0.88))
    b.box((x + 0.02, y - 0.195, t + 0.005), (0.28, 0.2, 0.008), m["blue"])
    b.lathe((x + 0.02, y + 0.3, t), [(0.045, 0), (0.05, 0.02), (0.045, 0.1), (0.028, 0.14), (0.028, 0.2), (0.032, 0.205), (0.025, 0.2), (0.025, 0.14), (0.001, 0.13)], m["turquoise"], segments=22)  # a jug with sprigs
    b.lathe((x, y, 0.05), [(0.26, 0), (0.26, 0.08), (0.04, 0.12)], m["edge"], segments=24)
    parasol(b, m, x, y, 0.1, 1.5, 2.45, ("red_cloth", "cream_cloth"))
    # the board outside
    f = frame((x - 1.55, y + 0.95, 0), 2.7)
    for s in (-1, 1):
        b.box((0, s * 0.17, 0.48), (0.56, 0.03, 0.98), m["oak"], rot=(s * 0.19, 0, 0), frame=f)
    b.decal((0, 0.187, 0.5), (0.48, 0.8), m["cafe_sign"], rot=(PI / 2 + 0.19 - 0.38, 0, PI), frame=f)
    b.build(coll, bevel=0.0)


def pot(b, m, f, net):
    """A lobster pot: a slatted base, four hoops and a net."""
    length, w, h = 0.78, 0.5, 0.4
    for i in range(5):
        b.box((0, -w / 2 + (i + 0.5) * w / 5, 0.02), (length, w / 5 - 0.03, 0.022), m["wood"], frame=f)
    for i in range(4):
        x = -length / 2 + 0.04 + i * (length - 0.08) / 3
        b.box((x, 0, 0.0), (0.05, w, 0.024), m["wood"], frame=f)
        b.tube([(x, math.cos(PI * k / 10) * w / 2 * 0.98, 0.03 + math.sin(PI * k / 10) ** 0.8 * h) for k in range(11)], 0.012, m["oak"], frame=f, segments=6)
    for k in (2, 5, 8):
        a = PI * k / 10
        b.rod((-length / 2, math.cos(a) * w / 2 * 0.98, 0.03 + math.sin(a) ** 0.8 * h), (length / 2, math.cos(a) * w / 2 * 0.98, 0.03 + math.sin(a) ** 0.8 * h), 0.011, m["oak"], frame=f, segments=6)

    def skin(t, a):
        return -length / 2 + 0.04 + (length - 0.08) * t, math.cos(a) * w / 2 * 0.955, 0.03 + max(0, math.sin(a)) ** 0.8 * h * 0.97
    for i in range(13):  # a diamond mesh
        for way in (-1, 1):
            pts = []
            for k in range(11):
                t = i / 9 - 0.2 + way * 0.32 * k / 10 + (0.0 if way > 0 else 0.0)
                if 0 <= t <= 1:
                    pts.append(skin(t, PI * k / 10))
            if len(pts) > 2:
                b.tube(pts, 0.0042, net, frame=f, segments=3, cap=False)
    for s in (-1, 1):  # ends, with a funnel
        b.torus((s * (length / 2 - 0.05), 0, 0.19), 0.085, 0.009, m["oak"], rot=(0, PI / 2, 0), frame=f, segments=18, ring=5)
        for k in range(9):
            a = PI * k / 8
            b.rod((s * (length / 2 - 0.04), math.cos(a) * w / 2, 0.03 + math.sin(a) ** 0.8 * h), (s * (length / 2 - 0.05), math.cos(a) * 0.085, 0.19 + (math.sin(a) - 0.3) * 0.085), 0.004, net, frame=f, segments=3)


def rope_coil(b, m, p, r=0.26, turns=5, mat="rope", thick=0.024):
    pts = []
    for i in range(turns * 18):
        a = i * 2 * PI / 18
        k = i / (turns * 18)
        pts.append((p[0] + math.cos(a) * r * (1 - 0.16 * math.sin(k * 9)), p[1] + math.sin(a) * r * (1 - 0.16 * math.sin(k * 9)), p[2] + thick + k * turns * thick * 1.5))
    pts += [(p[0] + r * 1.4, p[1] + r * 0.4, p[2] + thick), (p[0] + r * 2.4, p[1] - r * 0.1, p[2] + thick)]
    b.tube(pts, thick, m[mat], segments=6)


def lobster_pots(coll, m):
    """4: a wobbling stack of lobster pots, one of them occupied."""
    x, y = -5.6, -5.35
    b = Batch("Hbr_LobsterPots")
    rows = [(-0.88, 0, 0, 0.05), (0.0, 0.05, 0, -0.06), (0.86, -0.03, 0, 0.04), (-0.44, 0.02, 0.44, 0.1), (0.45, 0.0, 0.44, -0.08), (0.02, 0.02, 0.88, 0.16), (0.5, 0.78, 0, 1.2)]
    for i, (dx, dy, z, yaw) in enumerate(rows):
        pot(b, m, frame((x + dx, y + dy, z + 0.02), yaw), m["net" if i % 3 else "net_red"])
    lobster(b, frame((x + 0.5, y + 0.78, 0.055), 1.35), m, 1.25)
    rope_coil(b, m, (x - 0.72, y + 0.82, 0), 0.24)
    for i, (dx, dy, mat) in enumerate(((-1.25, 0.62, "cork"), (-1.02, 0.98, "red"), (-1.38, 0.95, "white"))):
        b.sphere((x + dx, y + dy, 0.13), (0.13, 0.13, 0.13), m[mat], segments=20)
        b.torus((x + dx, y + dy, 0.27), 0.028, 0.009, m["rope"], rot=(PI / 2, 0, i), segments=14, ring=5)
    b.build(coll)


def lemon_tree(coll, m, light, solid, scale):
    """5: a lemon tree in a painted jar."""
    x, y = -2.2, -2.1
    b = Batch("Hbr_LemonJar")
    b.lathe((x, y, 0), [(0.27, 0), (0.29, 0.04), (0.42, 0.3), (0.46, 0.5), (0.42, 0.68), (0.4, 0.72), (0.47, 0.76), (0.47, 0.83), (0.4, 0.84), (0.38, 0.75), (0.002, 0.74)], m["terracotta"], segments=44)
    b.lathe((x, y, 0.44), [(0.462, -0.09), (0.471, 0.0), (0.465, 0.1)], m["white"], segments=44, cap=False)
    for i in range(14):
        a = i * 2 * PI / 14
        b.sphere((x + math.cos(a) * 0.468, y + math.sin(a) * 0.468, 0.45), (0.012, 0.045, 0.055), m["blue"], rot=(0, 0, a), segments=10)
    b.lathe((x, y, 0.745), [(0.385, 0), (0.002, 0.03)], m["earth"], segments=28)
    trunk = [(x, y, 0.72), (x + 0.03, y, 1.05), (x - 0.02, y + 0.02, 1.4), (x + 0.02, y, 1.75)]
    b.tube(trunk, [0.055, 0.045, 0.042, 0.035], m["bark"], segments=10)
    f = Foliage("Hbr_LemonLeaves", seed=12)
    c = Vector((x, y, 2.25))
    leaf = (0.07, 0.2, 0.035)
    f.add("blob", c - Vector((0, 0, 0.0)), (0, 0, 1), 1.05, (0.025, 0.05, 0.012), sway=0, vary=0)
    fruit = []
    for i in range(9):
        a, e = i * 2.4, rng.uniform(-0.2, 1.0)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        b.tube([trunk[-1], c + d * 0.3, c + d * 0.6], [0.022, 0.014, 0.006], m["bark"], segments=6)
    for i in range(1500):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.1, 1))).normalized()
        lump = 0.74 + 0.1 * math.sin(d.x * 7 + d.y * 5) + 0.07 * math.sin(d.z * 9)
        p = c + Vector((d.x, d.y, d.z * 0.88)) * lump * rng.uniform(0.88, 1.03)
        f.shingle("leaf", p, d, rng.uniform(0.1, 0.17), leaf, sway=0.4)
    for i in range(27):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(-0.3, 0.7))).normalized()
        fruit.append((c + Vector((d.x, d.y, d.z * 0.88)) * 0.83, rng.uniform(0, 6)))
    for px, py in ((x + 0.75, y + 0.35), (x + 0.55, y - 0.5), (x + 0.9, y + 0.05)):
        fruit.append((Vector((px, py, 0.045)), rng.uniform(0, 6)))
    for p, a in fruit:
        up = 0 if p.z < 0.1 else PI / 2
        b.lathe(p, [(0.004, -0.078), (0.016, -0.066), (0.042, -0.04), (0.05, 0), (0.042, 0.04), (0.018, 0.063), (0.002, 0.066)], m["yellow"], rot=(PI / 2 - up + 0.2, 0, a), segments=14)
    b.build(coll)
    f.build(coll, light, solid, scale)


def net_rack(coll, m):
    """6: nets hung to dry on a rack, with cork floats."""
    x, y = 1.6, -5.4
    b = Batch("Hbr_NetRack")
    n = Batch("Hbr_Nets")
    half, top = 1.75, 2.15
    for s in (-1, 1):
        for t in (-1, 1):
            b.rod((x + s * half, y + t * 0.42, 0), (x + s * half, y - t * 0.05, top + 0.18), 0.04, m["timber"], segments=8)
        b.rod((x + s * half, y - 0.28, 0.75), (x + s * half, y + 0.28, 0.75), 0.026, m["timber"], segments=8)
    b.rod((x - half - 0.3, y, top), (x + half + 0.3, y, top), 0.045, m["timber"], segments=10)

    def drape(u, v, side, w0, w1, drop):
        xx = x + w0 + (w1 - w0) * u
        fold = 0.07 * math.sin(u * 19 + side) * v + 0.05 * math.sin(u * 7 + 2 * side)
        sag = 0.12 * math.sin(u * 11 + side * 2) ** 2
        return Vector((xx + 0.05 * math.sin(v * 6 + u * 9), y + side * (0.05 + 0.2 * v) + fold * 0.6, top + 0.045 - (drop - sag) * v))
    for side, w0, w1, drop, mat in ((1, -1.65, 0.15, 1.55, "net"), (1, 0.35, 1.6, 1.25, "net_red"), (-1, -1.4, 1.4, 1.1, "net")):
        nu = int((w1 - w0) / 0.085)
        nv = int(drop / 0.085)
        for i in range(-nv, nu + 1, 1):  # diamond mesh
            for way in (0, 1):
                pts = []
                for k in range(nv + 1):
                    u = (i + k) / nu if way == 0 else (i + nv - k) / nu
                    if 0 <= u <= 1:
                        pts.append(drape(u, k / nv, side, w0, w1, drop))
                if len(pts) > 2:
                    n.tube(pts, 0.005, m[mat], segments=3, cap=False)
        for v in (0.02, 1.0):
            n.tube([drape(i / 30, v, side, w0, w1, drop) for i in range(31)], 0.011, m["rope"], segments=5)
        for i in range(int((w1 - w0) / 0.2)):
            p = drape((i + 0.5) * 0.2 / (w1 - w0), 1.0, side, w0, w1, drop)
            n.lathe(p, [(0.02, -0.045), (0.042, -0.03), (0.042, 0.03), (0.02, 0.045)], m["cork"], rot=(0, PI / 2, rng.uniform(-0.3, 0.3)), segments=12)

    def heap(u, v):  # the rest in a pile
        a = 2 * PI * u
        r = 0.55 * v
        return x + 0.95 + math.cos(a) * r * 1.25, y + 0.95 + math.sin(a) * r, 0.3 * (1 - v ** 2.2) * (1 + 0.25 * math.sin(a * 5 + v * 8)) + 0.004
    n.grid(lambda u, v: heap(u, 1 - v), 40, 12, m["net_red"], tint=(0.75, 0.75, 0.75))
    for i in range(11):
        a, r = rng.uniform(0, 6.28), rng.uniform(0.1, 0.5)
        p = heap(a / (2 * PI), r / 0.55)
        n.lathe((p[0], p[1], p[2] + 0.03), [(0.02, -0.045), (0.042, -0.03), (0.042, 0.03), (0.02, 0.045)], m["cork"], rot=(PI / 2, rng.uniform(-0.4, 0.4), a), segments=12)
    for i in range(7):
        a = i * 0.9
        n.tube([(x + 0.95 + math.cos(a + k * 0.5) * (0.62 - 0.05 * i) * 1.2, y + 0.95 + math.sin(a + k * 0.5) * (0.5 - 0.04 * i), heap(((a + k * 0.5) / (2 * PI)) % 1, min(1, (0.62 - 0.05 * i) / 0.62))[2] + 0.02) for k in range(9)], 0.012, m["rope"], segments=5)
    b.build(coll)
    n.build(coll, nocollide=True)


def crane(coll, m):
    """7: the old treadwheel crane, a barrel on its hook."""
    x, y = 5.0, -2.35
    b = Batch("Hbr_Crane")
    b.lathe((x, y, 0), [(1.0, 0), (1.0, 0.28), (0.94, 0.33), (0.94, 0.4), (0.0, 0.4)], m["edge"], segments=12, smooth=False)
    post = 4.6
    b.box((x, y, 0.4 + post / 2), (0.34, 0.34, post), m["timber"])
    for a in range(4):
        d = Vector((math.cos(a * PI / 2 + PI / 4), math.sin(a * PI / 2 + PI / 4), 0))
        b.rod(Vector((x, y, 0.4)) + d * 0.85, Vector((x, y, 1.5)) + d * 0.12, 0.07, m["timber"], segments=8)
    # treadwheel on the town side, turning about the y axis
    wheel_r, wide = 1.3, 0.72
    c = Vector((x, y - 0.75, 1.95))
    for s in (-1, 1):
        yy = c.y + s * wide / 2
        for r, t in ((wheel_r, 0.1), (wheel_r - 0.52, 0.06)):
            for i in range(24):
                a0 = 2 * PI * i / 24
                b.box((c.x + math.cos(a0) * r, yy, c.z + math.sin(a0) * r), (t, 0.07, 2 * PI * r / 24 + 0.01), m["timber"], rot=(0, -a0, 0))
        for i in range(8):
            a0 = PI * i / 4 + 0.2
            b.rod((c.x, yy, c.z), (c.x + math.cos(a0) * wheel_r, yy, c.z + math.sin(a0) * wheel_r), 0.032, m["timber"], segments=6)
        b.cyl((c.x, yy, c.z), 0.15, 0.15, 0.1, m["iron"], rot=(PI / 2, 0, 0), segments=20)
    for i in range(36):
        a0 = 2 * PI * i / 36
        b.box((c.x + math.cos(a0) * (wheel_r - 0.03), c.y, c.z + math.sin(a0) * (wheel_r - 0.03)), (0.03, wide, 0.17), m["wood"], rot=(0, -a0, 0))
    b.rod((c.x, c.y - 0.55, c.z), (c.x, y + 0.5, c.z), 0.07, m["iron"], segments=14)
    b.rod((c.x, y + 0.18, c.z), (c.x, y + 0.44, c.z), 0.13, m["oak"], segments=18)
    for i in range(6):
        b.torus((c.x, y + 0.21 + i * 0.036, c.z), 0.14, 0.018, m["rope"], rot=(PI / 2, 0, 0), segments=22, ring=5)
    b.box((x, c.y - 0.52, c.z / 2 + 0.05), (0.2, 0.12, c.z - 0.1), m["timber"])  # the wheel's outer bearing
    # jib, out over the water
    root, tip = Vector((x, y - 0.1, 3.9)), Vector((x, y + 3.75, 6.15))
    d = (tip - root).normalized()
    side = Vector((1, 0, 0))
    for s in (-1, 1):
        b.rod(root + side * s * 0.16, tip + side * s * 0.09, 0.075, m["timber"], segments=8, top=0.055)
    for i in range(7):
        p = root + d * (0.4 + i * 0.6)
        b.box(p, (0.34, 0.06, 0.05), m["timber"])
    b.rod((x, y + 0.1, 2.75), root + d * 2.0, 0.065, m["timber"], segments=8)
    b.rod((x, y, 5.0), tip - d * 0.3, 0.018, m["rope"], segments=6)
    b.lathe((x, y, 5.0), [(0.26, 0), (0.24, 0.05), (0.02, 0.3)], m["roof"], rot=(0, 0, PI / 4), segments=4, smooth=False)
    b.cyl(tip, 0.16, 0.16, 0.07, m["iron"], rot=(0, PI / 2, 0), segments=22)
    b.rod((c.x + 0.0, y + 0.3, c.z + 0.14), tip + Vector((0, -0.1, 0.13)), 0.014, m["rope"], segments=6)
    hook = Vector((tip.x, tip.y + 0.16, 2.35))
    b.rod((tip.x, tip.y + 0.16, tip.z), hook, 0.014, m["rope"], segments=6)
    b.sphere(hook, (0.07, 0.05, 0.1), m["iron"], segments=12)
    b.torus(hook - Vector((0, 0, 0.17)), 0.075, 0.018, m["iron"], rot=(PI / 2, 0, 0), segments=20, ring=7)
    barrel = hook - Vector((0, 0, 0.95))
    b.lathe(barrel, [(0.24, -0.4), (0.3, -0.2), (0.32, 0), (0.3, 0.2), (0.24, 0.4), (0.23, 0.37), (0.0, 0.36)], m["oak"], segments=28)
    for z, r in ((-0.33, 0.268), (-0.16, 0.311), (0.16, 0.311), (0.33, 0.268)):
        b.lathe(barrel + Vector((0, 0, z)), [(r, -0.025), (r + 0.004, 0.025)], m["iron"], segments=28, cap=False)
    for s in (-1, 1):
        b.tube([hook - Vector((0, 0, 0.24)), barrel + Vector((s * 0.3, 0, 0.3)), barrel + Vector((s * 0.34, 0, 0)), barrel + Vector((s * 0.2, 0, -0.42)), barrel + Vector((0, 0, -0.43))], 0.014, m["rope"], segments=6)
    for k in range(4):  # sacks and a crate waiting
        b.sphere((x - 1.55 + 0.42 * (k % 2), y + 0.75 + 0.1 * k, 0.17 + 0.24 * (k // 2)), (0.3, 0.21, 0.17), m["cream_cloth"], rot=(0, 0, k * 0.8), segments=18, tint=(0.8, 0.68, 0.5))
    b.build(coll, bevel=0.008)


def rowing_boat(coll, m):
    """8: a rowing boat upside down on trestles, half painted."""
    x, y = 8.3, -5.15
    b = Batch("Hbr_RowingBoat")
    f = Matrix.Translation((x, y, 1.42)) @ Matrix.Rotation(PI + 0.06, 4, 'Z') @ Matrix.Rotation(PI, 4, 'X')
    boats.hull(b, f, 3.5, 1.35, 0.52, [m["red"], m["red"], m["red"], m["white"], m["white"], m["turquoise"]], m["wood"], m["oak"], m["oak"])
    for dx in (-0.95, 0.9):
        b.box((x + dx, y, 0.84), (0.1, 1.5, 0.09), m["wood"])
        for s in (-1, 1):
            for t in (-1, 1):
                b.rod((x + dx + t * 0.24, y + s * 0.6, 0), (x + dx + t * 0.02, y + s * 0.52, 0.82), 0.028, m["wood"], segments=7)
    b.lathe((x + 0.35, y + 1.05, 0), [(0.11, 0), (0.115, 0.2), (0.105, 0.2), (0.1, 0.16), (0.001, 0.16)], m["steel"], segments=24)  # paint pot and brush
    b.lathe((x + 0.35, y + 1.05, 0.162), [(0.1, 0), (0.001, 0.002)], m["turquoise"], segments=20)
    b.torus((x + 0.35, y + 1.05, 0.2), 0.11, 0.005, m["steel"], rot=(1.1, 0, 0), segments=24, ring=5)
    b.box((x + 0.66, y + 1.08, 0.02), (0.18, 0.045, 0.022), m["oak"], rot=(0, 0, 0.5))
    b.box((x + 0.77, y + 1.14, 0.02), (0.07, 0.055, 0.024), m["turquoise"], rot=(0, 0, 0.5))
    boats.oar(b, Matrix.Translation((x - 1.9, y - 1.1, 0.03)) @ Matrix.Rotation(-1.15, 4, 'Y'), 2.4, m["oak"], m["turquoise"])
    boats.oar(b, Matrix.Translation((x - 1.72, y - 1.12, 0.03)) @ Matrix.Rotation(-1.2, 4, 'Y'), 2.4, m["oak"], m["turquoise"])
    b.build(coll)


def dressing(coll, m):
    b = Batch("Hbr_QuayDressing")
    for x in (-14.2, -10.4, -5.0, 0.4, 3.0, 7.6):  # bollards
        b.lathe((x, -0.48, 0), [(0.2, 0), (0.2, 0.05), (0.125, 0.09), (0.115, 0.32), (0.19, 0.4), (0.19, 0.46), (0.1, 0.52), (0.001, 0.53)], m["black"], segments=24)
    for x, target in ((-10.4, (-10.6, 1.9)), (0.4, (0.2, 1.6))):  # mooring lines
        for i in range(3):
            b.torus((x, -0.48, 0.15 + i * 0.045), 0.145, 0.02, m["rope"], segments=22, ring=6)
        b.tube([(x, -0.33, 0.2), (x, 0.05, 0.06), ((x + target[0]) / 2, (target[1]) / 2 + 0.2, -0.62), (*target, -0.38)], 0.016, m["rope"], segments=6)
    for i in range(4):
        for x in (-15.0, 6.6):
            b.box((x, 0.03, -0.25 - i * 0.3), (0.42, 0.05, 0.035), m["iron"])
    rope_coil(b, m, (2.35, -0.95, 0), 0.25, 4)
    for x in (-9.55, 0.05, 10.95):  # wall lanterns between the houses
        z = 3.35
        b.tube([(x, FACADE + 0.02, z + 0.1), (x, FACADE + 0.35, z + 0.32), (x, FACADE + 0.6, z + 0.2)], 0.018, m["black"], segments=7)
        p = Vector((x, FACADE + 0.6, z - 0.22))
        b.lathe(p, [(0.05, 0), (0.09, 0.03), (0.13, 0.34), (0.19, 0.36), (0.03, 0.46), (0.02, 0.44)], m["lamp"], segments=6, smooth=False)
        b.lathe(p + Vector((0, 0, 0.35)), [(0.2, 0), (0.04, 0.13), (0.03, 0.18)], m["black"], segments=6, smooth=False)
        for k in range(6):
            a = k * PI / 3
            b.rod(p + Vector((math.cos(a) * 0.092, math.sin(a) * 0.092, 0.02)), p + Vector((math.cos(a) * 0.136, math.sin(a) * 0.136, 0.35)), 0.009, m["black"], segments=5)
        point_light(coll, f"Hbr_WallLamp_{x}", (x, FACADE + 0.75, z), 26, (1.0, 0.66, 0.34), radius=0.12)
    b.build(coll)
    for i, (x, y, h) in enumerate(((-3.55, -6.3, 0.42), (-9.9, -6.35, 0.36), (4.0, -6.3, 0.4), (11.0, -6.3, 0.46), (-0.3 + 0.75, -6.35, 0.38))):
        models.place(coll, f"Hbr_ClayPot_{i}", "planter_pot_clay", (x, y, 0), i * 1.3, height=h, tris=900)


def pot_plants(coll, light, solid, scale):
    f = Foliage("Hbr_Geraniums", seed=3)
    spots = [(-3.55, -6.3, 0.42), (-9.9, -6.35, 0.36), (4.0, -6.3, 0.4), (11.0, -6.3, 0.46), (0.45, -6.35, 0.38)]
    for x in (-12.45, -2.1 - 1.05, 8.4):  # boxes on the balconies
        spots += [(x + dx, FACADE + 0.75, 3.55) for dx in (-0.6, 0, 0.6)]
    for x, y, z in spots:
        for _ in range(120):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0.3, 0.8)))).normalized()
            p = Vector((x, y, z + 0.03)) + Vector((d.x, d.y, d.z * 1.1)) * 0.2 * rng.uniform(0.8, 1.15)
            red = rng.random() < 0.33 and d.z > 0.2
            f.shingle("blossom" if red else "leaf", p, d, 0.07 if red else 0.1, (0.7, 0.03, 0.03) if red else (0.06, 0.17, 0.035), sway=0.25)
    f.build(coll, light, solid, scale)


def build(coll, m):
    ground(coll, m)
    edges(coll)
    fish_stall(coll, m)
    cafe(coll, m)
    lobster_pots(coll, m)
    net_rack(coll, m)
    crane(coll, m)
    rowing_boat(coll, m)
    dressing(coll, m)
