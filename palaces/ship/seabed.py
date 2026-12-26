"""The sea floor, the reef round it, corals, kelp, and what edges the walk."""
import math

from mathutils import Matrix, Vector, noise

from common import PI, rng
from loci_build import Batch, collider, models
from loci_build.batch import smooth
from loci_build.foliage import Foliage

X0, X1, Y0, Y1 = -17.0, 18.5, -11.5, 17.5  # as far as a walker gets


def ground(x, y):
    """Height of the sand: rippled where you walk, rising to dunes outside."""
    out = max(X0 - x, x - X1, Y0 - y, y - Y1, 0.0)
    ripple = 0.018 * math.sin((x * 0.8 + y * 0.45 + 0.9 * noise.noise(Vector((x * 0.25, y * 0.25, 0)))) * 7.5)
    swell = 0.09 * noise.noise(Vector((x * 0.16, y * 0.16, 3.0)))
    return swell + ripple * (1 - smooth(out / 8)) + 5.5 * smooth(out / 34) * (0.7 + 0.8 * noise.noise(Vector((x * 0.05, y * 0.05, 7.0))))


def sand(coll, m):
    b = Batch("Shp_Seabed")
    w, h = X1 - X0 + 4, Y1 - Y0 + 4
    b.grid(lambda u, v: (X0 - 2 + w * u, Y0 - 2 + h * v, ground(X0 - 2 + w * u, Y0 - 2 + h * v)), 185, 150, m["sand"], tint=(1, 1, 1), keep=True)
    b.build(coll)
    b = Batch("Shp_FarSeabed")
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2

    def ring(u, v):
        a = 2 * PI * u
        c, s = math.cos(a), math.sin(a)
        edge = min((w / 2 - 0.05) / max(1e-6, abs(c)), (h / 2 - 0.05) / max(1e-6, abs(s)))
        r = edge + 32 * v ** 1.5
        x, y = cx + c * r, cy + s * r
        return x, y, ground(x, y) - (0.03 if v == 0 else 0)
    b.grid(lambda u, v: ring(1 - u, v), 120, 18, m["sand"], tint=(1, 1, 1), keep=True)
    b.build(coll, nocollide=True)
    for name, at, size in (("W", (X0, cy), (0.3, h)), ("E", (X1, cy), (0.3, h)), ("S", (cx, Y0), (w, 0.3)), ("N", (cx, Y1), (w, 0.3))):
        collider(coll, f"Shp_Bound{name}", (*at, 3), (*size, 8))


def branch(b, mat, p, d, size, depth, spread=0.6):
    """Staghorn coral: every branch forks, the tips are blunt."""
    q = p + d * size
    b.tube([p, p.lerp(q, 0.5) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * size * 0.08, q], [size * 0.17, size * 0.14, size * 0.115], mat, segments=5)
    if depth == 0:
        b.sphere(q, (size * 0.12,) * 3, mat, segments=5)
        return
    for _ in range(2 if depth < 3 else 3):
        e = (d + Vector((rng.gauss(0, spread), rng.gauss(0, spread), rng.uniform(0, 0.4)))).normalized()
        branch(b, mat, q, e, size * rng.uniform(0.66, 0.84), depth - 1, spread)


def staghorn(b, mat, at, size=0.3, depth=3):
    for _ in range(2):
        branch(b, mat, Vector(at), Vector((rng.gauss(0, 0.4), rng.gauss(0, 0.4), 1)).normalized(), size, depth)


def tubes(b, mat, inside, at, size=0.5, count=6):
    """Tube sponges."""
    for i in range(count):
        a, r = i * 2.4, size * 0.16 * math.sqrt(i)
        h = size * rng.uniform(0.6, 1.4)
        w = size * rng.uniform(0.11, 0.16)
        tilt = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 0)
        c = (at[0] + math.cos(a) * r * 1.6, at[1] + math.sin(a) * r * 1.6, at[2] - 0.05)
        b.lathe(c, [(w * 0.7, 0), (w * 0.85, h * 0.4), (w * 1.1, h * 0.8), (w * 1.2, h * 0.97), (w * 1.05, h), (w * 0.8, h * 0.94), (w * 0.7, h * 0.7)], mat, rot=tilt, segments=12, cap=False)
        b.lathe(c, [(0.001, h * 0.72), (w * 0.72, h * 0.72)], inside, rot=tilt, segments=12, cap=False)


