"""The gate, the houses along the quay, and the hill town behind them."""
import math

from mathutils import Matrix, Vector, noise

from common import FACADE, PI, QUAY_X0, rng
from loci_build import Batch, Foliage, collider, point_light
from loci_build.batch import frame, smooth

GREEN, OLIVE, CYPRESS = (0.09, 0.16, 0.035), (0.17, 0.21, 0.1), (0.03, 0.07, 0.025)
MAGENTA, VINE = (0.62, 0.035, 0.2), (0.07, 0.17, 0.03)


def height(x, y):
    """The hill behind the town."""
    n = noise.fractal(Vector((x * 0.05, y * 0.05, 7.7)), 1.0, 2.0, 4)
    back = max(0.0, -13.0 - y)
    z = 0.52 * back ** 0.98 * (1 - 0.35 * smooth((back - 22) / 30)) + n * 2.6 * smooth(back / 9)
    side = smooth((x + 58) / 26) * (1 - smooth((x - 17) / 17))  # falls to the sea on both sides
    return -0.15 * side + (z + 3.2) * side - 3.2


def terrain(coll, m):
    b = Batch("Hbr_Hillside")
    x0, x1, y0, y1 = -72.0, 44.0, -74.0, -6.9

    def surface(u, v):
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
        return x, y, height(x, y)
    b.grid(surface, 92, 56, m["hill"], uv=lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v), tint=(1, 1, 1))
    b.build(coll, nocollide=True, recalc=False, far=True)


def window(b, m, x, y, z, w, h, shutter, balcony=False):
    """A window in a wall facing +y, shutters folded back."""
    b.box((x, y + 0.012, z), (w + 0.24, 0.05, h + 0.24), m["edge"])
    b.box((x, y + 0.03, z), (w, 0.05, h), m["pane"])
    for dx in (-w / 2, 0, w / 2):
        b.box((x + dx, y + 0.065, z), (0.05, 0.04, h), m["white"])
    for dz in (-h / 2, -h / 6, h / 6, h / 2):
        b.box((x, y + 0.063, z + dz), (w, 0.034, 0.04), m["white"])
    b.box((x, y + 0.09, z - h / 2 - 0.13), (w + 0.36, 0.2, 0.07), m["edge"])
    for s in (-1, 1):
        c = x + s * (w / 2 + w / 4 + 0.1)
        for dx in (-1, 1):
            b.box((c + dx * (w / 4 - 0.025), y + 0.075, z), (0.05, 0.04, h + 0.06), m[shutter])
        for dz in (-1, 0, 1):
            b.box((c, y + 0.075, z + dz * h / 2), (w / 2, 0.038, 0.06), m[shutter])
        k = int(h / 0.075)
        for i in range(k):
            b.box((c, y + 0.07, z - h / 2 + (i + 0.5) * h / k), (w / 2 - 0.08, 0.012, 0.075), m[shutter], rot=(0.6, 0, 0))
    if balcony:
        zb = z - h / 2 - 0.1
        b.box((x, y + 0.45, zb), (w + 1.5, 0.95, 0.1), m["edge"])
        for s in (-1, 1):
            b.box((x + s * (w / 2 + 0.35), y + 0.3, zb - 0.16), (0.12, 0.55, 0.22), m["edge"])
        half = w / 2 + 0.68
        for z1 in (0.12, 0.92):
            b.tube([(x - half, y + 0.02, zb + z1), (x - half, y + 0.88, zb + z1), (x + half, y + 0.88, zb + z1), (x + half, y + 0.02, zb + z1)], 0.016, m["black"], segments=6)
        n = int(2 * half / 0.13)
        for i in range(n + 1):
            xx = x - half + 2 * half * i / n
            b.rod((xx, y + 0.88, zb + 0.05), (xx, y + 0.88, zb + 0.92), 0.008, m["black"], segments=5)
        for s in (-1, 1):
            for i in range(1, 6):
                b.rod((x + s * half, y + i * 0.15, zb + 0.05), (x + s * half, y + i * 0.15, zb + 0.92), 0.008, m["black"], segments=5)


