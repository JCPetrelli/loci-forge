"""The hall itself: floor, walls, windows, columns, roof with its hole, the
great bookcase and what fell from above."""
import math

from mathutils import Matrix, Vector

from common import BEAMS, BINDINGS, HEAD, HOLE, PI, SILL, TOP, WINDOWS, X0, X1, Y0, Y1, rng
from loci_build import Batch, collider
from loci_build.batch import frame
from parts import closed_book, open_book, shelf_of_books

COLUMNS = [(sx * 5.5, y) for sx in (-1, 1) for y in BEAMS]


def shell(coll, m):
    b = Batch("Arc_Shell")
    b.box((0, -1.5, -0.1), (18.4, 15.4, 0.2), m["floor"], tint=(1, 1, 1))
    t = 0.5
    # right and back wall; front wall round the entrance; left wall round the windows
    b.box((X1 + t / 2, -1.5, TOP / 2), (t, 15, TOP), m["plaster"], tint=(1, 1, 1))
    b.box((0, Y1 + t / 2, TOP / 2), (18, t, TOP), m["plaster"], tint=(1, 1, 1))
    for s in (-1, 1):
        b.box((s * 5.15, Y0 - t / 2, TOP / 2), (7.7, t, TOP), m["plaster"], tint=(1, 1, 1))
    b.box((0, Y0 - t / 2, 6.3), (2.6, t, 5.4), m["plaster"], tint=(1, 1, 1))
    ys = [Y0] + [y for w in WINDOWS for y in w] + [Y1]
    for a, c in zip(ys[::2], ys[1::2]):
        b.box((X0 - t / 2, (a + c) / 2, TOP / 2), (t, c - a, TOP), m["plaster"], tint=(1, 1, 1))
    for a, c in WINDOWS:
        b.box((X0 - t / 2, (a + c) / 2, SILL / 2), (t, c - a, SILL), m["plaster"], tint=(1, 1, 1))
        b.box((X0 - t / 2, (a + c) / 2, (HEAD + TOP) / 2), (t, c - a, TOP - HEAD), m["plaster"], tint=(1, 1, 1))
    b.box((0, Y0 - 0.32, 1.8), (2.6, 0.1, 3.7), m["dark"])  # behind the doors: no daylight through the gap
    b.box((0, Y0 - 0.2, -0.05), (2.6, 0.4, 0.1), m["dark"])
    b.build(coll)

    # wainscot, chair rail and cornice
    b = Batch("Arc_Panelling")
    runs = [((X0, Y0), (X0, Y1)), ((X1, Y1), (X1, Y0)), ((-1.6, Y0), (X0, Y0)), ((X1, Y0), (1.6, Y0)),
            ((X0, Y1), (-3.1, Y1)), ((3.6, Y1), (X1, Y1))]
    for p, q in runs:
        p, q = Vector((*p, 0)), Vector((*q, 0))
        length = (q - p).length
        d = (q - p) / length
        inward = Vector((d.y, -d.x, 0))  # room side
        f = Matrix((d, -inward, (0, 0, 1))).transposed().to_4x4()
        f.translation = p
        mid = length / 2
        b.box((mid, -0.02, 0.13), (length, 0.05, 0.26), m["dark"], frame=f)
        b.box((mid, -0.012, 0.7), (length, 0.03, 0.95), m["dark"], frame=f)
        b.box((mid, -0.04, 1.2), (length, 0.09, 0.05), m["dark"], frame=f)
        b.box((mid, -0.028, 1.13), (length, 0.055, 0.08), m["dark"], frame=f)
        n = max(1, round(length / 0.95))
        for i in range(n):
            c = length * (i + 0.5) / n
            w = length / n - 0.22
            for s in (-1, 1):
                b.box((c + s * w / 2, -0.034, 0.68), (0.035, 0.02, 0.72), m["dark"], frame=f)
                b.box((c, -0.034, 0.68 + s * 0.36), (w, 0.02, 0.035), m["dark"], frame=f)
    for (cx, cy, sx, sy) in ((X0, -1.5, 1, 15), (X1, -1.5, 1, 15), (0, Y0, 18, 1), (0, Y1, 18, 1)):
        for z, out, h in ((8.28, 0.1, 0.24), (8.16, 0.06, 0.05), (8.05, 0.035, 0.1)):
            b.box((cx, cy, z), (2 * out if sx == 1 else sx, 2 * out if sy == 1 else sy, h), m["trim"])
    for x in (X0, X1):
        for y in (Y0, Y1):
            s, q = math.copysign(1, x), 1 if y == Y1 else -1
            b.box((x + s * 0.262, y + q * 0.262, TOP / 2), (0.5, 0.5, TOP + 0.4), m["dark"])  # keeps daylight out of the joint
    b.build(coll, bevel=0.006)