def fan(b, mat, at, size, yaw):
    """A sea fan: ribs spreading in one plane."""
    f = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, 'Z')

    def rib(p, a, length, r, depth):
        q = p + Vector((math.sin(a), 0, math.cos(a))) * length
        b.tube([f @ p, f @ (p.lerp(q, 0.5) + Vector((0, 0.02, 0))), f @ q], [r, r * 0.85, r * 0.7], mat, segments=4)
        if depth:
            for k in (-0.5, 0.0, 0.5) if depth > 2 else (-0.36, 0.33):
                rib(q, a * 0.95 + k + rng.uniform(-0.12, 0.12), length * 0.72, r * 0.7, depth - 1)
    rib(Vector((0, 0, -0.05)), 0.0, size * 0.33, size * 0.035, 4)


def table(b, mat, at, r):
    b.lathe(at, [(r * 0.2, -0.05), (r * 0.12, r * 0.25), (r * 0.5, r * 0.5), (r, r * 0.62), (r * 1.02, r * 0.67), (r * 0.6, r * 0.62), (0, r * 0.56)], mat, segments=22)


def starfish(b, mat, at, r, yaw=0.0):
    x, y, z = at
    b.sphere((x, y, z), (r * 0.3, r * 0.3, r * 0.16), mat, segments=12)
    for i in range(5):
        a = yaw + i * 2 * PI / 5
        d = Vector((math.cos(a), math.sin(a), 0))
        b.tube([Vector(at), Vector(at) + d * r * 0.55 + Vector((0, 0, r * 0.03)), Vector(at) + d * r], [r * 0.2, r * 0.15, r * 0.03], mat, segments=8)


# Clumps of reef that frame the walk: x, y, size
REEF = [(16.6, -9.8, 1.5), (12.4, -11.2, 1.2), (7.2, -11.3, 1.3), (2.6, -11.0, 1.6), (-3.0, -11.0, 1.3), (-8.4, -9.8, 1.7), (-13.2, -8.4, 1.5), (-16.4, -4.4, 1.6),
        (-17.0, 2.0, 1.4), (-16.4, 7.6, 1.6), (-6.4, 17.2, 1.4), (0.6, 17.0, 1.7), (6.6, 16.6, 1.4), (11.8, 14.6, 1.9), (16.2, 9.6, 1.6), (17.8, 3.0, 1.5), (18.0, -3.4, 1.3),
        (13.6, 7.4, 1.0), (9.4, 9.6, 0.7), (-9.0, 8.2, 0.75), (-1.6, 8.2, 0.55), (2.4, -5.4, 0.45), (-9.4, -5.4, 0.7), (7.6, -8.7, 0.5)]


def reef(coll, m):
    rocks = Batch("Shp_Reef")
    corals = Batch("Shp_Corals")
    soft = [m[k] for k in ("pink", "orange", "purple", "yellow", "white")]
    for i, (x, y, s) in enumerate(REEF):
        z = ground(x, y)
        rocks.rock((x, y, z + s * 0.12), (s, s * rng.uniform(0.7, 1.0), s * rng.uniform(0.55, 0.9)), m["reef" if i % 2 else "rock"], rot=(0, 0, rng.uniform(0, 6)), detail=4 if s > 0.9 else 3, rough=0.4)
        for k in range(2):
            a = rng.uniform(0, 6.3)
            rocks.rock((x + math.cos(a) * s * 1.05, y + math.sin(a) * s * 1.05, z), (s * 0.42, s * 0.36, s * 0.32), m["rock"], rot=(0, 0, a), rough=0.35)
        for k in range(5 if s > 0.9 else 3):
            a = i * 1.7 + k * 2.1
            r = s * (0.35 + 0.75 * (k % 3) / 2)
            at = (x + math.cos(a) * r, y + math.sin(a) * r, z + (s * 0.42 if r < s * 0.6 else (0.12 if r < s else 0.0)))
            kind = (i + k) % 5
            mat = soft[(i * 2 + k) % 5]
            if kind == 0:
                staghorn(corals, mat, at, 0.17 * (0.7 + 0.5 * s), 3)
            elif kind == 1:
                tubes(corals, m["teal"] if k % 2 else mat, m["dark"], at, 0.45 + 0.25 * s, 6)
            elif kind == 2:
                fan(corals, mat, at, 0.7 + 0.45 * s, a)
            elif kind == 3:
                table(corals, mat, at, 0.32 + 0.22 * s)
            else:
                corals.rock((at[0], at[1], at[2] + 0.05), (0.3 * s + 0.1,) * 3, mat, rough=0.08, detail=3)
    for x, y in ((12.2, -4.6), (6.9, -4.4), (-1.8, -5.6), (-7.0, -7.4), (-13.0, 4.0), (-8.6, 12.0), (-3.4, 10.0), (3.0, 14.0), (15.6, -4.0)):
        starfish(corals, soft[int(abs(x * 3)) % 5], (x, y, ground(x, y) + 0.03), rng.uniform(0.14, 0.22), rng.uniform(0, 3))
    rocks.build(coll)
    corals.build(coll, nocollide=True)
    for i, (x, y, s) in enumerate(((11.9, -9.9, 0.2), (-3.4, -4.6, 0.17), (-12.6, 5.6, 0.2), (-6.6, 11.0, 0.16))):
        models.place(coll, f"Shp_Shell_{i}", "lambis_shell", (x, y, ground(x, y) - 0.02), yaw=i * 1.9, height=s, tris=1500)


