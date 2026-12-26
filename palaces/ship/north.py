"""Loci 13 to 15: octopus, diving suit, glowing cave onward."""
import math

from mathutils import Matrix, Vector, noise

from common import PI, rng
from loci_build import Batch, collider, point_light
from loci_build.batch import curve, frame, smooth
from seabed import staghorn, starfish, tubes
from south import chain


def octopus(coll, m):
    """13: a red octopus sitting on its rock."""
    x, y = 0.6, 12.6
    b = Batch("Shp_OctopusRock")
    b.rock((x, y, 0.1), (1.15, 1.0, 0.62), m["rock"], detail=4, rough=0.25, flat=0.35)
    b.build(coll)
    b = Batch("Shp_Octopus")
    f = frame((x, y, 0.55), PI + 0.35)  # local +y looks at the walker coming from the gangplank
    ball = f @ Matrix.Rotation(0.5, 4, 'X')

    def mantle(u, v):
        a, t = 2 * PI * u, PI * v
        r = math.sin(t) ** 0.85 * (0.42 + 0.14 * smooth((0.55 - v) / 0.5))
        h = 0.62 - math.cos(t) * -0.62 * 1.0
        w = 1 + 0.03 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, v * 7)))
        return ball @ Vector((math.cos(a) * r * w, math.sin(a) * r * 0.92 * w, h + 0.1))
    b.grid(lambda u, v: mantle(1 - u, v), 44, 26, m["octopus"], tint=(1, 1, 1), keep=True)
    for s in (-1, 1):
        b.sphere((s * 0.25, 0.3, 0.42), (0.13, 0.13, 0.14), m["octopus"], frame=f, segments=18)
        b.sphere((s * 0.27, 0.37, 0.45), (0.085, 0.085, 0.085), m["eye"], frame=f, segments=18)
        b.box((s * 0.285, 0.45, 0.45), (0.1, 0.02, 0.026), m["dark"], frame=f, rot=(0, 0, -s * 0.2))
    b.sphere((0, 0, 0.14), (0.4, 0.4, 0.24), m["octopus"], frame=f, segments=24)
    for i in range(8):  # arms: down over the rock, along the sand, tip curled
        a = PI / 8 + i * PI / 4
        d = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-d.y, d.x, 0))
        turn = 1 if i % 2 else -1
        raised = i in (1, 6)
        pts, rr = [], []
        n = 40
        p = Vector((d.x * 0.22, d.y * 0.22, 0.14))
        for k in range(n + 1):
            t = k / n
            pts.append(f @ p)
            rr.append(0.135 * (1 - t) ** 0.85 + 0.012)
            step = 0.068 * (1 - 0.45 * t)
            q = turn * (0.35 * math.sin(t * 5 + i) + max(0, t - 0.55) ** 1.4 * 11)
            h = d * math.cos(q) + side * math.sin(q)
            if raised:
                lift = math.sin(min(1, t * 1.6) * PI * 0.55) - max(0, t - 0.6) * 3.6
                p = p + (h * 0.8 + Vector((0, 0, lift * 0.8))) * step
            else:
                far = math.hypot(p.x, p.y)
                floor = -0.55 + rr[-1] + 0.5 * (1 - smooth((far - 0.62) / 0.55))
                q3 = p + h * step
                p = Vector((q3.x, q3.y, p.z + (floor - p.z) * 0.35))
        b.tube(pts, rr, m["octopus"], segments=12)
        for k in range(4, n - 2):  # suckers along the inner side
            v = (pts[k + 1] - pts[k]).normalized()
            low = Vector((0, 0, -1)) if not raised else (f.to_3x3() @ d)
            o = (low - v * low.dot(v)).normalized()
            w = v.cross(o)
            for s in (-1, 1):
                c = pts[k] + (o * 0.62 + w * s * 0.72).normalized() * rr[k] * 0.98
                b.sphere(c, (rr[k] * 0.2,) * 3, m["sucker"], segments=6)
    b.build(coll)
    b = Batch("Shp_OctopusHoard")  # bottles and shells it has collected
    for dx, dy, yaw in ((1.5, -0.5, 0.4), (1.25, -0.95, 1.5), (-1.55, -0.4, 2.2)):
        g = Matrix.Translation((x + dx, y + dy, 0.07)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(PI / 2 - 0.06, 4, 'Y')
        b.lathe((0, 0, 0), [(0, 0.01), (0.07, 0), (0.075, 0.02), (0.075, 0.24), (0.03, 0.32), (0.028, 0.42), (0.035, 0.43), (0.03, 0.44), (0, 0.44)], m["bottle"], frame=g, segments=18)
    b.build(coll, nocollide=True)


def diving_suit(coll, m):
    """14: an old brass diving suit, standing by itself."""
    x, y = -4.6, 13.4
    f = frame((x, y, 0.0), PI - 0.5)
    b = Batch("Shp_DivingSuit")
    suit = m["canvas"]
    for s in (-1, 1):
        b.lathe((s * 0.17, 0.05, 0), [(0.14, 0), (0.15, 0.07), (0.12, 0.09)], m["lead"], frame=f @ Matrix.Diagonal((0.85, 1.45, 1, 1)), segments=20)
        b.box((s * 0.17, 0.09, 0.12), (0.2, 0.3, 0.1), m["rubber"], frame=f)
        leg = [(s * 0.17, 0.0, 0.12), (s * 0.18, 0.02, 0.32), (s * 0.18, 0.05, 0.55), (s * 0.15, 0.02, 0.82), (s * 0.1, 0, 1.0)]
        b.tube([f @ Vector(p) for p in leg], [0.12, 0.14, 0.135, 0.17, 0.17], suit, segments=16)
        for z in (0.2, 0.4, 0.62):
            b.torus((s * 0.18, 0.025, z), 0.128, 0.022, suit, rot=(0.1, s * 0.05, 0), frame=f, segments=24, ring=7)
        arm = [(s * 0.24, 0, 1.45), (s * 0.4, 0.02, 1.33), (s * 0.5, 0.08, 1.1), (s * 0.5, 0.22, 0.9), (s * 0.47, 0.32, 0.8)]
        b.tube([f @ Vector(p) for p in arm], [0.13, 0.12, 0.105, 0.095, 0.08], suit, segments=14)
        b.torus((s * 0.475, 0.3, 0.82), 0.082, 0.02, m["rubber"], rot=(0.9, 0, 0), frame=f, segments=20, ring=6)
        b.sphere((s * 0.465, 0.37, 0.75), (0.07, 0.085, 0.09), m["rubber"], frame=f, segments=14)
        for k in range(3):
            b.tube([f @ Vector((s * (0.43 + k * 0.035), 0.4, 0.73)), f @ Vector((s * (0.43 + k * 0.035), 0.46, 0.67)), f @ Vector((s * (0.43 + k * 0.035), 0.44, 0.6))], 0.022, m["rubber"], segments=7)
        b.box((s * 0.15, 0.24, 1.17), (0.17, 0.06, 0.24), m["lead"], frame=f)  # chest weights
        b.tube([f @ Vector((s * 0.15, 0.26, 1.28)), f @ Vector((s * 0.17, 0.2, 1.5)), f @ Vector((s * 0.17, -0.05, 1.56))], 0.012, m["rope"], segments=6)
    b.tube([f @ Vector((0, 0, z)) for z in (0.88, 1.05, 1.25, 1.42, 1.52)], [0.24, 0.26, 0.27, 0.27, 0.2], suit, segments=22)
    b.torus((0, 0, 1.0), 0.262, 0.035, m["rubber"], frame=f, segments=32, ring=8)
    b.box((0, 0.28, 1.0), (0.11, 0.03, 0.08), m["brass"], frame=f)
    b.lathe((0, 0, 1.44), [(0.36, 0), (0.37, 0.03), (0.34, 0.09), (0.25, 0.14), (0.21, 0.17), (0.21, 0.22)], m["copper"], frame=f @ Matrix.Diagonal((1, 0.82, 1, 1)), segments=36)  # corselet
    for i in range(12):
        a = i * PI / 6
        b.sphere((math.cos(a) * 0.335, math.sin(a) * 0.275, 1.515), (0.022,) * 3, m["brass"], frame=f, segments=9)
    b.torus((0, 0, 1.65), 0.215, 0.025, m["brass"], frame=f, segments=40, ring=8)
    b.sphere((0, 0, 1.86), (0.26, 0.26, 0.27), m["copper"], frame=f, segments=40)
    for a, tilt, r in ((PI / 2, 0, 0.115), (0.12, 0, 0.09), (PI - 0.12, 0, 0.09), (PI / 2, 0.95, 0.075)):  # windows
        d = Vector((math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt)))
        g = f @ Matrix.Translation(Vector((0, 0, 1.86)) + d * 0.235) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        b.lathe((0, 0, 0), [(r, 0), (r + 0.025, 0.02), (r + 0.02, 0.055), (r - 0.01, 0.055), (r - 0.012, 0.035)], m["brass"], frame=g, segments=28, cap=False)
        b.lathe((0, 0, 0.03), [(0, 0.012), (r * 0.7, 0.008), (r, 0)], m["window"] if tilt == 0 and r > 0.1 else m["dark"], frame=g, segments=24, cap=False)
        for k in range(3):
            q = (k - 1) * r * 0.62
            h = math.sqrt(r * r - q * q)
            b.rod(g @ Vector((q, -h, 0.06)), g @ Vector((q, h, 0.06)), 0.007, m["brass"], segments=6)
    back = f @ Vector((0, -0.26, 1.95))  # air hose
    b.tube(curve([back, back + (f.to_3x3() @ Vector((0.05, -0.3, 0.1))), f @ Vector((0.4, -0.9, 1.2)), f @ Vector((0.7, -1.2, 0.1)), f @ Vector((1.3, -1.0, 0.05)), f @ Vector((1.7, -1.6, 0.05)), f @ Vector((1.0, -2.2, 0.05)), f @ Vector((0.2, -1.9, 0.05)), f @ Vector((-0.4, -2.6, 0.05))]), 0.03, m["rubber"], segments=9)
    b.build(coll)
    collider(coll, "Shp_SuitWall", (x, y, 0.9), (0.7, 0.7, 1.8))
    point_light(coll, "Shp_SuitLight", tuple(f @ Vector((0.5, 1.2, 1.9))), 20, (1.0, 0.7, 0.4), radius=0.25)