def door(b, m, x, y, z, w, h, mat):
    for s in (-1, 1):
        b.box((x + s * (w / 2 + 0.12), y + 0.04, z + h / 2), (0.24, 0.16, h), m["edge"])
    b.box((x, y + 0.05, z + h + 0.13), (w + 0.62, 0.2, 0.26), m["edge"])
    b.box((x, y + 0.02, z + h / 2), (w, 0.06, h), m[mat])
    for s in (-1, 1):
        for zz, hh in ((0.24, 0.32), (0.66, 0.38)):
            b.box((x + s * w / 4, y + 0.055, z + h * zz), (w / 2 - 0.16, 0.03, h * hh), m[mat])
        b.sphere((x + s * 0.08, y + 0.09, z + h * 0.47), (0.03, 0.03, 0.03), m["brass"], segments=10)
    b.box((x, y + 0.055, z + h / 2), (0.03, 0.03, h), m["dark"])
    b.box((x, y + 0.24, z + 0.06), (w + 0.5, 0.5, 0.12), m["edge"])


def roof(b, m, x0, x1, y0, y1, z, rise):
    """A gable with its ridge along x, tiles and a row of tile ends at the eaves."""
    mid, over = (y0 + y1) / 2, 0.42
    for s, edge in ((1, y1 + over), (-1, y0 - over)):
        drop = rise * over / abs(y1 - mid)

        def slope(u, v, s=s, edge=edge, drop=drop):
            uu = u if s < 0 else 1 - u
            return x0 - 0.15 + (x1 - x0 + 0.3) * uu, edge + (mid - edge) * v, z - drop + (rise + drop) * v
        b.grid(slope, 6, 5, m["roof"], uv=lambda u, v: (u * (x1 - x0), v * 3.4), tint=(1, 1, 1), keep=True)
    slant = math.atan2(rise, y1 - mid)
    eave = z - rise * over / (y1 - mid)
    b.box(((x0 + x1) / 2, y1 + over / 2, eave + 0.02), (x1 - x0 + 0.26, over + 0.1, 0.07), m["timber"], rot=(-slant, 0, 0))
    for i in range(int((x1 - x0 + 0.3) / 0.2)):  # tile ends
        xx = x0 - 0.05 + i * 0.2
        b.cyl((xx, y1 + over - 0.05, eave + 0.07), 0.085, 0.075, 0.4, m["tile"], rot=(PI / 2 - slant, 0, 0), segments=10)
        b.cyl((xx, mid, z + rise + 0.03), 0.1, 0.1, 0.24, m["tile"], rot=(0, PI / 2, 0), segments=10)
    for x in (x0 + 0.01, x1 - 0.01):  # gable walls
        out = -1 if x < (x0 + x1) / 2 else 1
        tri = [(x, y0, z - 0.02), (x, y1, z - 0.02), (x, mid, z + rise - 0.03)]
        b._add(tri, [(0, 1, 2) if out > 0 else (2, 1, 0)], Matrix.Identity(4), m["plaster_white"], False)


def chimney(b, m, x, y, z, h=1.1):
    b.box((x, y, z + h / 2), (0.5, 0.5, h), m["plaster_white"])
    b.box((x, y, z + h + 0.04), (0.64, 0.64, 0.08), m["edge"])
    for s in (-1, 1):
        b.box((x + s * 0.18, y, z + h + 0.2), (0.12, 0.46, 0.26), m["tile"])
    b.box((x, y, z + h + 0.36), (0.6, 0.6, 0.06), m["tile"])


# x from, x to, height, wall, shutters, door, door x, balconies on the first floor
ROW = [
    (-15.3, -9.6, 6.4, "plaster_ochre", "shutter_green", None, None, True),
    (-9.5, -4.3, 7.6, "plaster_white", "shutter_blue", "door_blue", -8.2, False),
    (-4.2, 0.0, 5.9, "plaster_rose", "shutter_green", "door_green", -0.9, True),
    (0.1, 5.8, 7.0, "plaster_blue", "shutter_brown", "door_blue", 4.7, False),
    (5.9, 10.9, 6.1, "plaster_lemon", "shutter_green", "door_green", 10.0, True),
    (11.0, 15.4, 7.4, "plaster_terra", "shutter_blue", None, None, False),
]


def window_xs(x0, x1):
    count = 3 if x1 - x0 > 5.4 else 2
    return [x0 + (x1 - x0) * (k + 0.5) / count for k in range(count)]


def balcony_x(x0, x1):
    """The middle window of three, the first of two."""
    return window_xs(x0, x1)[-2]


def balconies():
    """Where the row's balconies are, for what stands on them."""
    return [balcony_x(x0, x1) for x0, x1, *_, balcony in ROW if balcony]


