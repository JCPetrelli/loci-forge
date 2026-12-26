"""Loci 1 to 6: anchor, clam, cannon, amphorae, crow's nest, figurehead."""
import math

from mathutils import Matrix, Vector

from common import BOW, KEEL_Y, PI, rng
from hull import jagged, rag
from loci_build import Batch, models, point_light
from loci_build.batch import frame
from seabed import ground, starfish, staghorn


def chain(b, mat, points, size=0.17, thick=0.032):
    """Links along a polyline, every other one turned on its side."""
    pts = [Vector(p) for p in points]
    k = 0
    carry = 0.0
    for p, q in zip(pts, pts[1:]):
        d = q - p
        n = d.length
        s = carry
        while s < n:
            c = p + d * (s / n)
            look = d.to_track_quat('X', 'Z').to_matrix().to_4x4()
            f = Matrix.Translation(c) @ look @ Matrix.Rotation(PI / 2 * (k % 2) + 0.25, 4, 'X') @ Matrix.Diagonal((1.35, 0.85, 1, 1))
            b.torus((0, 0, 0), size * 0.62, thick, mat, frame=f, segments=14, ring=6)
            s += size * 1.18
            k += 1
        carry = s - n


def anchor(coll, m):
    """1: the ship's great anchor, one arm deep in the sand."""
    x, y = 14.0, -6.0
    b = Batch("Shp_Anchor")
    f = Matrix.Translation((x, y, 0.35)) @ Matrix.Rotation(0.5, 4, 'Z') @ Matrix.Rotation(0.3, 4, 'Y') @ Matrix.Rotation(0.14, 4, 'X')
    b.tube([f @ Vector((0, 0, z)) for z in (0.0, 1.2, 2.4, 3.3)], [0.17, 0.14, 0.12, 0.12], m["rust"], segments=12)
    arc = [f @ Vector((math.sin(a) * 1.35, 0, 1.25 - math.cos(a) * 1.35)) for a in [(-1.25 + 2.5 * i / 20) for i in range(21)]]
    b.tube(arc, [0.08 + 0.09 * math.sin(PI * i / 20) for i in range(21)], m["rust"], segments=12)
    for s in (-1, 1):  # flukes
        a = s * 1.12
        c = Vector((math.sin(a) * 1.3, 0, 1.25 - math.cos(a) * 1.3))
        g = f @ Matrix.Translation(c) @ Matrix.Rotation(-a + s * PI / 2, 4, 'Y')
        b.prism([(-0.42, 0), (-0.1, -0.33), (0.42, 0), (-0.1, 0.33)], 0.07, m["rust"], frame=g @ Matrix.Rotation(PI if s < 0 else 0, 4, 'Z') @ Matrix.Translation((0, 0, 0.1)))
    b.rod(f @ Vector((0, -1.35, 2.95)), f @ Vector((0, 1.35, 2.95)), 0.13, m["frame"], segments=12)  # stock
    for t in (-0.9, -0.3, 0.3, 0.9):
        b.torus(f @ Vector((0, t, 2.95)), 0.135, 0.025, m["rust"], rot=(PI / 2, 0, 0.5), segments=20, ring=6)
    b.torus(f @ Vector((0, 0, 3.55)), 0.27, 0.05, m["rust"], rot=(0.4, 0.3, 0.5), segments=30, ring=9)
    ring = f @ Vector((0, 0, 3.8))
    path = [ring, ring + Vector((0.35, -0.25, -1.2)), ring + Vector((0.55, -0.5, -2.6)), (x + 1.5, y - 1.0, 0.1), (x + 0.9, y - 2.0, 0.1), (x - 0.6, y - 2.3, 0.1), (x - 1.8, y - 1.7, 0.1), (x - 2.0, y - 0.7, 0.07), (x - 1.3, y - 0.5, 0.0)]
    chain(b, m["rust"], path)
    starfish(b, m["orange"], f @ Vector((0.0, -0.16, 1.7)), 0.2, 0.4)
    b.build(coll)