def kelp(coll, m, light, solid, scale):
    """A forest round the clearing, and sea grass at its feet."""
    f = Foliage("Shp_Kelp", seed=5, sway=1.0)
    stalks = Batch("Shp_KelpStalks")
    places = []
    for x, y, s in REEF[:17]:
        for _ in range(3):
            places.append((x * 1.07 + rng.uniform(-1.8, 1.8), (y - 3) * 1.1 + 3 + rng.uniform(-1.8, 1.8)))
    for _ in range(46):
        a = rng.uniform(0, 2 * PI)
        r = rng.uniform(1.12, 1.7)
        places.append((0.7 + math.cos(a) * 19.5 * r, 3 + math.sin(a) * 16.5 * r))
    for x, y in places:
        if -14 < x < 15.4 and -9.4 < y < 15.2:
            continue
        z = ground(x, y)
        h = rng.uniform(4.5, 10.5)
        a = rng.uniform(0, 6.3)
        bend = Vector((math.cos(a), math.sin(a), 0)) * h * 0.13
        n = int(h / 0.34)
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append(Vector((x, y, z)) + bend * t * t + Vector((0.12 * math.sin(t * 9 + a), 0.12 * math.cos(t * 8 + a), h * t)))
        stalks.tube(pts[::3] + [pts[-1]], 0.022, m["kelp"], segments=5)
        for i in range(2, n + 1):
            t = i / n
            q = i * 2.4 + a
            d = Vector((math.cos(q), math.sin(q), rng.uniform(0.0, 0.8)))
            colour = (0.3 + 0.2 * t, 0.34 + 0.2 * t, 0.07)
            for way in (1, -1) if i % 2 else (1,):
                f.add("bamboo", pts[i], Vector((d.x * way, d.y * way, d.z)), rng.uniform(0.6, 1.05), colour, sway=2.2 * t + 0.6, width=1.6)
    grass = Foliage("Shp_SeaGrass", seed=9)
    beds = [(x, y, s) for x, y, s in REEF] + [(14.6, 1.0, 0.9), (13.4, 4.0, 0.8), (-13.8, -1.8, 0.7), (6.0, 13.0, 0.7), (-0.5, -9.0, 0.5), (9.0, -4.0, 0.6), (-6.0, -4.0, 0.5), (12.0, 11.0, 0.9)]
    for x, y, s in beds:
        for _ in range(int(120 * s)):
            a, r = rng.uniform(0, 6.3), s * 1.9 * math.sqrt(rng.random())
            px, py = x + math.cos(a) * r, y + math.sin(a) * r
            if abs(py - 1) < 3.9 and -12.5 < px < 11.4:
                continue
            grass.add("blade", (px, py, ground(px, py) - 0.02), (rng.gauss(0, 0.25), rng.gauss(0, 0.25), 1), rng.uniform(0.25, 0.75), (0.13, 0.42, 0.12), out=(0, 0, 1), sway=1.4, width=1.1)
    stalks.build(coll, nocollide=True)
    f.build(coll, light, solid, scale)
    grass.build(coll, light, solid, scale)


def build(coll, m):
    sand(coll, m)
    reef(coll, m)