def houses(coll, m):
    for i, (x0, x1, h, wall, shutter, d, dx, balcony) in enumerate(ROW):
        b = Batch(f"Hbr_House_{i}")
        y0, y1 = FACADE - 6.2, FACADE
        w, mid = x1 - x0, (x0 + x1) / 2
        b.box((mid, (y0 + y1) / 2, h / 2 - 0.5), (w, y1 - y0, h + 1.0), m[wall], tint=(1, 1, 1))
        b.box((mid, y1 + 0.03, 0.3), (w, 0.12, 0.7), m["wall"], tint=(1, 1, 1))
        for x in (x0 + 0.14, x1 - 0.14):  # quoins
            for k in range(int(h / 0.42)):
                b.box((x + (0.05 if k % 2 else 0) * (1 if x < mid else -1), y1 + 0.02, 0.86 + k * 0.42), (0.3 + 0.1 * (k % 2), 0.1, 0.38), m["edge"])
        b.box((mid, y1 + 0.05, h - 0.12), (w, 0.16, 0.18), m["edge"])
        b.box((mid, y1 + 0.03, 3.1), (w, 0.09, 0.12), m["edge"])
        for x in window_xs(x0, x1):
            window(b, m, x, y1, 4.35, 0.9, 1.5 if h > 6 else 1.3, shutter, balcony=balcony and x == balcony_x(x0, x1))
            if h > 7.3:
                window(b, m, x, y1, 6.3, 0.75, 0.95, shutter)
            if d and abs(x - dx) > 1.5 and i != 3:
                window(b, m, x, y1, 1.75, 0.85, 1.25, shutter)
        if d:
            door(b, m, dx, y1, 0, 1.15, 2.2, d)
        roof(b, m, x0, x1, y0, y1, h, 1.5)
        chimney(b, m, x0 + w * 0.3, y0 + 2.2, h + 0.7)
        b.build(coll)


def washing(coll, m):
    """A line of washing between two houses, high above the quay."""
    b = Batch("Hbr_Washing")
    y, z = FACADE + 0.7, 5.35
    x0, x1 = -4.2, 1.6
    line = [(x0 + (x1 - x0) * i / 12, y, z - 0.22 * math.sin(PI * i / 12)) for i in range(13)]
    b.tube(line, 0.007, m["rope"], segments=5)
    for x in (x0, x1):
        b.rod((x, FACADE, z), (x, y + 0.05, z), 0.02, m["black"], segments=6)
    for x, w, h, mat in ((-3.6, 0.7, 0.85, "white"), (-2.7, 0.55, 0.6, "red_cloth"), (-1.95, 0.8, 1.0, "cream_cloth"), (-0.9, 0.45, 0.65, "blue_cloth"), (-0.2, 0.9, 0.95, "white"), (0.9, 0.5, 0.6, "yellow")):
        top = z - 0.22 * math.sin(PI * (x + w / 2 - x0) / (x1 - x0))
        b.sheet(lambda u, v, x=x, w=w, h=h, top=top: (x + w * u, y + 0.05 * math.sin(u * 9 + x * 3) * v + 0.1 * v, top - h * v), 12, 8, m[mat])
    b.build(coll, nocollide=True)