def clam(coll, m):
    """2: a giant clam, open, with a pearl."""
    x, y = 10.0, -8.0
    b = Batch("Shp_Clam")
    folds = 5

    def edge(u):
        """The wavy lip: distance out along the fan and its rise."""
        return 1.0 + 0.13 * math.cos(u * folds * 2 * PI), 0.17 * math.cos(u * folds * 2 * PI)

    def shell(tilt, inside, sign):
        f = Matrix.Translation((x, y, 0.42)) @ Matrix.Rotation(PI - 0.25, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')

        def fn(u, v):
            a = PI * (0.03 + 0.94 * u)
            reach, wave = edge(u)
            r = v * reach
            depth = 0.55 * (1 - v ** 2.3) ** 0.8 if v < 1 else 0.0
            k = 0.94 if inside else 1.0
            return f @ Vector((math.cos(a) * 1.15 * r * k, math.sin(a) * 1.25 * r * k - 0.1, sign * (depth * k * (0.35 + 0.65 * math.sin(a))) + wave * v ** 2.5))
        down = (sign < 0) != inside
        b.grid(fn if down else (lambda u, v: fn(1 - u, v)), 90, 16, m["nacre" if inside else "shell"], tint=(1, 1, 1), keep=True)

        def rim(u, v):
            p, q = Vector(fn(u, 1.0)), None
            a = PI * (0.03 + 0.94 * u)
            d = f.to_3x3() @ Vector((math.cos(a), math.sin(a), 0))
            q = p - d * 0.07 * v
            return q + (f.to_3x3() @ Vector((0, 0, 0.012 * math.sin(PI * v))))
        b.tube([rim(i / 90, 0.5) for i in range(91)], 0.045, m["nacre"], segments=7)
        return f, fn
    f, low = shell(-0.12, False, -1)
    shell(-0.12, True, -1)
    shell(0.92, False, 1)
    g, high = shell(0.92, True, 1)

    def mantle(u, v):  # the blue flesh, a frilled band inside each lip
        p = Vector(low(u, 0.72 + 0.24 * v))
        return p + Vector((0, 0, 0.1 + 0.07 * math.sin(PI * v) + 0.035 * math.sin(u * 150) * v))
    b.grid(lambda u, v: mantle(1 - u, v), 160, 6, m["mantle"], tint=(1, 1, 1), keep=True)
    b.pillow((x, y - 0.42, 0.3), (1.2, 0.85, 0.3), m["mantle"], yaw=-0.25)
    b.sphere((x + 0.05, y - 0.55, 0.62), (0.2, 0.2, 0.2), m["pearl"], segments=36)
    b.build(coll)
    point_light(coll, "Shp_PearlGlow", (x, y - 1.0, 0.95), 16, (0.85, 0.8, 1.0), radius=0.2)


def cannon(coll, m):
    """3: a cannon thrown clear, with its shot."""
    x, y = 5.0, -5.6
    models.place(coll, "Shp_Cannon", "cannon_01", (x, y, -0.05), yaw=-0.55, height=1.15, tris=12000, skip="Icosphere")
    b = Batch("Shp_Shot")
    r = 0.115
    c = (x + 1.45, y - 1.15)
    for level, n in enumerate((4, 3, 2, 1)):
        o = (n - 1) * r
        for i in range(n):
            for j in range(n):
                b.sphere((c[0] - o + i * 2 * r, c[1] - o + j * 2 * r, r + level * r * 1.42 + 0.02), (r, r, r), m["rust"], segments=16)
    for px, py in ((-1.7, -0.9), (-1.35, -1.3), (0.3, -1.7)):
        b.sphere((x + px, y + py, r * 0.6), (r, r, r), m["rust"], segments=16)
    b.rod((x - 1.6, y + 0.5, 0.05), (x - 0.4, y + 1.15, 0.1), 0.035, m["frame"], segments=8)  # rammer
    b.rod((x - 0.55, y + 1.07, 0.09), (x - 0.2, y + 1.26, 0.1), 0.09, m["frame"], segments=12)
    b.build(coll)


def amphora(b, m, f, h=1.15, broken=False):
    k = h / 1.15
    profile = [(0.03, 0), (0.06, 0.03), (0.07, 0.1), (0.17, 0.3), (0.25, 0.55), (0.255, 0.72), (0.2, 0.84), (0.1, 0.91), (0.082, 0.98), (0.085, 1.08), (0.12, 1.12), (0.12, 1.15), (0.09, 1.15), (0.065, 1.08), (0.065, 0.95)]
    if broken:
        profile = profile[:6] + [(0.235, 0.7), (0.23, 0.55), (0.15, 0.3)]
    b.lathe((0, 0, 0), [(r * k, z * k) for r, z in profile], m["clay"], frame=f, segments=28, cap=False)
    b.lathe((0, 0, 0), [(0.001, 0.96 * k if not broken else 0.4 * k), (0.066 * k if not broken else 0.19 * k, 0.96 * k if not broken else 0.4 * k)], m["dark"], frame=f, segments=16, cap=False)
    if not broken:
        for s in (-1, 1):
            b.tube([f @ Vector((s * r * k, 0, z * k)) for r, z in ((0.085, 1.05), (0.17, 1.06), (0.215, 1.0), (0.215, 0.88), (0.185, 0.82))], 0.024 * k, m["clay"], segments=8)
        for z, r in ((0.62, 0.262), (0.7, 0.262)):
            b.torus((0, 0, z * k), r * k, 0.008, m["dark"], frame=f, segments=28, ring=5)


def amphorae(coll, m):
    """4: a spilled cargo of amphorae."""
    x, y = 0.0, -8.0
    b = Batch("Shp_Amphorae")
    # dx, dy, z, yaw, tilt, height, broken
    for dx, dy, z, yaw, tilt, h, broken in ((-0.1, 0.45, -0.12, 0.3, 0.1, 1.5, False), (0.65, 0.25, -0.15, 1.0, 0.22, 1.35, False), (-0.85, 0.2, -0.1, 2.4, 0.16, 1.4, False),
                                            (0.15, -0.35, 0.18, 0.5, 1.45, 1.3, False), (-0.75, -0.65, 0.16, 2.6, 1.5, 1.2, False), (1.35, -0.35, -0.2, 4.0, 0.35, 1.3, True), (0.95, 1.0, -0.3, 5.0, -0.3, 1.35, False)):
        f = Matrix.Translation((x + dx, y + dy, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y')
        amphora(b, m, f, h, broken)
    for i in range(9):  # sherds
        a = i * 2.4
        r = 0.9 + 0.12 * i
        b.prism([(-0.08, -0.05), (0.07, -0.07), (0.09, 0.04), (-0.03, 0.08)], 0.02, m["clay"], center=(x + 0.5 + math.cos(a) * r, y - 0.3 + math.sin(a) * r * 0.7, 0.03), rot=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), a))
    staghorn(b, m["pink"], (x - 1.6, y + 0.7, 0), 0.16, 3)
    b.build(coll)


def crows_nest(coll, m):
    """5: the mast's top, fallen across the sand with its crow's nest."""
    x, y = -5.0, -6.2
    b = Batch("Shp_CrowsNest")
    d = Vector((1, -0.32, 0.34)).normalized()
    f = Matrix.Translation((x, y, 0.95)) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    b.tube([f @ Vector((0, 0, z)) for z in (-2.9, 0, 2.6)], [0.2, 0.17, 0.12], m["spar"], segments=14)
    jagged(b, m, f @ Vector((0, 0, 2.6)), 0.12, 2)
    n = 18
    for i in range(n):  # the basket: staves between two hoops
        if i in (4, 5):
            continue
        a = 2 * PI * i / n
        lo, hi = Vector((math.cos(a) * 0.58, math.sin(a) * 0.58, -0.35)), Vector((math.cos(a) * 0.82, math.sin(a) * 0.82, 0.8 - 0.25 * ((i * 5) % 7 == 0)))
        c = (lo + hi) / 2
        g = f @ Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(0.205, 4, 'Y')
        b.box((0, 0, 0), (0.04, 0.215, (hi - lo).length), m["hull"], frame=g)
    for z, r in ((-0.28, 0.62), (0.25, 0.73), (0.7, 0.83)):
        b.torus((0, 0, z), r, 0.034, m["rust"], frame=f, segments=44, ring=7)
    b.lathe((0, 0, -0.38), [(0.0, 0), (0.6, 0), (0.6, 0.06), (0.0, 0.06)], m["frame"], frame=f, segments=24)
    for a in (0.5, 2.6, 4.7):
        b.rod(f @ Vector((math.cos(a) * 0.55, math.sin(a) * 0.55, -0.38)), f @ Vector((math.cos(a) * 0.14, math.sin(a) * 0.14, -1.2)), 0.04, m["frame"], segments=8)
    top = f @ Vector((0, 0, 2.2))
    b.rod(top, top + Vector((0.1, 0.05, 1.9)), 0.035, m["spar"], segments=8)
    rag(b, m, top + Vector((0.1, 0.04, 1.85)), (-1.6, 0.3, -0.1), (0, 0, -1.0), "cloth_red", 3)
    for p, q in (((0, 0, 1.8), (1.4, 1.6, 0)), ((0, 0, -1.4), (-2.6, 1.0, 0))):
        s, e = f @ Vector(p), Vector((x + q[0], y + q[1], 0.03))
        b.tube([s, s.lerp(e, 0.5) - Vector((0, 0, 0.3)), e, e + Vector((0.4, 0.3, 0))], 0.022, m["rope"], segments=6)
    b.build(coll)


def figurehead(coll, m):
    """6: a golden seahorse under the bowsprit."""
    b = Batch("Shp_Figurehead")
    x, z0 = BOW - 1.55, 1.55
    f = Matrix.Translation((x, KEEL_Y, z0)) @ Matrix.Scale(1.45, 4)
    gold = m["gilt"]
    # spine in the xz plane; it looks west (-x)
    spine = [(0.32, -0.62), (0.2, -0.72), (0.1, -0.62), (0.16, -0.5), (0.3, -0.42), (0.38, -0.2), (0.3, 0.08), (0.12, 0.34), (0.02, 0.62), (0.12, 0.92), (0.2, 1.12), (0.12, 1.32), (-0.08, 1.4)]
    radii = [0.035, 0.05, 0.065, 0.085, 0.11, 0.15, 0.22, 0.27, 0.25, 0.17, 0.15, 0.17, 0.15]
    pts, rr = [], []
    for i in range(len(spine) - 1):  # ringed body
        for k in range(5):
            t = k / 5
            p, q = spine[i], spine[i + 1]
            pts.append(f @ Vector((p[0] + (q[0] - p[0]) * t, 0, p[1] + (q[1] - p[1]) * t)))
            rr.append(1.45 * (radii[i] + (radii[i + 1] - radii[i]) * t) * (1.0 + (0.1 if k == 0 else 0)))
    pts.append(f @ Vector((spine[-1][0], 0, spine[-1][1])))
    rr.append(1.45 * radii[-1])
    b.tube(pts, rr, gold, segments=18)
    b.sphere((-0.08, 0, 1.4), (0.2, 0.15, 0.17), gold, frame=f, segments=24)
    b.tube([f @ Vector(p) for p in ((-0.18, 0, 1.38), (-0.38, 0, 1.3), (-0.56, 0, 1.25), (-0.62, 0, 1.24))], [0.16, 0.085, 0.075, 0.11], gold, segments=16)
    for s in (-1, 1):
        b.sphere((-0.16, s * 0.12, 1.45), (0.05, 0.04, 0.05), m["glow_blue"], frame=f, segments=14)
        b.torus((-0.16, s * 0.12, 1.45), 0.06, 0.018, gold, rot=(PI / 2, 0, 0), frame=f, segments=20, ring=6)
        for k in range(6):  # fins like wings
            a = 0.35 + k * 0.24
            p = Vector((0.12, s * 0.2, 0.62))
            b.tube([f @ p, f @ (p + Vector((math.cos(a) * 0.4, s * 0.2, math.sin(a) * 0.35))), f @ (p + Vector((math.cos(a) * 0.85, s * 0.28, math.sin(a) * 0.75)))], [0.05, 0.06, 0.015], gold, segments=8)
    for k in range(9):  # crest and mane
        t = k / 8
        p = Vector((0.02 + 0.22 * math.sin(t * 2.2), 0, 1.58 - 0.72 * t))
        d = Vector((math.sin(0.2 + t * 1.6), 0, math.cos(0.2 + t * 1.6)))
        b.rod(f @ p, f @ (p + d * (0.3 - 0.1 * t)), 0.07, gold, segments=8, top=0.008)
    for s in (-1, 1):  # scrolls carry it on the stem
        pts = []
        for i in range(22):
            q = i * 0.42
            r = 0.42 * (1 - i / 26)
            pts.append(Vector((BOW - 0.55 + math.cos(q) * r, KEEL_Y + s * 0.2, 2.25 + math.sin(q) * r)))
        b.tube(pts, 0.06, gold, segments=8)
    b.tube([(BOW - 1.35, KEEL_Y, 1.0), (BOW - 0.8, KEEL_Y, 1.35), (BOW - 0.1, KEEL_Y, 1.3)], 0.13, m["frame"], segments=10)
    b.tube([(BOW - 1.5, KEEL_Y, 2.6), (BOW - 0.9, KEEL_Y, 3.1), (BOW - 0.4, KEEL_Y, 3.6)], 0.1, m["frame"], segments=10)
    b.build(coll)


def build(coll, m):
    anchor(coll, m)
    clam(coll, m)
    cannon(coll, m)
    amphorae(coll, m)
    crows_nest(coll, m)
    figurehead(coll, m)