def windows(coll, m, live, sun):
    b = Batch("Arc_Windows")
    g = Batch("Arc_WindowPanes")
    cols, rows = 4, 7
    broken = {(0, 2, 5), (0, 0, 2), (1, 3, 6), (1, 1, 1), (2, 2, 4), (2, 0, 6), (2, 3, 0)}
    for k, (a, c) in enumerate(WINDOWS):
        ym, w, h = (a + c) / 2, c - a, HEAD - SILL
        x = X0 - 0.2
        for s in (-1, 1):
            b.box((x, ym + s * (w / 2 - 0.05), (SILL + HEAD) / 2), (0.14, 0.1, h), m["dark"])
            b.box((x, ym, (SILL + HEAD) / 2 + s * (h / 2 - 0.05)), (0.14, w, 0.1), m["dark"])
            # architrave on the wall
            b.box((X0 + 0.02, ym + s * (w / 2 + 0.09), (SILL + HEAD) / 2 + 0.05), (0.07, 0.18, h + 0.28), m["trim"])
        b.box((X0 + 0.03, ym, HEAD + 0.12), (0.1, w + 0.5, 0.2), m["trim"])
        b.box((X0 + 0.05, ym, HEAD + 0.25), (0.16, w + 0.62, 0.07), m["trim"])
        b.box((X0 + 0.02, ym, SILL - 0.03), (0.32, w + 0.44, 0.07), m["stone"])
        pw, ph = (w - 0.2) / cols, (h - 0.2) / rows
        for i in range(1, cols):
            b.box((x, a + 0.1 + pw * i, (SILL + HEAD) / 2), (0.05, 0.028 if i != 2 else 0.07, h - 0.1), m["dark"])
        for j in range(1, rows):
            b.box((x, ym, SILL + 0.1 + ph * j), (0.05, w - 0.1, 0.028 if j != 5 else 0.07), m["dark"])
        for i in range(cols):
            for j in range(rows):
                yc, zc = a + 0.1 + pw * (i + 0.5), SILL + 0.1 + ph * (j + 0.5)
                if (k, i, j) in broken:  # shards left in the putty
                    for _ in range(3):
                        s = rng.choice((-1, 1))
                        e = rng.uniform(0.3, 0.8)
                        tri = [(s * pw / 2, -ph / 2), (s * pw / 2, -ph / 2 + ph * e), (s * pw / 2 - s * pw * rng.uniform(0.2, 0.5), -ph / 2)]
                        g.prism(tri, 0.003, m["pane"], center=(x, yc, zc), rot=(PI / 2, 0, PI / 2))
                    continue
                g.box((x, yc, zc), (0.004, pw - 0.02, ph - 0.02), m["pane"])
        # light through the window, seen in the dusty air
        z0, z1 = SILL + 0.1, HEAD - 0.1
        live["shafts"].append({"corners": [[X0, a + 0.1, z0], [X0, c - 0.1, z0], [X0, c - 0.1, z1], [X0, a + 0.1, z1]],
                               "along": list(-sun * 12.5), "colour": [1.0, 0.75, 0.46], "strength": 0.34})
        # a faded curtain drawn to each side
        for s in (-1, 1):
            edge = ym + s * (w / 2 + 0.2)

            def cloth(u, v, s=s, edge=edge):
                pinch = 0.55 + 0.45 * abs(v - 0.32) ** 0.6 * 1.4
                along = u * 0.36 * pinch
                return (X0 + 0.16 + 0.055 * math.sin(u * 22 + v * 1.5) * (0.6 + 0.4 * v), edge - s * (along - 0.1), 0.12 + (HEAD + 0.25) * v)
            b.grid(cloth, 44, 10, m["curtain"], tint=(1, 1, 1))
        b.rod((X0 + 0.17, ym - w / 2 - 0.6, HEAD + 0.42), (X0 + 0.17, ym + w / 2 + 0.6, HEAD + 0.42), 0.024, m["old_brass"], segments=10)
        for s in (-1, 1):
            b.sphere((X0 + 0.17, ym + s * (w / 2 + 0.63), HEAD + 0.42), (0.05, 0.05, 0.05), m["old_brass"], segments=14)
    b.build(coll, bevel=0.005, recalc=False)
    g.build(coll, nocollide=True)