def gate(coll, m):
    """1: the old sea gate, an arch in the town wall, the way back."""
    b = Batch("Hbr_Gate")
    walls = Batch("Hbr_GateWalls", courses=True)
    x, cy, r, spring = QUAY_X0 + 0.7, -3.3, 1.45, 1.75
    thick, top = 1.4, 5.6
    y0, y1 = FACADE - 2.0, 0.6
    n = 20
    f = Matrix(((0, 0, 1, x), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # local (y, z, depth)
    pts, faces = [], []
    for i in range(n):
        a0, a1 = PI * i / n, PI * (i + 1) / n
        inner = [(cy + math.cos(a) * r, spring + math.sin(a) * r) for a in (a0, a1)]
        k = [min(2.2 / max(1e-6, abs(math.cos(a))), (top - spring) / max(1e-6, math.sin(a))) for a in (a0, a1)]
        outer = [(cy + math.cos(a) * q, spring + math.sin(a) * q) for a, q in zip((a0, a1), k)]
        k = len(pts)
        pts += [(*p, d) for d in (thick / 2, -thick / 2) for p in (inner[0], outer[0], outer[1], inner[1])]
        faces += [(k, k + 1, k + 2, k + 3), (k + 7, k + 6, k + 5, k + 4), (k, k + 3, k + 7, k + 4)]
        am = (a0 + a1) / 2
        b.box((x + thick / 2 + 0.04, cy + math.cos(am) * (r + 0.2), spring + math.sin(am) * (r + 0.2)), (0.14, PI * (r + 0.2) / n - 0.012, 0.44), m["edge"], rot=(am - PI / 2, 0, 0))
    walls._add(pts, faces, f, m["wall"], False, tint=(1, 1, 1), keep=True)
    for a, c in ((y0, cy - r), (cy + r, y1)):
        walls.box((x, (a + c) / 2, spring / 2 - 1.0), (thick, c - a, spring + 2.0), m["wall"], tint=(1, 1, 1))
    for a, c in ((y0, cy - 2.2), (cy + 2.2, y1)):
        walls.box((x, (a + c) / 2, (spring + top) / 2), (thick, c - a, top - spring), m["wall"], tint=(1, 1, 1))
    for s in (-1, 1):
        for k in range(4):
            b.box((x + thick / 2 + 0.03, cy + s * (r + 0.2 + 0.04 * (k % 2)), 0.22 + k * 0.44), (0.14, 0.4 + 0.08 * (k % 2), 0.42), m["edge"])
    b.box((x, (y0 + y1) / 2, top + 0.08), (thick + 0.3, y1 - y0 + 0.2, 0.16), m["edge"])
    k = int((y1 - y0) / 0.95)
    for i in range(k):  # merlons
        b.box((x + 0.35, y0 + 0.5 + i * 0.95, top + 0.5), (0.55, 0.56, 0.7), m["wall"])
        b.box((x + 0.35, y0 + 0.5 + i * 0.95, top + 0.88), (0.65, 0.66, 0.08), m["edge"])
    # a relief above the arch: an anchor on a shield
    fx = x + thick / 2 + 0.05
    b.prism([(-0.42, 0.5), (-0.42, -0.1), (0, -0.55), (0.42, -0.1), (0.42, 0.5)], 0.12, m["edge"], center=(fx, cy, 4.35), rot=(PI / 2, 0, PI / 2))
    b.rod((fx + 0.09, cy, 4.05), (fx + 0.09, cy, 4.68), 0.03, m["verdigris"], segments=8)
    b.torus((fx + 0.09, cy, 4.17), 0.2, 0.032, m["verdigris"], rot=(PI / 2, PI, PI / 2), segments=24, ring=8, arc=0.5)
    b.rod((fx + 0.09, cy - 0.14, 4.58), (fx + 0.09, cy + 0.14, 4.58), 0.025, m["verdigris"], segments=8)
    b.torus((fx + 0.09, cy, 4.74), 0.055, 0.02, m["verdigris"], rot=(0, PI / 2, 0), segments=18, ring=6)
    # the passage beyond: dim, with a lit end
    b.box((x - 2.6, cy, -0.06), (4.4, 3.4, 0.12), m["paving"])
    for s in (-1, 1):
        b.box((x - 2.6, cy + s * (r + 0.2), 1.6), (3.9, 0.4, 3.4), m["wall"], tint=(0.8, 0.8, 0.8))
    b.box((x - 2.6, cy, 3.4), (3.9, 3.4, 0.3), m["wall"], tint=(0.7, 0.7, 0.7))
    b.box((x - 4.5, cy, 1.6), (0.1, 3.2, 3.6), m["dark"])
    # a ship's lamp under the vault lights the way in
    b.rod((x - 1.7, cy, 3.25), (x - 1.7, cy, 2.85), 0.012, m["black"], segments=6)
    b.lathe((x - 1.7, cy, 2.5), [(0.1, 0), (0.12, 0.03), (0.09, 0.05)], m["black"], segments=16)
    b.lathe((x - 1.7, cy, 2.55), [(0.08, 0), (0.1, 0.1), (0.07, 0.22), (0, 0.24)], m["lamp"], segments=16)
    b.lathe((x - 1.7, cy, 2.77), [(0.13, 0), (0.05, 0.09), (0, 0.1)], m["black"], segments=16)
    point_light(coll, "Hbr_GateLamp", (x - 1.7, cy, 2.3), 75, (1.0, 0.66, 0.34), radius=0.2)
    for s in (-1, 1):  # open doors
        b.box((x + 0.05, cy + s * (r - 0.07), 1.35), (1.2, 0.09, 2.7), m["door_blue"])
        for z in (0.5, 2.0):
            b.box((x + 0.05, cy + s * (r - 0.125), z), (1.1, 0.02, 0.09), m["black"])
    walls.build(coll)
    b.build(coll, bevel=0.012)
    collider(coll, "Hbr_GateEnd", (x - 1.0, cy, 1.5), (0.1, 3.2, 3.2))


def far_house(b, m, x, y, yaw, w, d, h, wall, shutter):
    z = min(height(x + dx, y + dy) for dx in (-w / 2, w / 2) for dy in (-d / 2, d / 2)) - 0.4
    top = max(height(x, y), z + 0.4) + h
    f = frame((x, y, 0), yaw)
    b.box((0, 0, (z + top) / 2), (w, d, top - z), m[wall], frame=f, tint=(1, 1, 1))
    for row in range(max(1, int(h / 2.7))):
        for k in range(max(1, int(w / 2.0))):
            xx = -w / 2 + w * (k + 0.5) / max(1, int(w / 2.0))
            zz = top - 1.5 - row * 2.6
            b.box((xx, d / 2 + 0.01, zz), (0.8, 0.05, 1.25), m["pane"], frame=f)
            for s in (-1, 1):
                b.box((xx + s * 0.62, d / 2 + 0.03, zz), (0.4, 0.06, 1.3), m[shutter], frame=f)
    rise = 1.1
    for s in (-1, 1):
        def slope(u, v, s=s):
            uu = u if s < 0 else 1 - u
            return (uu - 0.5) * (w + 0.4), s * (d / 2 + 0.3) * (1 - v), top - 0.1 + (rise + 0.1) * v
        b.grid(slope, 1, 1, m["roof"], frame=f, uv=lambda u, v: (u * w, v * d / 2), tint=(1, 1, 1), keep=True)
    for s in (-1, 1):
        tri = [(s * w / 2, -d / 2, top - 0.05), (s * w / 2, d / 2, top - 0.05), (s * w / 2, 0, top + rise - 0.05)]
        b._add(tri, [(0, 1, 2) if s > 0 else (2, 1, 0)], f, m[wall], False)


def hill_town(coll, m):
    b = Batch("Hbr_HillTown")
    walls = ["plaster_white", "plaster_ochre", "plaster_rose", "plaster_lemon", "plaster_terra", "plaster_white", "plaster_blue"]
    shutters = ["shutter_green", "shutter_blue", "shutter_brown"]
    placed = []
    for row, y in enumerate((-17.5, -23.0, -29.0, -35.5, -42.5)):
        x = -44.0 + rng.uniform(0, 3)
        while x < 13 - row * 1.5:
            w = rng.uniform(4.0, 6.6)
            if not (row in (1, 2) and -12 < x < -3):  # room for the church
                yy = y + rng.uniform(-1.2, 1.2)
                far_house(b, m, x + w / 2, yy, rng.uniform(-0.12, 0.12), w, rng.uniform(4.2, 5.4), rng.uniform(3.6, 6.8), rng.choice(walls), rng.choice(shutters))
                placed.append((x + w / 2, yy))
            x += w + rng.uniform(0.2, 1.8)
    # the church: a nave, a tiled dome and a bell tower
    cx, cy = -7.5, -26.0
    z = height(cx, cy)
    b.box((cx, cy, z + 2.6), (7.0, 9.0, 7.4), m["plaster_white"], tint=(1, 1, 1))
    b.lathe((cx, cy, z + 6.2), [(2.9, 0), (2.9, 1.5), (3.1, 1.55), (3.1, 1.8)], m["plaster_lemon"], segments=8, smooth=False)
    b.lathe((cx, cy, z + 8.0), [(2.85, 0), (2.7, 0.9), (2.2, 1.8), (1.4, 2.5), (0.45, 2.9), (0.4, 3.0), (0.4, 3.7), (0.5, 3.75), (0.02, 4.4)], m["verdigris"], segments=32)
    b.rod((cx, cy, z + 12.3), (cx, cy, z + 13.2), 0.05, m["brass"], segments=6)
    b.box((cx, cy, z + 12.95), (0.5, 0.07, 0.07), m["brass"])
    tx, ty = cx + 5.0, cy + 2.6
    b.box((tx, ty, z + 5.0), (2.5, 2.5, 13.0), m["plaster_ochre"], tint=(1, 1, 1))
    for k in (4.5, 8.0, 11.5):
        b.box((tx, ty, z + k), (2.8, 2.8, 0.22), m["edge"])
    for sx, sy in ((0, 1), (1, 0), (-1, 0)):
        b.box((tx + sx * 1.24, ty + sy * 1.24, z + 9.9), (0.9 if sy else 0.06, 0.9 if sx else 0.06, 1.9), m["dark"])
    b.lathe((tx, ty, z + 11.6), [(1.75, 0), (0.02, 2.4)], m["roof"], rot=(0, 0, PI / 4), segments=4, smooth=False)
    b.disc((tx, ty + 1.27, z + 6.4), 0.62, m["white"], rot=(PI / 2, 0, PI))
    b.build(coll, nocollide=True)
    return placed


def cypress(f, x, y, z, h):
    r = h * 0.12
    for _ in range(int(80 * h)):
        t = rng.random() ** 0.8
        a = rng.uniform(0, 2 * PI)
        k = r * math.sin(PI * min(1, t * 0.92 + 0.12)) ** 0.7
        out = Vector((math.cos(a), math.sin(a), 0.25))
        f.shingle("far", (x + math.cos(a) * k, y + math.sin(a) * k, z + 0.3 + t * h), out, 0.4, CYPRESS, sway=0.3 * t)


def crown(f, x, y, z, r, colour, leaves, size, shape="far", squash=0.75):
    f.add("blob", (x, y, z), (0, 0, 1), r * 1.55, [c * 0.35 for c in colour], sway=0, vary=0)
    for _ in range(leaves):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.15, 0.9))).normalized()
        k = r * (0.86 + 0.24 * noise.noise(d * 2.1 + Vector((x, y, z))))
        f.shingle(shape, (x + d.x * k, y + d.y * k, z + d.z * k * squash), d, size * rng.uniform(0.7, 1.25), colour, sway=0.35)


