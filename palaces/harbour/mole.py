"""The mole and its loci: sundial, steps, lateen boat, telescope, lifebuoy
post, lighthouse, diving bell. Also what floats in the basin."""
import math

from mathutils import Matrix, Vector

import boats
from common import HEAD, MOLE_X0, MOLE_X1, PI, SEA, STEP_Y, STEPS, UPPER, rng
from loci_build import Batch, models, point_light
from loci_build.batch import frame
from quay import rope_coil


def sundial(coll, m):
    """9: a sundial on a carved column."""
    x, y = 12.9, -3.4
    b = Batch("Hbr_Sundial")
    for r, z in ((0.95, 0.0), (0.7, 0.16)):
        b.lathe((x, y, z), [(r, 0), (r, 0.13), (r - 0.03, 0.16), (0.0, 0.16)], m["edge"], segments=8, smooth=False)
    b.lathe((x, y, 0.32), [(0.34, 0), (0.34, 0.08), (0.28, 0.12), (0.3, 0.17), (0.22, 0.22)], m["edge"], segments=32)
    n = 60

    def flute(u, v):
        a = 2 * PI * u
        r = (0.205 - 0.03 * v) * (1 - 0.07 * abs(math.cos(a * 10)) ** 0.6)
        return x + math.cos(a) * r, y + math.sin(a) * r, 0.52 + 0.58 * v
    b.grid(flute, n * 2, 3, m["edge"], tint=(1, 1, 1))
    b.lathe((x, y, 1.1), [(0.18, 0), (0.24, 0.05), (0.22, 0.08), (0.36, 0.16), (0.42, 0.18), (0.42, 0.24), (0.0, 0.24)], m["edge"], segments=40)
    tilt = Matrix.Translation((x, y, 1.42)) @ Matrix.Rotation(0.42, 4, 'X')
    b.lathe((0, 0, 0), [(0.46, -0.045), (0.49, -0.02), (0.49, 0.02), (0.47, 0.03), (0.0, 0.03)], m["verdigris"], frame=tilt, segments=56)
    c = tilt @ Vector((0, 0, 0.034))
    b.disc(c, 0.455, m["sundial"], rot=(0.42, 0, 0))
    b.lathe((x, y, 1.32), [(0.2, 0), (0.12, 0.07)], m["edge"], segments=24)
    b.prism([(-0.17, 0), (0.24, 0), (0.24, 0.27)], 0.016, m["brass"], frame=tilt @ Matrix.Translation((0, 0, 0.03)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    b.tube([tilt @ Vector((0, 0.24, 0.04)), tilt @ Vector((0, 0.28, 0.16)), tilt @ Vector((0, 0.24, 0.3))], 0.012, m["brass"], segments=8)
    b.build(coll, recalc=True)


def steps(coll, m):
    """10: six broad steps up to the mole, with iron handrails."""
    b = Batch("Hbr_Steps")
    rise, run = UPPER / STEPS, 0.32
    x0, x1 = MOLE_X0 + 0.42, MOLE_X1 - 0.55
    for i in range(STEPS):
        n = 4
        for k in range(n):
            w = (x1 - x0) / n
            y0 = STEP_Y + i * run
            depth = (STEPS - i) * run
            b.box((x0 + (k + 0.5) * w, y0 + 0.21, (i + 1) * rise - rise / 2), (w - 0.01, 0.42, rise), m["edge"])
            if k == 0:
                b.box(((x0 + x1) / 2, y0 + 0.1 + depth / 2, (i + 0.5) * rise - 0.02), (x1 - x0, depth, rise - 0.03), m["wall"], tint=(1, 1, 1))
    top = STEP_Y + STEPS * run
    for x in (x0 + 0.35, x1 - 0.35, (x0 + x1) / 2):
        post = [(x, STEP_Y - 0.25, 0.0), (x, top + 0.15, UPPER)]
        for p in post:
            b.lathe(p, [(0.07, 0), (0.07, 0.03), (0.026, 0.06), (0.022, 0.85), (0.045, 0.9), (0.045, 0.95), (0.001, 1.0)], m["black"], segments=14)
        b.rod((x, STEP_Y - 0.25, 0.9), (x, top + 0.15, UPPER + 0.9), 0.022, m["brass"], segments=10)
        b.rod((x, STEP_Y - 0.25, 0.45), (x, top + 0.15, UPPER + 0.45), 0.012, m["black"], segments=8)
        b.tube([(x, STEP_Y - 0.25, 0.9), (x, STEP_Y - 0.48, 0.86), (x, STEP_Y - 0.52, 0.74), (x, STEP_Y - 0.42, 0.7)], 0.02, m["brass"], segments=8)
    for i, (x, mat) in enumerate(((x0 + 0.95, "blue"), (x1 - 0.9, "red"))):  # painted jars at the foot
        b.lathe((x, STEP_Y - 0.5, 0), [(0.14, 0), (0.24, 0.16), (0.27, 0.34), (0.2, 0.54), (0.12, 0.62), (0.15, 0.68), (0.13, 0.68), (0.1, 0.62), (0.001, 0.6)], m["terracotta"], segments=32)
        b.lathe((x, STEP_Y - 0.5, 0.3), [(0.267, -0.06), (0.273, 0.04), (0.262, 0.1)], m[mat], segments=32, cap=False)
    b.build(coll, bevel=0.01)


def eye(b, f, m, s):
    b.cyl((0, 0, 0), 0.12, 0.12, 0.012, m["white"], frame=f, segments=22)
    b.cyl((0.012 * s, 0, 0.008), 0.065, 0.065, 0.012, m["blue"], frame=f, segments=18)
    b.cyl((0.012 * s, 0, 0.014), 0.034, 0.034, 0.012, m["black"], frame=f, segments=14)


def lateen(coll, m):
    """11: a small lateen-rigged boat tied up at the mole, sail drying."""
    x, y = 7.55, 11.6
    b = Batch("Hbr_Lateen")
    f = Matrix.Translation((x, y, SEA - 0.32)) @ Matrix.Rotation(PI / 2, 4, 'Z')
    stripes = [m["tar"], m["red"], m["red"], m["white"], m["blue"], m["blue"], m["yellow"], m["turquoise"]]
    section = boats.hull(b, f, 6.2, 2.0, 1.05, stripes, m["wood"], m["oak"], m["oak"], strakes=9, seats=3)
    for s in (-1, 1):
        p = Vector(section(0.8, 0.82, 0.03))
        q = Vector(section(0.84, 0.82, 0.03))
        d = (q - p).normalized()
        side = Vector((-d.y, d.x, 0)).normalized()
        g = Matrix.Translation((p.x, s * p.y, p.z)) @ Matrix((( d.x, 0, side.x, 0), (s * d.y, 0, s * side.y, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        eye(b, g, m, 1)
    b.box((-0.6, 0, 0.36), (3.6, 1.25, 0.04), m["wood"], frame=f)  # floor
    b.box((2.05, 0, 1.0), (1.5, 1.16, 0.05), m["wood"], frame=f)
    mast = Vector((0.75, 0, 0.3))
    b.rod(mast, (0.95, 0, 5.3), 0.075, m["oak"], frame=f, segments=12, top=0.045)
    b.sphere((0.952, 0, 5.36), (0.07, 0.07, 0.07), m["red"], frame=f, segments=12)
    # the long yard and its three-cornered sail
    low, high = Vector((3.0, 0.18, 1.7)), Vector((-1.9, 0.18, 6.9))
    b.tube([low, low.lerp(high, 0.33) + Vector((0.06, 0, -0.08)), low.lerp(high, 0.66) + Vector((0.05, 0, -0.06)), high], [0.03, 0.05, 0.045, 0.02], m["oak"], frame=f, segments=9)
    clew = Vector((-2.5, 0.18, 1.75))
    bands = 9

    def sail(u, v):  # u along the yard, v towards the clew
        p = low.lerp(high, u * 0.985 + 0.008)
        q = p.lerp(clew, v)
        belly = 0.62 * math.sin(PI * min(1, v * 1.02)) ** 0.9 * math.sin(PI * min(1, u * 0.95 + 0.05)) ** 0.7
        return Vector((q.x, q.y + belly + 0.012 * math.sin(v * 26) * (1 - v), q.z - 0.07))
    for k in range(bands):
        mat = m["cream_cloth"] if k in (2, 6) else m["sail"]
        b.sheet(lambda u, v, k=k: sail((k + u) / bands, v), 3, 22, mat, frame=f)
    for i in range(16):
        p = low.lerp(high, (i + 0.5) / 16)
        b.torus(p - Vector((0, 0, 0.02)), 0.055, 0.007, m["rope"], rot=(PI / 2, 0.8, 0), frame=f, segments=12, ring=4)
    b.rod((0.95, 0, 5.2), low.lerp(high, 0.5), 0.012, m["rope"], frame=f, segments=5)
    b.tube([clew, (-2.7, 0.1, 1.35), (-2.85, 0, 1.05)], 0.012, m["rope"], frame=f, segments=5)
    for s in (-1, 1):
        b.rod((0.94, 0, 4.9), (0.2, s * 0.98, 1.12), 0.01, m["rope"], frame=f, segments=5)
    # rudder, oars, basket, fenders and lines
    b.box((-3.2, 0, 0.62), (0.3, 0.045, 1.25), m["red"], frame=f, rot=(0, -0.1, 0))
    b.rod((-3.2, 0, 1.25), (-2.35, 0.12, 1.32), 0.026, m["oak"], frame=f, segments=8)
    boats.oar(b, f @ Matrix.Translation((-2.1, -0.52, 0.85)) @ Matrix.Rotation(-0.05, 4, 'Y'), 3.0, m["oak"], m["yellow"])
    rope_coil(b, m, tuple(f @ Vector((2.0, 0.05, 1.02))), 0.2, 4)
    for dx in (-1.6, 0.6):
        b.sphere((dx, -1.02, 0.82), (0.13, 0.12, 0.17), m["rope"], frame=f, segments=14)
        b.rod((dx, -1.0, 1.0), (dx, -0.95, 1.25), 0.01, m["rope"], frame=f, segments=5)
    for by in (8.9, 14.2):
        b.lathe((MOLE_X0 + 0.55, by, UPPER), [(0.2, 0), (0.2, 0.05), (0.125, 0.09), (0.115, 0.32), (0.19, 0.4), (0.19, 0.46), (0.1, 0.52), (0.001, 0.53)], m["black"], segments=24)
        for i in range(3):
            b.torus((MOLE_X0 + 0.55, by, UPPER + 0.15 + i * 0.045), 0.145, 0.02, m["rope"], segments=22, ring=6)
        e = f @ Vector((2.85 if by > 11 else -2.9, -0.4, 1.16))
        b.tube([(MOLE_X0 + 0.42, by, UPPER + 0.2), (MOLE_X0 - 0.05, (by + e.y) / 2 + 0.1, 0.45), tuple(e)], 0.018, m["rope"], segments=6)
    b.build(coll)


def telescope(coll, m):
    """12: a coin telescope looking out to sea."""
    x, y = 14.05, 12.6
    b = Batch("Hbr_Telescope")
    b.lathe((x, y, UPPER), [(0.4, 0), (0.4, 0.12), (0.36, 0.15), (0.0, 0.15)], m["edge"], segments=32)
    b.lathe((x, y, UPPER + 0.15), [(0.2, 0), (0.2, 0.04), (0.11, 0.1), (0.075, 0.2), (0.065, 0.85), (0.1, 0.92), (0.1, 0.98), (0.06, 1.02), (0.06, 1.08)], m["blue"], segments=28)
    f = Matrix.Translation((x, y, UPPER + 1.42)) @ Matrix.Rotation(0.5, 4, 'Z') @ Matrix.Rotation(0.05, 4, 'Y')  # looks along +x
    for s in (-1, 1):
        b.box((0, s * 0.15, -0.09), (0.09, 0.03, 0.26), m["blue"], frame=f)
        b.cyl((0, s * 0.175, 0), 0.05, 0.05, 0.035, m["brass"], rot=(PI / 2, 0, 0), frame=f, segments=18)
    b.box((0, 0, -0.22), (0.12, 0.33, 0.04), m["blue"], frame=f)
    prof = [(0.05, -0.46), (0.062, -0.44), (0.062, -0.36), (0.075, -0.34), (0.09, -0.26), (0.105, -0.22), (0.112, 0.2), (0.135, 0.24), (0.14, 0.46), (0.15, 0.47), (0.15, 0.51), (0.128, 0.51), (0.12, 0.44), (0.001, 0.44)]
    b.lathe((0, 0, 0), prof[:4], m["black"], rot=(0, PI / 2, 0), frame=f, segments=32, cap=True)
    b.lathe((0, 0, 0), prof[3:8], m["steel"], rot=(0, PI / 2, 0), frame=f, segments=36, cap=False)
    b.lathe((0, 0, 0), prof[7:12], m["blue"], rot=(0, PI / 2, 0), frame=f, segments=36, cap=False)
    b.lathe((0, 0, 0), prof[11:], m["pane"], rot=(0, PI / 2, 0), frame=f, segments=36, cap=False)
    for px in (-0.22, 0.0, 0.2):
        b.lathe((px, 0, 0), [(0.114, -0.014), (0.121, 0), (0.114, 0.014)], m["brass"], rot=(0, PI / 2, 0), frame=f, segments=36, cap=False)
    b.box((-0.05, 0, 0.16), (0.16, 0.11, 0.1), m["red"], frame=f)  # coin box
    b.box((-0.05, 0, 0.215), (0.05, 0.008, 0.012), m["black"], frame=f)
    b.rod((-0.3, 0.11, -0.04), (-0.44, 0.2, -0.2), 0.013, m["black"], frame=f, segments=8)
    b.sphere((-0.45, 0.205, -0.21), (0.028, 0.028, 0.028), m["red"], frame=f, segments=12)
    b.build(coll, bevel=0.004)


def lifebuoy(coll, m):
    """13: the rescue post, a lifebuoy under a little roof."""
    x, y = 9.95, 16.9
    f = frame((x, y, UPPER), 0.95)  # faces local -y
    b = Batch("Hbr_RescuePost")
    for s in (-1, 1):
        for i in range(9):
            b.box((s * 0.52, 0, 0.13 + i * 0.26), (0.1, 0.1, 0.26), m["red" if i % 2 else "white"], frame=f, tint=(1, 1, 1))
        b.box((s * 0.52, 0, 0.05), (0.22, 0.22, 0.1), m["edge"], frame=f)
    for i in range(6):
        b.box((0, 0.02, 0.98 + i * 0.2), (0.96, 0.03, 0.19), m["white"], frame=f)
    for s in (-1, 1):
        b.box((0, s * 0.17, 2.42), (1.42, 0.42, 0.035), m["red"], frame=f, rot=(-s * 0.55, 0, 0))
    b.box((0, 0, 2.52), (1.44, 0.07, 0.05), m["white"], frame=f)
    for s in (-1, 1):
        b.prism([(-0.28, 0), (0.28, 0), (0, 0.18)], 0.03, m["white"], center=(s * 0.55, 0, 2.31), rot=(PI / 2, 0, PI / 2), frame=f)
    b.rod((-0.3, -0.07, 2.02), (0.3, -0.07, 2.02), 0.018, m["steel"], frame=f, segments=8)
    b.rod((-0.68, -0.1, 0.05), (-0.62, -0.03, 2.75), 0.02, m["oak"], frame=f, segments=8)  # boathook
    b.tube([(-0.62, -0.03, 2.75), (-0.615, -0.03, 2.9), (-0.56, -0.03, 2.92), (-0.54, -0.03, 2.84)], [0.016, 0.014, 0.01, 0.005], m["steel"], frame=f, segments=7)
    for i in range(7):  # the line, hung in loops
        r = 0.13 + 0.006 * i
        b.torus((0.0, -0.05 - 0.013 * i, 0.98), r, 0.011, m["rope"], rot=(PI / 2, 0, 0), frame=f, segments=26, ring=5)
    b.rod((0, 0, 1.12), (0, -0.16, 1.13), 0.014, m["steel"], frame=f, segments=7)
    b.build(coll, bevel=0.004)
    parts = models.place(coll, "Hbr_Lifebuoy", "lifebuoy", (0, 0, 0), 0, tris=4200, metal=0.0)
    from mathutils import Vector as V
    pts = [o.matrix_world @ v.co for o in parts for v in o.data.vertices]
    lo = V([min(p[i] for p in pts) for i in range(3)])
    hi = V([max(p[i] for p in pts) for i in range(3)])
    size, mid = hi - lo, (lo + hi) / 2
    thin = min(range(3), key=lambda i: size[i])
    turn = {0: Matrix.Rotation(PI / 2, 4, 'Z'), 1: Matrix.Identity(4), 2: Matrix.Rotation(PI / 2, 4, 'X')}[thin]
    k = 0.84 / max(size)
    for o in parts:
        o.matrix_world = f @ Matrix.Translation((0, -0.13, 1.62)) @ turn @ Matrix.Scale(k, 4) @ Matrix.Translation(-mid) @ o.matrix_world


def lighthouse(coll, m):
    """14: the lighthouse, red and white, its lamp already lit."""
    x, y = 14.0, 20.6
    z = UPPER
    b = Batch("Hbr_Lighthouse")
    g = Batch("Hbr_LighthouseGlass")
    b.lathe((x, y, z), [(2.0, 0), (2.0, 0.2), (1.95, 0.24), (1.85, 0.24), (1.85, 0.44), (1.8, 0.48), (0.0, 0.48)], m["edge"], segments=8, smooth=False, rot=(0, 0, PI / 8))
    base, height, r0, r1 = z + 0.48, 7.6, 1.5, 0.98

    def r(t):
        return r1 + (r0 - r1) * (1 - t) ** 1.5
    bands = 7
    for i in range(bands):
        t0, t1 = i / bands, (i + 1) / bands
        b.lathe((x, y, base), [(r(t0 + (t1 - t0) * k / 4), height * (t0 + (t1 - t0) * k / 4)) for k in range(5)], m["plaster_white" if i % 2 == 0 else "red"], segments=48, cap=False, tint=(1, 1, 1))
    b.lathe((x, y, base), [(r0 + 0.07, 0), (r0 + 0.07, 0.3), (r0, 0.36)], m["edge"], segments=48, cap=False)
    # door facing the mole (west by south), with a hood
    a = math.atan2(-0.62, -1)
    d = Vector((math.cos(a), math.sin(a), 0))
    f = Matrix.Translation(Vector((x, y, base)) + d * (r0 - 0.06)) @ Matrix.Rotation(a - PI / 2, 4, 'Z')  # local +y points out
    b.box((0, 0.04, 1.0), (0.98, 0.2, 2.0), m["door_green"], frame=f)
    for s in (-1, 1):
        b.box((s * 0.58, 0.06, 1.02), (0.2, 0.3, 2.04), m["edge"], frame=f)
        b.box((s * 0.24, 0.155, 0.55), (0.34, 0.03, 0.62), m["door_green"], frame=f)
        b.box((s * 0.24, 0.155, 1.4), (0.34, 0.03, 0.72), m["door_green"], frame=f)
    for i in range(9):
        q = PI * (i + 0.5) / 9
        b.box((math.cos(q) * 0.6, 0.06, 2.04 + math.sin(q) * 0.6), (0.22, 0.32, 0.23), m["edge"], frame=f, rot=(0, -q, 0))
    b.cyl((0, 0.02, 2.04), 0.5, 0.5, 0.14, m["pane"], rot=(PI / 2, 0, 0), frame=f, segments=28)
    b.sphere((0.36, 0.2, 1.0), (0.035, 0.035, 0.035), m["brass"], frame=f, segments=12)
    b.box((0, 0.42, -0.36), (1.5, 0.5, 0.24), m["edge"], frame=f)
    for t, da in ((0.42, 0.1), (0.66, 0.5), (0.42, 2.0), (0.68, -1.4)):  # small windows climbing round
        q = a + da
        w = Matrix.Translation(Vector((x, y, base + height * t)) + Vector((math.cos(q), math.sin(q), 0)) * (r(t) - 0.03)) @ Matrix.Rotation(q - PI / 2, 4, 'Z')
        b.box((0, 0.0, 0), (0.5, 0.14, 0.78), m["edge"], frame=w)
        b.box((0, 0.05, 0), (0.32, 0.08, 0.6), m["pane"], frame=w)
        b.box((0, 0.08, 0), (0.03, 0.05, 0.6), m["white"], frame=w)
        b.box((0, 0.08, 0), (0.32, 0.05, 0.03), m["white"], frame=w)
    # gallery
    top = base + height
    b.lathe((x, y, top - 0.35), [(r1, 0), (r1 + 0.12, 0.12), (r1 + 0.16, 0.2), (1.62, 0.33), (1.62, 0.43), (0.0, 0.43)], m["edge"], segments=48)
    deck = top + 0.08
    n = 28
    for i in range(n):
        q = 2 * PI * i / n
        b.rod((x + math.cos(q) * 1.52, y + math.sin(q) * 1.52, deck), (x + math.cos(q) * 1.52, y + math.sin(q) * 1.52, deck + 0.95), 0.014, m["black"], segments=6)
    for zz, th in ((0.95, 0.026), (0.5, 0.014), (0.12, 0.014)):
        b.torus((x, y, deck + zz), 1.52, th, m["black"], segments=56, ring=6)
    # lantern room
    b.lathe((x, y, deck), [(0.9, 0), (0.9, 0.42), (0.95, 0.45), (0.95, 0.5)], m["red"], segments=12, smooth=False)
    for i in range(12):
        q = 2 * PI * i / 12
        p = Vector((x + math.cos(q) * 0.9, y + math.sin(q) * 0.9, 0))
        b.rod(p + Vector((0, 0, deck + 0.48)), p + Vector((0, 0, deck + 1.75)), 0.024, m["black"], segments=6)
    g.lathe((x, y, deck + 0.5), [(0.89, 0), (0.89, 1.25)], m["glass"], segments=12, smooth=False, cap=False)
    lens = [(0.2, 0.0)] + [(0.22 + 0.2 * math.sin(PI * (i + 0.5) / 9) + (0.05 if i % 2 else 0), 0.06 + i * 0.105) for i in range(9)] + [(0.2, 1.0)]
    g.lathe((x, y, deck + 0.62), lens, m["lens"], segments=28, smooth=False, cap=False)
    b.lathe((x, y, deck + 0.42), [(0.24, 0), (0.24, 0.2), (0.0, 0.2)], m["brass"], segments=24)
    b.sphere((x, y, deck + 1.12), (0.15, 0.15, 0.24), m["beacon"], segments=18)
    b.lathe((x, y, deck + 1.72), [(1.08, 0), (1.1, 0.05), (0.98, 0.1), (0.86, 0.3), (0.58, 0.56), (0.2, 0.72), (0.13, 0.76), (0.13, 0.9), (0.18, 0.94), (0.18, 1.0), (0.02, 1.12)], m["red"], segments=36)
    b.rod((x, y, deck + 2.8), (x, y, deck + 3.55), 0.02, m["black"], segments=7)
    b.box((x + 0.05, y, deck + 3.3), (0.66, 0.015, 0.03), m["black"])
    b.prism([(-0.12, -0.09), (0.14, 0), (-0.12, 0.09)], 0.015, m["brass"], center=(x + 0.42, y, deck + 3.3), rot=(PI / 2, 0, 0))
    b.build(coll, bevel=0.0)
    g.build(coll, nocollide=True)
    point_light(coll, "Hbr_BeaconLight", (x, y, deck + 1.12), 160, (1.0, 0.8, 0.5), radius=0.2)
    p = f @ Vector((0, 0.75, 2.75))
    point_light(coll, "Hbr_DoorLight", p, 22, (1.0, 0.66, 0.34), radius=0.1)
    return (x, y, deck + 1.12)


def diving_bell(coll, m):
    """15, the way on: an iron diving bell hung from its davit, door open."""
    x, y = 8.75, 21.7
    z = UPPER
    b = Batch("Hbr_DivingBell")
    yaw = -0.62  # the doorway looks south-east, to the walker
    gap = 0.44
    prof = [(1.02, 0.0), (1.05, 0.04), (1.05, 0.16), (1.0, 0.2), (0.99, 1.35), (0.94, 1.62), (0.8, 1.87), (0.56, 2.05), (0.28, 2.13), (0.02, 2.15)]
    lift = z + 0.16

    def shell(u, v, inset=0.0, lo=0, hi=len(prof) - 1, a0=gap, a1=2 * PI - gap):
        t = lo + (hi - lo) * v
        i = min(int(t), len(prof) - 2)
        k = t - i
        rr = prof[i][0] * (1 - k) + prof[i + 1][0] * k
        zz = prof[i][1] * (1 - k) + prof[i + 1][1] * k
        a = yaw + a0 + (a1 - a0) * u
        rr = max(0.01, rr - inset)
        return x + math.cos(a) * rr, y + math.sin(a) * rr, lift + zz - inset * (0.8 if t > 5 else 0)
    # the wall with its doorway, then the closed dome
    b.grid(lambda u, v: shell(u, v, 0, 0, 5), 56, 10, m["copper"], tint=(1, 1, 1))
    b.grid(lambda u, v: shell(1 - u, v, 0.05, 0, 5), 56, 10, m["verdigris"], tint=(0.8, 0.8, 0.8))
    b.grid(lambda u, v: shell(u, v, 0, 5, 9, 0, 2 * PI), 64, 14, m["copper"], tint=(1, 1, 1))
    b.grid(lambda u, v: shell(1 - u, v, 0.05, 5, 9, 0, 2 * PI), 64, 14, m["verdigris"], tint=(0.8, 0.8, 0.8))
    for s in (-1, 1):  # door jambs and head
        a = yaw + s * gap
        b.rod((x + math.cos(a) * 1.0, y + math.sin(a) * 1.0, lift), (x + math.cos(a) * 0.965, y + math.sin(a) * 0.965, lift + 1.64), 0.045, m["brass"], segments=10)
    b.tube([Vector(shell(0, 1, 0.0, 0, 5, -gap + 2 * gap * k / 8)) for k in range(9)], 0.045, m["brass"], segments=10)
    for zz, rr in ((0.1, 1.06), (1.36, 1.0)):  # riveted bands
        n = 46
        for i in range(n):
            a = yaw + gap + 0.06 + (2 * PI - 2 * gap - 0.12) * i / (n - 1)
            b.sphere((x + math.cos(a) * rr, y + math.sin(a) * rr, lift + zz), (0.021, 0.021, 0.021), m["brass"], segments=8)
    for i in range(48):
        a = 2 * PI * i / 48
        b.sphere((x + math.cos(a) * 0.945, y + math.sin(a) * 0.945, lift + 1.66), (0.019, 0.019, 0.019), m["brass"], segments=8)
    for da in (1.25, PI, -1.25):  # portholes
        a = yaw + da
        h = Matrix.Translation((x + math.cos(a) * 0.975, y + math.sin(a) * 0.975, lift + 0.98)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(PI / 2, 4, 'Y')
        b.torus((0, 0, 0.03), 0.235, 0.042, m["brass"], frame=h, segments=36, ring=10)
        b.cyl((0, 0, 0.01), 0.21, 0.21, 0.02, m["pane"], frame=h, segments=30)
        for k in range(8):
            q = k * PI / 4
            b.sphere((math.cos(q) * 0.235, math.sin(q) * 0.235, 0.07), (0.018, 0.018, 0.014), m["black"], frame=h, segments=8)
    # inside: a ring bench, a lamp, a grating
    for i in range(12):
        a = yaw + 0.95 + (2 * PI - 1.9) * (i + 0.5) / 12
        b.box((x + math.cos(a) * 0.76, y + math.sin(a) * 0.76, lift + 0.45), (0.32, 0.36, 0.045), m["oak"], rot=(0, 0, a))
    for i in range(9):
        b.box((x, y - 0.8 + i * 0.2, lift + 0.03), (2 * math.sqrt(max(0.05, 0.96 ** 2 - (-0.8 + i * 0.2) ** 2)), 0.13, 0.035), m["wood"])
    b.sphere((x, y, lift + 1.72), (0.085, 0.085, 0.11), m["lamp"], segments=16)
    b.rod((x, y, lift + 1.8), (x, y, lift + 2.08), 0.02, m["black"], segments=7)
    point_light(coll, "Hbr_BellLight", (x, y, lift + 1.45), 60, (1.0, 0.72, 0.4), radius=0.1)
    # crown, chain, davit
    b.lathe((x, y, lift + 2.12), [(0.3, 0), (0.28, 0.07), (0.1, 0.12), (0.08, 0.2)], m["brass"], segments=28)
    b.torus((x, y, lift + 2.4), 0.12, 0.032, m["black"], rot=(PI / 2, 0, 0.6), segments=26, ring=8)
    foot = Vector((9.55, 23.55, z))
    top = z + 4.55
    b.lathe(foot, [(0.4, 0), (0.4, 0.1), (0.24, 0.16), (0.2, 0.5)], m["black"], segments=28)
    over = Vector((x, y, top))
    b.tube([foot, foot + Vector((0, 0, 2.9)), foot + Vector((0, 0, 3.7)) + (over - foot).to_2d().to_3d() * 0.1, foot + Vector((0, 0, 4.35)) + (over - foot).to_2d().to_3d() * 0.42, over + Vector((0, 0, 0.02))],
           [0.13, 0.12, 0.115, 0.1, 0.075], m["iron"], segments=16)
    b.cyl(over - Vector((0, 0, 0.1)), 0.13, 0.13, 0.07, m["black"], rot=(PI / 2, 0, 0.4), segments=22)
    zz = lift + 2.52
    k = 0
    while zz < top - 0.15:  # chain links
        b.torus((x, y, zz), 0.052, 0.014, m["black"], rot=(PI / 2, 0, 0.6 + (PI / 2 if k % 2 else 0)), segments=14, ring=5)
        zz += 0.083
        k += 1
    pts = [Vector((x + 0.1, y + 0.1, lift + 2.2)), Vector((x + 0.55, y + 0.8, lift + 2.35)), Vector((x + 1.0, y + 1.5, lift + 1.2)), Vector((x + 1.6, y + 1.75, z + 0.07)), Vector((x + 2.1, y + 1.45, z + 0.06)), Vector((x + 2.55, y + 1.5, z + 0.35))]
    b.tube([a.lerp(c, t / 4) for a, c in zip(pts, pts[1:]) for t in range(4)] + [pts[-1]], 0.032, m["red"], segments=9)  # air hose
    # the air pump: a box with a flywheel
    p = frame((x + 2.75, y + 1.4, z), 0.25)
    b.box((0, 0, 0.4), (0.62, 0.5, 0.7), m["door_blue"], frame=p)
    b.box((0, 0, 0.77), (0.7, 0.58, 0.05), m["oak"], frame=p)
    for s in (-1, 1):
        b.lathe((s * 0.14, 0, 0.79), [(0.07, 0), (0.07, 0.24), (0.03, 0.27), (0.02, 0.4)], m["brass"], frame=p, segments=20)
    b.torus((0, -0.33, 0.62), 0.34, 0.026, m["red"], rot=(PI / 2, 0, 0), frame=p, segments=40, ring=8)
    for i in range(6):
        a = i * PI / 3
        b.rod((0, -0.33, 0.62), (math.cos(a) * 0.34, -0.33, 0.62 + math.sin(a) * 0.34), 0.014, m["red"], frame=p, segments=6)
    b.rod((0, -0.38, 0.62), (0, 0, 0.62), 0.03, m["steel"], frame=p, segments=10)
    # name plate over the door
    h = Matrix.Translation((x + math.cos(yaw) * 0.99, y + math.sin(yaw) * 0.99, lift + 1.78)) @ Matrix.Rotation(yaw + PI / 2, 4, 'Z') @ Matrix.Rotation(-0.42, 4, 'X')
    b.box((0, 0, 0), (0.78, 0.03, 0.2), m["brass"], frame=h)
    b.decal((0, -0.0165, 0), (0.74, 0.165), m["bell_sign"], rot=(PI / 2, 0, 0), frame=h)
    b.build(coll, recalc=False)


def afloat(coll, m):
    """Dinghies in the basin, a buoy, and a ship at anchor in the bay."""
    b = Batch("Hbr_Dinghies")
    for x, y, yaw, colours in ((-10.8, 2.4, 0.15, ("blue", "white")), (0.2, 2.3, -0.2, ("yellow", "white")), (-5.6, 5.4, 2.6, ("turquoise", "red")), (3.0, 7.4, 1.3, ("red", "white")), (-13.5, 7.5, 0.7, ("white", "blue"))):
        f = Matrix.Translation((x, y, SEA - 0.16)) @ Matrix.Rotation(yaw, 4, 'Z')
        boats.hull(b, f, 3.4, 1.3, 0.55, [m[colours[0]]] * 4 + [m[colours[1]], m[colours[0]]], m["wood"], m["oak"], m["oak"])
        boats.oar(b, f @ Matrix.Translation((-1.1, 0.2, 0.46)), 2.1, m["oak"], m["white"])
        boats.oar(b, f @ Matrix.Translation((-1.1, -0.18, 0.46)), 2.1, m["oak"], m["white"])
    b.build(coll, nocollide=True)
    for o in models.place(coll, "Hbr_Ship", "dutch_ship_medium", (-30, 74, SEA - 1.6), 0.7, height=24, tris=26000) + models.place(coll, "Hbr_Buoy", "lateral_sea_marker", (24, 33, SEA - 0.7), 0, height=3.6, tris=3000):
        o["loci_nocollide"] = True


def build(coll, m):
    sundial(coll, m)
    steps(coll, m)
    lateen(coll, m)
    telescope(coll, m)
    lifebuoy(coll, m)
    lighthouse(coll, m)
    diving_bell(coll, m)
    afloat(coll, m)