def columns(coll, m):
    b = Batch("Arc_Columns")
    for x, y in COLUMNS:
        b.box((x, y, 0.12), (0.72, 0.72, 0.24), m["stone"])
        b.lathe((x, y, 0.24), [(0.35, 0), (0.36, 0.04), (0.35, 0.09), (0.31, 0.11), (0.3, 0.15), (0.32, 0.19), (0.32, 0.22), (0.28, 0.25)], m["stone"],
                segments=40)
        shaft = [(0.275 - 0.035 * (k / 8) ** 1.6, 0.46 + 7.1 * k / 8) for k in range(9)]
        b.lathe((x, y, 0), shaft, m["stone"], segments=80, cap=False)
        b.lathe((x, y, 7.56), [(0.25, 0), (0.27, 0.03), (0.25, 0.06), (0.26, 0.2), (0.31, 0.38), (0.4, 0.5), (0.4, 0.52)], m["stone"], segments=40)
        for ring, (n, r, z, s) in enumerate(((10, 0.27, 7.66, 0.13), (10, 0.31, 7.84, 0.12))):  # leaves of the capital
            for i in range(n):
                a = (i + 0.5 * ring) * 2 * PI / n
                f = frame((x, y, z), a)
                b.tube([(r - 0.03, 0, 0), (r + 0.015, 0, s * 0.8), (r + 0.075, 0, s * 1.25), (r + 0.1, 0, s * 1.05)], [0.05, 0.05, 0.034, 0.016], m["stone"],
                       frame=f, segments=7)
        b.box((x, y, 8.2), (0.84, 0.84, 0.12), m["stone"])
        b.box((x, y, 8.32), (0.74, 0.74, 0.16), m["stone"])
    b.build(coll, bevel=0.01)


def roof(coll, m):
    hx0, hy0, hx1, hy1 = HOLE
    b = Batch("Arc_Ceiling")
    # boards running across, cut back raggedly round the hole
    y = Y0
    while y < Y1:
        w = 0.3
        c = y + w / 2
        if hy0 < c < hy1:
            l, r = hx0 - rng.uniform(-0.35, 0.3), hx1 + rng.uniform(-0.35, 0.3)
            b.box(((X0 + l) / 2, c, 9.03), (l - X0, w - 0.008, 0.06), m["beam"])
            b.box(((X1 + r) / 2, c, 9.03), (X1 - r, w - 0.008, 0.06), m["beam"])
        else:
            b.box((0, c, 9.03), (18, w - 0.008, 0.06), m["beam"])
        y += w
    # roof deck above, thick at the rim
    for cx, cy, sx, sy in ((0, (Y0 + hy0) / 2 - 0.4, 19, hy0 - Y0 + 0.3), (0, (Y1 + hy1) / 2 + 0.4, 19, Y1 - hy1 + 0.3),
                           ((X0 + hx0) / 2 - 0.4, (hy0 + hy1) / 2, hx0 - X0 + 0.3, 5), ((X1 + hx1) / 2 + 0.4, (hy0 + hy1) / 2, X1 - hx1 + 0.3, 5)):
        b.box((cx, cy, 9.24), (sx, sy, 0.3), m["beam"])
    for y in BEAMS:
        b.box((0, y, 8.7), (18, 0.32, 0.6), m["beam"], tint=(1, 1, 1))
        b.box((0, y, 8.42), (18, 0.24, 0.08), m["beam"], tint=(1, 1, 1))
    x = X0 + 0.6
    while x < X1:  # joists
        for a, c in ((Y0, hy0 - 0.2), (hy1 + 0.2, Y1)) if hx0 - 0.1 < x < hx1 + 0.1 else ((Y0, Y1),):
            b.box((x, (a + c) / 2, 8.9), (0.12, c - a, 0.2), m["beam"])
        x += 1.0
    for x, end, tilt in ((-1.4, 2.6, 0.0), (0.6, 1.5, -0.12), (1.6, 3.4, 0.05)):  # snapped joists hang into the gap
        b.box((x, hy0 + end / 2 - 0.3, 8.9 - abs(tilt)), (0.12, end, 0.2), m["beam"], rot=(tilt, 0, 0.03))
    b.build(coll, bevel=0.006)