def cave(coll, m):
    """15: a cave with a warm light deep inside: the way on."""
    x, y = -10.4, 14.2  # the mouth's middle; it opens east
    b = Batch("Shp_Cave")
    depth = 4.6

    def tunnel(u, v):
        a = PI * (1.06 * u - 0.03)
        r = 1.55 - 0.5 * v ** 2
        p = Vector((x - depth * v, y + math.cos(a) * r, math.sin(a) * r * 1.42))
        k = 0.2 * noise.fractal(p * 0.9, 0.9, 2.0, 4)
        return p + Vector((0, math.cos(a) * k, math.sin(a) * k))
    b.grid(lambda u, v: tunnel(u, v), 48, 40, m["rock"], tint=(1, 1, 1), keep=True)
    for j in range(5):  # boulders round the tunnel
        for i in range(9):
            a = PI * i / 8
            r = 2.45 + 0.35 * noise.noise(Vector((i * 1.3, j * 2.1, 0))) + (0.25 if j else 0)
            s = rng.uniform(0.85, 1.15)
            b.rock((x - 0.75 - j * 1.05, y + math.cos(a) * r, math.sin(a) * r * 1.22), (s, s * 0.9, s * 0.95), m["reef" if (i + j) % 3 == 0 else "rock"], rot=(i, j, i + j), detail=3 if j else 4, rough=0.35)
    b.rock((x - 7.2, y, 1.2), (2.2, 3.4, 3.2), m["rock"], detail=4, rough=0.3)
    # the light at the end: a round door of old gold round a bright hole
    e = Matrix.Translation((x - depth + 0.25, y, 1.05)) @ Matrix.Rotation(PI / 2, 4, 'Y')
    b.lathe((0, 0, 0), [(0, 0), (0.86, 0)], m["cave_glow"], frame=e, segments=48, cap=False)
    b.torus((0, 0, 0.05), 0.92, 0.1, m["gilt"], frame=e, segments=56, ring=12)
    for i in range(12):
        a = i * PI / 6
        b.sphere((math.cos(a) * 0.92, math.sin(a) * 0.92, 0.15), (0.05,) * 3, m["glow_blue" if i % 3 == 0 else "gilt"], frame=e, segments=12)
    for i in range(16):  # crystals
        v = rng.uniform(0.05, 0.85)
        s = 1 if i % 2 else -1
        u = 0.5 + s * rng.uniform(0.28, 0.47)
        p = tunnel(u, v)
        d = (Vector((p.x, y, 1.0)) - p).normalized()
        for k in range(3):
            q = (d + Vector((rng.gauss(0, 0.4), rng.gauss(0, 0.4), rng.gauss(0, 0.4)))).normalized()
            b.rod(p - d * 0.06, p + q * rng.uniform(0.14, 0.36), 0.04, m["glow_blue"], segments=6, top=0.006)
    b.build(coll)
    b = Batch("Shp_CaveCorals")
    for dx, dy, kind in ((0.7, 2.3, "pink"), (0.6, -2.5, "purple"), (0.9, 3.1, "orange"), (0.9, -3.2, "yellow")):
        staghorn(b, m[kind], (x + dx, y + dy, 0), 0.22, 3)
    tubes(b, m["teal"], m["dark"], (x + 0.7, y - 1.9, 0), 0.75, 7)
    tubes(b, m["orange"], m["dark"], (x + 0.8, y + 1.8, 0), 0.6, 6)
    starfish(b, m["white"], (x + 0.8, y - 0.9, 0.03), 0.18)
    b.build(coll, nocollide=True)
    collider(coll, "Shp_CaveEnd", (x - depth + 0.7, y, 1.5), (0.2, 4, 3.5))
    for dx, power, colour in ((-3.4, 70, (1.0, 0.62, 0.28)), (-1.6, 30, (1.0, 0.66, 0.34)), (0.3, 16, (0.2, 0.75, 1.0))):
        point_light(coll, f"Shp_CaveLight{dx}", (x + dx, y, 1.3), power, colour, radius=0.3)


def build(coll, m):
    octopus(coll, m)
    diving_suit(coll, m)
    cave(coll, m)
