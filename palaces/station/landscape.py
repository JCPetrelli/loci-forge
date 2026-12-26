"""Snow, tracks, the tunnel in its hillside, and the forest."""
import math

from mathutils import Matrix, Vector, noise

from common import (A0, A1, B0, B1, BED_Z, EAST, LAMP, MOON, MOON_AZIMUTH, MOON_COLOUR, MOON_ELEVATION, PI, PORTAL_X, RAIL_Z, SKY, SKY_STRENGTH, TRACKS, WEST, rng)
from loci_build import Batch, Foliage, Light, blendfile, collider, occluders
from loci_build.batch import smooth

RANGE = 0.9
BORE_Y, BORE_R, SPRING = 0.4, 3.3, 1.35
NEEDLE, DEEP = (0.026, 0.058, 0.034), (0.008, 0.018, 0.012)
WHITE = (0.82, 0.85, 0.9)


def height(x, y):
    """The snow-covered ground outside the platforms."""
    n = noise.fractal(Vector((x * 0.07, y * 0.07, 3.1)), 1.0, 2.0, 4)
    north = max(0.0, y - 9.2)
    south = max(0.0, -12.5 - y)
    z = -0.25 + 0.34 * north ** 1.18 + 0.3 * south ** 1.15 + n * 1.1 * smooth((north + south) / 6)
    corridor = smooth((abs(y - 0.4) - 3.2) / 3.0)
    if x > EAST:
        z = z * corridor + BED_Z * (1 - corridor) - 0.0
        z += 0.05 * (x - EAST) * corridor
    elif -7.6 < y < 8.6:
        z = BED_Z - 0.06
    if x < PORTAL_X:
        d = PORTAL_X - x
        hill = 6.9 + 0.55 * d ** 0.95 + n * 1.2 - 0.035 * (y - 0.4) ** 2 * (1 - smooth(d / 12))
        z = max(z, hill) if abs(y - 0.4) < 14 else max(z, hill * smooth((26 - abs(y - 0.4)) / 12))
    return z


def terrain(coll, m):
    x0, x1, y0, y1, nx, ny = -46.0, 62.0, -40.0, 46.0, 108, 86
    pts = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            pts.append((x, y, height(x, y)))
    faces, uvs = [], []
    w = nx + 1
    for j in range(ny):
        for i in range(nx):
            c = (j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i)
            xs, ys, _ = zip(*(pts[k] for k in c))
            if min(xs) < PORTAL_X and max(xs) > PORTAL_X - 2.2 and max(ys) > -4.5 and min(ys) < 5.3:
                continue  # the tunnel mouth: closed by the portal's masonry
            if min(xs) > WEST and max(xs) < EAST - 0.5 and min(ys) > A0 + 0.5 and max(ys) < A1 - 0.3:
                continue  # under platform A
            faces.append(c)
            uvs.append([(pts[k][0], pts[k][1]) for k in c])
    b = Batch("Stn_Terrain")
    b._add(pts, faces, Matrix.Identity(4), m["snow"], True, uvs, (1, 1, 1))
    b.build(coll, recalc=False)


def tracks(coll, m):
    b = Batch("Stn_Tracks")
    x0, x1 = PORTAL_X - 9, 58.0
    mid = (A1 + B0) / 2
    b.box(((x0 + x1) / 2, mid, BED_Z - 0.03), (x1 - x0, B0 - A1 + 0.1, 0.1), m["ballast"], tint=(1, 1, 1))
    for y in TRACKS:
        x = x0
        while x < 34:
            b.box((x, y + rng.uniform(-0.03, 0.03), BED_Z + 0.07), (0.24, 2.3, 0.13), m["sleeper"], rot=(0, 0, rng.uniform(-0.02, 0.02)))
            x += 0.62
        for s in (-1, 1):
            r = y + s * 0.7175
            b.box(((x0 + x1) / 2, r, RAIL_Z - 0.018), (x1 - x0, 0.066, 0.036), m["steel"], tint=(1, 1, 1))
            b.box(((x0 + x1) / 2, r, RAIL_Z - 0.075), (x1 - x0, 0.02, 0.09), m["black"], tint=(1, 1, 1))
            b.box(((x0 + x1) / 2, r, RAIL_Z - 0.115), (x1 - x0, 0.13, 0.02), m["black"], tint=(1, 1, 1))
    b.build(coll)