def plant(coll, m, light, solid, houses_at, scale):
    f = Foliage("Hbr_HillTrees", seed=8)
    b = Batch("Hbr_HillTrunks")
    made = 0
    while made < 120:
        x, y = rng.uniform(-52, 24), rng.uniform(-58, -15.5)
        if height(x, y) < 0.5 or any(abs(x - p) < 4.0 and abs(y - q) < 3.4 for p, q in houses_at) or (abs(x + 6) < 7 and abs(y + 25) < 7):
            continue
        z = height(x, y)
        if rng.random() < 0.4:
            cypress(f, x, y, z, rng.uniform(4.5, 8.0))
        else:
            r = rng.uniform(1.1, 2.0)
            crown(f, x, y, z + r * 1.05, r, OLIVE if rng.random() < 0.5 else GREEN, 230, 0.5)
            b.rod((x, y, z - 0.3), (x, y, z + r), 0.12, m["bark"], segments=6)
        made += 1
    b.build(coll, nocollide=True)
    f.build(coll, light, None, scale)
    # bougainvillea climbing the rose house and over the gate
    f = Foliage("Hbr_Bougainvillea", seed=5)
    for x0, z0, spread, rise, n in ((-4.35, 0.2, 1.15, 5.2, 2100), (5.85, 0.2, 0.9, 4.6, 1500)):
        for _ in range(n):
            t = rng.random() ** 0.75
            x = x0 + rng.gauss(0, 0.16 + spread * t * t * 0.7)
            z = z0 + rise * t + 0.3 * math.sin(x * 3)
            y = FACADE + 0.12 + rng.uniform(0, 0.28) * (0.4 + t) * (0.75 + 0.5 * noise.noise(Vector((x * 1.6, z * 1.6, 2))))
            out = Vector((rng.uniform(-0.4, 0.4), 1, rng.uniform(-0.1, 0.6)))
            bloom = noise.noise(Vector((x * 1.3, z * 1.3, 9))) + 0.9 * t > 0.25 and rng.random() < 0.72
            f.shingle("blossom" if bloom else "leaf", (x, y, z), out, 0.1 if bloom else 0.12, MAGENTA if bloom else VINE, sway=0.3 * t)
    f.build(coll, light, solid, scale)


def build(coll, m):
    terrain(coll, m)
    houses(coll, m)
    washing(coll, m)
    gate(coll, m)
    return hill_town(coll, m)