def bookcase(coll, m):
    """The tall bookcase: four bays, twelve shelves, a cornice and a ladder."""
    xa, xb, front, back, height = -3.04, 3.53, 5.36, 5.98, 6.8
    b = Batch("Arc_Bookcase")
    books = Batch("Arc_Books")
    bays = 4
    w = (xb - xa) / bays
    b.box(((xa + xb) / 2, back - 0.02, height / 2), (xb - xa, 0.03, height), m["dark"])
    b.box(((xa + xb) / 2, (front + back) / 2 - 0.05, 0.42), (xb - xa + 0.1, back - front + 0.12, 0.84), m["dark"])
    for i in range(bays):  # cupboard doors below
        c = xa + w * (i + 0.5)
        for s in (-1, 1):
            d = c + s * w * 0.235
            b.box((d, front - 0.12, 0.44), (w * 0.44, 0.03, 0.66), m["wood"])
            for q in (-1, 1):
                b.box((d + q * w * 0.16, front - 0.142, 0.44), (0.03, 0.02, 0.5), m["wood"])
                b.box((d, front - 0.142, 0.44 + q * 0.235), (w * 0.34, 0.02, 0.03), m["wood"])
            b.sphere((c + s * 0.05, front - 0.155, 0.46), (0.018, 0.018, 0.018), m["brass"], segments=10)
    b.box(((xa + xb) / 2, front - 0.02, 0.86), (xb - xa + 0.2, 0.32, 0.05), m["wood"])
    for i in range(bays + 1):
        x = xa + w * i
        b.box((x, (front + back) / 2, height / 2), (0.07, back - front, height), m["wood"])
        b.box((x, front - 0.015, height / 2 + 0.4), (0.13, 0.05, height - 0.84), m["wood"])
        for dx in (-0.03, 0.0, 0.03):  # reeded pilasters
            b.rod((x + dx, front - 0.042, 1.05), (x + dx, front - 0.042, height - 0.35), 0.011, m["wood"], segments=6)
        b.box((x, front - 0.03, height - 0.25), (0.17, 0.09, 0.1), m["wood"])
    b.box(((xa + xb) / 2, front + 0.02, height - 0.1), (xb - xa + 0.2, 0.5, 0.2), m["wood"])
    b.box(((xa + xb) / 2, front, height + 0.03), (xb - xa + 0.34, 0.62, 0.07), m["wood"])
    shelves = 12
    step = (height - 0.2 - 0.9) / shelves
    for k in range(shelves):
        z = 0.9 + k * step
        if k:
            b.box(((xa + xb) / 2, (front + back) / 2 + 0.02, z - 0.02), (xb - xa, back - front - 0.04, 0.035), m["wood"])
        for i in range(bays):
            if (k, i) in ((3, 2), (8, 0)):
                continue  # an emptied shelf
            shelf_of_books(books, m, xa + w * i + 0.06, xa + w * (i + 1) - 0.06, z, step - 0.05, front + 0.17, 'x', 0.0,
                           detail=k < 6, gaps=0.06)
    # rail and ladder
    b.rod((xa, front - 0.13, 5.2), (xb, front - 0.13, 5.2), 0.018, m["brass"], segments=10)
    for i in range(bays + 1):
        b.rod((xa + w * i, front - 0.13, 5.2), (xa + w * i, front, 5.2), 0.012, m["brass"], segments=8)
    foot, head = Vector((2.35, 4.05, 0.05)), Vector((2.35, front - 0.14, 5.3))
    for s in (-1, 1):
        b.rod(foot + Vector((s * 0.22, 0, 0)), head + Vector((s * 0.22, 0, 0)), 0.026, m["cherry"], segments=10)
        b.torus(foot + Vector((s * 0.22, 0, 0.0)), 0.04, 0.014, m["brass"], rot=(0, PI / 2, 0), segments=18, ring=6)
        b.torus(head + Vector((s * 0.22, 0, 0.02)), 0.035, 0.01, m["brass"], rot=(0, PI / 2, 0), segments=18, ring=6)
    for i in range(16):
        p = foot.lerp(head, (i + 1) / 17)
        b.rod(p + Vector((-0.22, 0, 0)), p + Vector((0.22, 0, 0)), 0.016, m["cherry"], segments=8)
    b.build(coll, bevel=0.004)
    books.build(coll)