def tunnel(coll, m):
    """15, the way on: a stone portal with a keystone, dark within, one lamp."""
    b = Batch("Stn_Tunnel")
    x = PORTAL_X
    width, top = 11.5, 6.9
    n = 22
    arc = [(BORE_Y + math.cos(PI * i / n) * BORE_R, SPRING + math.sin(PI * i / n) * BORE_R) for i in range(n + 1)]
    outer = []
    for i in range(n + 1):  # wall round the opening, in radial strips
        a = PI * i / n
        dy, dz = math.cos(a), math.sin(a)
        k = min((width / 2) / max(1e-6, abs(dy)), (top - SPRING) / max(1e-6, dz))
        outer.append((BORE_Y + dy * k, SPRING + dz * k))
    f = Matrix(((0, 0, 1, x), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # local (y, z, depth)
    for i in range(n):
        b.prism([arc[i], outer[i], outer[i + 1], arc[i + 1]], 0.9, m["ashlar"], center=(0, 0, -0.35), frame=f, tint=(1, 1, 1))
    for s in (-1, 1):
        y0, y1 = BORE_Y + s * BORE_R, BORE_Y + s * width / 2
        b.box((x - 0.35, (y0 + y1) / 2, (SPRING - 1.2) / 2), (0.9, abs(y1 - y0), SPRING + 1.2), m["ashlar"], tint=(1, 1, 1))
        b.box((x + 0.2, y1, 2.9), (0.75, 1.0, 8.2), m["ashlar"])  # buttresses
        b.box((x + 0.2, y1, 7.1), (0.95, 1.2, 0.25), m["ashlar"])
        b.pillow((x + 0.2, y1, 7.2), (1.0, 1.25, 0.32), m["snow"], seed=s * 3)
        b.box((x - 0.6, BORE_Y + s * (width / 2 + 3.2), 2.6), (0.7, 6.4, 7.4), m["ashlar"], rot=(0, 0, s * -0.24), tint=(0.95, 0.95, 0.95))  # wing walls
        b.pillow((x - 0.6, BORE_Y + s * (width / 2 + 3.2), 6.28), (0.95, 6.5, 0.35), m["snow"], yaw=s * -0.24, seed=s * 5)
    for i in range(17):  # dressed voussoirs
        a = PI * (i + 0.5) / 17
        key = i == 8
        r = BORE_R + 0.3 + 0.1 * key
        b.box((x + 0.17 + 0.06 * key, BORE_Y + math.cos(a) * r, SPRING + math.sin(a) * r), (0.24 + 0.12 * key, PI * (BORE_R + 0.3) / 17 - 0.015, 0.62 + 0.2 * key),
              m["edge"], rot=(a - PI / 2, 0, 0))
    b.box((x + 0.05, BORE_Y, top - 0.12), (1.0, width, 0.3), m["ashlar"])
    b.box((x + 0.02, BORE_Y, top + 0.2), (0.7, width, 0.4), m["ashlar"])
    b.pillow((x + 0.02, BORE_Y, top + 0.38), (0.95, width + 0.1, 0.42), m["snow"], nu=30, nv=6)
    b.build(coll, bevel=0.02)

    # the bore: lit for a few metres, then black
    b = Batch("Stn_Bore")
    depth = 9.0
    ring = [(BORE_Y + BORE_R, BED_Z - 0.05)] + arc + [(BORE_Y - BORE_R, BED_Z - 0.05)]
    for (y0, z0), (y1, z1) in zip(ring, ring[1:]):
        b._add([(x - 0.3, y0, z0), (x - 0.3, y1, z1), (x - depth, y1, z1), (x - depth, y0, z0)], [(0, 1, 2, 3)], Matrix.Identity(4), m["ashlar"], True, tint=(0.45, 0.43, 0.42))
    b.box((x - depth, BORE_Y, 1.8), (0.1, 8, 7), m["dark"])
    b.build(coll, recalc=False)


def light():
    sun = blendfile.sun_vector(MOON_ELEVATION, MOON_AZIMUTH)
    lamps = [((x, -3.2, 3.3), LAMP, 150) for x in (-12.5, -1.5, 7.3)] + [((x, 7.2, 3.3), LAMP, 170) for x in (9.6, 0.0, -8.0)]
    return Light(sun, [v * MOON for v in MOON_COLOUR], [v * SKY_STRENGTH for v in SKY], (0.1, 0.13, 0.2), lamps)


def pine(b, f, m, x, y, h, near):
    z = height(x, y) - 0.1
    b.tube([(x, y, z), (x, y, z + h * 0.5), (x, y, z + h * 0.94)], [0.028 * h, 0.018 * h, 0.004], m["bark"], segments=7, cap=False)
    layers = int(h * (3.4 if near else 2.0))
    for k in range(layers):
        t = (k + 0.4) / layers
        zz = z + h * (0.14 + 0.86 * t)
        r = h * 0.235 * (1 - t) ** 0.85 + 0.08
        count = max(4, int((11 if near else 6) * (1 - t * 0.6)))
        turn = rng.uniform(0, 6)
        for i in range(count):
            a = turn + i * 2 * PI / count + rng.uniform(-0.15, 0.15)
            out = Vector((math.cos(a), math.sin(a), 0.0))
            d = out + Vector((0, 0, -0.32 + 0.5 * t))
            size = r * rng.uniform(0.85, 1.2)
            p = Vector((x, y, zz)) + out * 0.03 * h * (1 - t)
            if near:  # a dark mass within, fine sprigs outside
                f.add("bough", p + Vector((0, 0, -0.05)), d, size * 0.8, DEEP, out=out, sway=0.25 * t, roll=0, vary=0.2, width=1.4)
                for q in (-0.55, 0.0, 0.55):
                    side = Vector((-out.y, out.x, 0)) * q
                    f.add("fir", p + d * size * (0.2 if q else 0.3), d + side + Vector((0, 0, rng.uniform(-0.1, 0.06))), size * (0.74 if q else 0.8), NEEDLE,
                          out=out + Vector((0, 0, 0.35)), sway=0.25 * t, roll=0, vary=0.35, width=1.15)
            else:
                f.add("bough", p, d, size, NEEDLE, out=out + Vector((0, 0, 0.35)), sway=0.25 * t, roll=0, vary=0.3, width=1.5)
            if rng.random() < 0.8:  # snow lying on the bough
                f.add("fir" if near else "bough", p + Vector((0, 0, 0.035 * size + 0.02)) + out * size * (0.25 if near else 0.1), d + Vector((0, 0, 0.03)), size * rng.uniform(0.62, 0.8), WHITE,
                      out=out * 0.4 + Vector((0, 0, 1)), sway=0.25 * t, roll=0, vary=0.06, width=1.25)


def forest(coll, m):
    b = Batch("Stn_Trunks")
    f = Foliage("Stn_Pines", seed=4)
    near = [(-13.6, 11.0), (-10.2, 12.4), (-6.2, 10.9), (-2.4, 12.6), (1.2, 11.2), (4.6, 12.9), (8.2, 11.1), (12.0, 12.2), (15.8, 11.0), (19.6, 12.6)]
    for x, y in near:
        pine(b, f, m, x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.4, 0.4), rng.uniform(5.0, 7.8), True)
    placed = list(near)
    tries = 0
    while len(placed) < 165 and tries < 5000:
        tries += 1
        x, y = rng.uniform(-42, 56), rng.uniform(-34, 40)
        if -13.5 < y < 13 and x > -19:
            if not (x > 24 and abs(y - 0.4) > 6.5):
                continue
        if x < -17 and x > -22 and abs(y) < 9:
            continue
        if any((x - q) ** 2 + (y - r) ** 2 < 4.5 for q, r in placed):
            continue
        placed.append((x, y))
        pine(b, f, m, x, y, rng.uniform(5.5, 10.5), False)
    b.build(coll, nocollide=True)
    f.build(coll, light(), None, RANGE)


def edges(coll):
    """Invisible walls: platform edges, and the ends of the world."""
    mid = (WEST + EAST) / 2
    for y in (A1 + 0.05, B0 - 0.05):
        collider(coll, "Stn_EdgeRail", (mid, y, 1.3), (EAST - WEST + 2, 0.08, 2.8))
    for x in (WEST + 0.05, EAST - 0.1):
        collider(coll, "Stn_End", (x, 0.4, 2.0), (0.1, 19, 5.5))
    collider(coll, "Stn_BackA", (mid, A0 - 0.05, 2.0), (EAST - WEST + 2, 0.1, 5.5))
    collider(coll, "Stn_BackB", (mid, B1 + 0.12, 2.0), (EAST - WEST + 2, 0.1, 5.5))


def build(coll, m):
    terrain(coll, m)
    tracks(coll, m)
    tunnel(coll, m)
    edges(coll)


def plant(coll, m):
    forest(coll, m)
    return light(), occluders([o for o in coll.all_objects if not o.get("loci_collider") and not o.get("loci_foliage")])


__all__ = ["RANGE", "build", "plant"]