def wreckage(coll, m):
    """Under the hole: plaster, rafters, roof tiles, soil, and lost pages."""
    b = Batch("Arc_Rubble")
    cx, cy = 0.2, 2.5

    def mound(u, v):
        a, r = u * 2 * PI, v
        x, y = cx + math.cos(a) * 1.75 * r, cy + math.sin(a) * 1.25 * r
        h = 0.34 * (1 - r) ** 1.3 * (1 + 0.4 * math.sin(a * 3 + 1)) + 0.03 * math.sin(x * 7) * math.cos(y * 6) * (1 - r)
        return (x, y, max(0.0, h) + 0.002)
    b.grid(mound, 40, 14, m["soil"])
    for _ in range(80):
        a, r = rng.uniform(0, 2 * PI), abs(rng.gauss(0, 0.62))
        s = rng.uniform(0.04, 0.2) * (1.3 - min(1, r * 0.5))
        x, y = cx + math.cos(a) * 1.9 * r, cy + math.sin(a) * 1.3 * r
        if y > 4.9:
            continue
        mat = m["rubble"] if rng.random() < 0.65 else m["tile"]
        b.rock((x, y, 0.3 * max(0, 1 - r) + s * 0.2), (s, s * rng.uniform(0.6, 1), s * rng.uniform(0.35, 0.7)), mat,
               rot=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0, PI)), detail=2, rough=0.2)
    for p, q in (((-1.9, 1.7, 0.08), (0.8, 3.0, 0.75)), ((-0.6, 3.7, 0.08), (1.7, 1.9, 0.4)), ((2.2, 1.05, 0.12), (4.7, 2.15, 0.12))):
        p, q = Vector(p), Vector(q)
        d = q - p
        yaw, pitch = math.atan2(d.y, d.x), -math.asin(d.z / d.length)
        b.box((p + q) / 2, (d.length, 0.2, 0.2), m["beam"], rot=(0.2, pitch, yaw))
    b.build(coll, bevel=0.008)

    b = Batch("Arc_LostPages")
    for _ in range(85):
        x, y = rng.gauss(0.2, 2.4), rng.uniform(-1.2, 5.0)
        if abs(x) > 5 or abs(y - 1) > 4:
            continue
        r = math.hypot((x - cx) / 1.75, (y - cy) / 1.25)
        z = 0.012 + (0.34 * (1 - r) ** 1.3 if r < 1 else 0) + rng.uniform(0, 0.01)
        f = frame((x, y, z), rng.uniform(0, 2 * PI))
        curl = rng.uniform(0.0, 0.035)
        b.grid(lambda u, v, c=curl: ((u - 0.5) * 0.2, (v - 0.5) * 0.28, c * (2 * u - 1) ** 2 + c * 0.6 * v * v), 4, 3, m["script"], frame=f,
               uv=lambda u, v: (u, v))
    b.build(coll, nocollide=True, recalc=False)

    b = Batch("Arc_FallenBooks")
    for _ in range(18):
        a, r = rng.uniform(0, 2 * PI), rng.uniform(1.0, 1.7)
        x, y = cx + math.cos(a) * 1.8 * r, min(4.9, cy + math.sin(a) * 1.4 * r)
        if rng.random() < 0.3:
            open_book(b, m, (x, y, 0.005), rng.uniform(0, 6), rng.choice(BINDINGS), 0.8)
        else:
            closed_book(b, m, (x, y, 0.03), (0.17, 0.24, rng.uniform(0.03, 0.055)), rng.uniform(0, 6), rng.choice(BINDINGS))
    for i in range(6):
        closed_book(b, m, (-2.5 + rng.uniform(-0.03, 0.03), 4.75, 0.03 + i * 0.05), (0.2, 0.28, 0.048), rng.uniform(-0.4, 0.4), rng.choice(BINDINGS))
    b.build(coll)


def edges(coll):
    collider(coll, "Arc_WallLeft", (X0 - 0.1, -1.5, 4.5), (0.3, 16, 9))


def build(coll, m, live, sun):
    shell(coll, m)
    windows(coll, m, live, sun)
    columns(coll, m)
    roof(coll, m)
    bookcase(coll, m)
    wreckage(coll, m)
    edges(coll)
