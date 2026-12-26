"""Platform A: gate, clock, luggage, chestnuts, telephone, Christmas tree;
and the footbridge that leads away from it."""
import math

from mathutils import Matrix, Vector

from common import A0, A1, B0, B1, EAST, LAMP, PI, WEST, rng
from fittings import lamp_post
from loci_build import Batch, Foliage, place, point_light
from loci_build.batch import frame

WHITE = (0.82, 0.85, 0.9)


def platforms(coll, m):
    b = Batch("Stn_Platforms")
    mid, w = (WEST + EAST) / 2, EAST - WEST
    for y0, y1, edge, s in ((A0, A1, A1, 1), (B0, B1, B0, -1)):
        b.box((mid, (y0 + y1) / 2, -0.14), (w, y1 - y0, 0.28), m["paving"], tint=(1, 1, 1))
        b.box((mid, edge - s * 0.1, -0.6), (w, 0.2, 0.75), m["ashlar"], tint=(0.8, 0.8, 0.8))
        n = int(w / 0.95)
        for i in range(n):  # coping stones
            b.box((WEST + w * (i + 0.5) / n, edge - s * 0.22, -0.045), (w / n - 0.014, 0.5, 0.11), m["edge"])
        b.box((mid, edge - s * 0.56, 0.0035), (w, 0.07, 0.007), m["white"], tint=(1, 1, 1))
    for x in (WEST, EAST):
        for y0, y1 in ((A0, A1), (B0, B1)):
            b.box((x, (y0 + y1) / 2, -0.55), (0.12, y1 - y0, 0.85), m["ashlar"])
    b.build(coll, bevel=0.012)

    # snow swept into banks along the back and round the posts
    b = Batch("Stn_SnowBanks")

    def bank(x0, x1, y, side, h=0.42, d=0.9):
        def surface(u, v):
            x = x0 + (x1 - x0) * u
            e = min(u, 1 - u) * (x1 - x0)
            k = (0.7 + 0.35 * math.sin(x * 1.3) * math.sin(x * 0.47 + y)) * min(1, e / 0.7) ** 0.6
            return (x, y + side * d * v * (0.8 + 0.25 * math.sin(x * 2.1)), h * k * (1 - v) ** 1.5 * (1 + 0.15 * math.sin(x * 5 + v * 9)) + 0.012 * (1 - v))
        b.grid(surface, int((x1 - x0) * 5), 9, m["snow"], tint=(1, 1, 1))
    bank(3.9, 11.4, A0, 1, 0.6, 1.0)
    bank(WEST + 0.2, 11.2, B1, -1, 0.62, 1.1)
    bank(11.4, EAST, B1, -1, 0.4, 0.7)
    bank(11.4, EAST, A0, 1, 0.4, 0.6)
    b.build(coll, nocollide=True)

    # fence behind platform B, wall behind platform A's open end
    b = Batch("Stn_Fence")
    n = int((EAST - WEST) / 0.17)
    for i in range(n):
        x = WEST + 0.1 + i * 0.17
        h = 1.12
        b.prism([(-0.05, 0), (0.05, 0), (0.05, h - 0.09), (0, h), (-0.05, h - 0.09)], 0.025, m["planks"], center=(x, B1 + 0.05, 0), rot=(PI / 2 + rng.uniform(-0.015, 0.015), 0, 0))
    for z in (0.32, 0.85):
        b.box((mid, B1 + 0.1, z), (w, 0.06, 0.1), m["planks"])
    b.box(((3.7 + EAST) / 2, A0 - 0.15, 0.55), (EAST - 3.7, 0.3, 1.5), m["brick"], tint=(1, 1, 1))
    b.box(((3.7 + EAST) / 2, A0 - 0.15, 1.34), (EAST - 3.7, 0.42, 0.1), m["edge"])
    b.pillow(((3.7 + EAST) / 2, A0 - 0.15, 1.38), (EAST - 3.7, 0.44, 0.26), m["snow"], nu=60)
    b.build(coll)


def gate(coll, m):
    """1: iron gates between stone piers across the west end of the platform."""
    x, ym = -15.4, (A0 + A1) / 2
    b = Batch("Stn_Gate")
    g = Batch("Stn_GateLamps")
    half = 1.62
    for s in (-1, 1):
        y = ym + s * (half + 0.36)
        b.box((x, y, 0.2), (0.86, 0.86, 0.4), m["ashlar"])
        b.box((x, y, 1.6), (0.7, 0.7, 2.5), m["ashlar"])
        b.box((x, y, 2.9), (0.9, 0.9, 0.16), m["edge"])
        b.box((x, y, 3.04), (0.7, 0.7, 0.14), m["edge"])
        b.pillow((x, y, 3.1), (0.8, 0.8, 0.22), m["snow"], seed=s)
        b.lathe((x, y, 3.2), [(0.08, 0), (0.05, 0.05), (0.05, 0.12), (0.17, 0.2), (0.2, 0.32), (0.14, 0.46), (0.03, 0.52), (0.002, 0.6)], m["edge"], segments=24)
        b.box((x, ym + s * (half + 0.36 + 0.68), 0.7), (0.4, 0.52, 1.5), m["ashlar"])
        b.pillow((x, ym + s * (half + 1.04), 1.44), (0.5, 0.56, 0.18), m["snow"], seed=s * 2)
        # bracket lamp on the platform side of each pier
        b.tube([(x + 0.35, y, 2.2), (x + 0.55, y, 2.32), (x + 0.72, y, 2.28)], 0.014, m["iron"], segments=8)
        b.lathe((x + 0.72, y, 2.0), [(0.05, 0), (0.09, 0.03), (0.1, 0.05)], m["iron"], segments=8, smooth=False)
        g.lathe((x + 0.72, y, 2.05), [(0.085, 0), (0.105, 0.17)], m["lamp_glass"], segments=8, smooth=False, cap=False)
        b.lathe((x + 0.72, y, 2.22), [(0.13, 0), (0.05, 0.07), (0.02, 0.11)], m["iron"], segments=8, smooth=False)
        b.sphere((x + 0.72, y, 2.12), (0.03, 0.03, 0.045), m["bulb"], segments=10)
        point_light(coll, f"Stn_GateLamp_{s}", (x + 0.75, y, 2.12), 20, LAMP, radius=0.07)
    # two leaves of wrought iron, ajar
    for s in (-1, 1):
        f = Matrix.Translation((x, ym + s * half, 0)) @ Matrix.Rotation(-s * PI / 2, 4, 'Z')  # local x runs towards the middle
        w = half - 0.02

        def top(u):
            return 2.25 + 0.55 * math.sin(u * PI / 2) ** 1.4
        for z in (0.16, 1.05, 1.18):
            b.box((w / 2, 0, z), (w, 0.03, 0.035), m["black"], frame=f)
        n = 11
        for i in range(n + 1):
            u = i / n
            b.box((w * u, 0, 0.1 + top(u) / 2), (0.04 if i in (0, n) else 0.02, 0.04 if i in (0, n) else 0.02, top(u)), m["black"], frame=f)
            b.lathe((w * u, 0, top(u) + 0.08), [(0.012, 0), (0.03, 0.03), (0.02, 0.08), (0.001, 0.16)], m["gilt"], frame=f, segments=8)
            if i < n and i % 2 == 0:
                b.torus((w * (u + 0.5 / n), 0, 1.115), 0.05, 0.007, m["black"], rot=(PI / 2, 0, 0), frame=f, segments=16, ring=5)
        b.tube([(w * k / 10, 0, top(k / 10)) for k in range(11)], 0.018, m["black"], frame=f, segments=8)
        for cx, cz, r in ((0.5, 1.7, 0.24), (1.08, 1.75, 0.24), (0.8, 0.6, 0.27)):  # scrolls
            pts = [(cx + math.cos(t * 0.42) * r * (1 - t / 19), 0, cz + math.sin(t * 0.42) * r * (1 - t / 19)) for t in range(19)]
            b.tube(pts, 0.011, m["black"], frame=f, segments=6)
    b.build(coll, bevel=0.008)
    g.build(coll, nocollide=True)
    # the world beyond: path and hedge of snow
    b = Batch("Stn_BeyondGate")
    b.box((WEST + 0.2, ym, -0.02), (1.2, 5.3, 0.06), m["snow"])
    wall = x - 1.15  # an old arched passage in the hillside wall
    b.box((wall, ym, 1.7), (0.3, 5.6, 4.2), m["ashlar"], tint=(1, 1, 1))
    arch = [(math.cos(PI * i / 16) * 1.15, 1.55 + math.sin(PI * i / 16) * 1.15) for i in range(17)] + [(-1.15, 0), (1.15, 0)]
    b.prism(arch, 0.03, m["dark"], center=(wall + 0.16, ym, 0), rot=(PI / 2, 0, PI / 2))
    for i in range(13):
        a = PI * (i + 0.5) / 13
        b.box((wall + 0.2, ym + math.cos(a) * 1.28, 1.55 + math.sin(a) * 1.28), (0.14, 0.3, 0.3), m["edge"], rot=(a - PI / 2, 0, 0))
    for s in (-1, 1):
        for k in range(5):
            b.box((wall + 0.2, ym + s * 1.28, 0.16 + k * 0.31), (0.14, 0.34 if k % 2 else 0.28, 0.29), m["edge"])
    b.lathe((wall + 0.42, ym, 2.35), [(0.05, 0), (0.09, 0.04), (0.09, 0.24), (0.12, 0.25), (0.02, 0.36)], m["bulb"], segments=8, smooth=False)
    point_light(coll, "Stn_PassageLamp", (wall + 0.62, ym, 2.3), 16, LAMP, radius=0.08)
    b.build(coll)


def post_clock(coll, m):
    """3: a cast-iron post clock with two lit faces. Ten to nine."""
    x, y, z = -6.4, -3.35, 3.05
    b = Batch("Stn_PostClock")
    b.lathe((x, y, 0), [(0.27, 0), (0.27, 0.1), (0.2, 0.15), (0.19, 0.42), (0.13, 0.5), (0.15, 0.56), (0.08, 0.68), (0.068, 1.5), (0.1, 1.55), (0.068, 1.6), (0.058, 2.3), (0.1, 2.38),
                        (0.07, 2.44)], m["iron"], segments=24)
    for s in (-1, 1):
        b.tube([(x, y + s * 0.05, 2.2), (x, y + s * 0.22, 2.3), (x, y + s * 0.3, 2.46), (x, y + s * 0.2, 2.56)], 0.018, m["iron"], segments=8)
    b.cyl((x, y, z), 0.53, 0.53, 0.26, m["iron"], rot=(0, PI / 2, 0), segments=56)
    for s in (-1, 1):
        yaw = s * PI / 2
        b.disc((x + s * 0.134, y, z), 0.49, m["dial"], rot=(PI / 2, 0, yaw))
        b.torus((x + s * 0.13, y, z), 0.51, 0.035, m["brass"], rot=(0, PI / 2, 0), segments=56, ring=10)
        f = frame((x + s * 0.145, y, z), yaw)
        for angle, length, width, d in ((8 * PI / 6 + 50 / 60 * PI / 6, 0.25, 0.04, 0.0), (50 / 60 * 2 * PI, 0.38, 0.025, 0.008)):
            v = Vector((math.sin(angle), 0, math.cos(angle)))
            b.box(v * (length / 2 - 0.05) + Vector((0, -d, 0)), (width, 0.006, length), m["black"], rot=(0, angle, 0), frame=f)
        b.sphere((0, -0.012, 0), (0.03, 0.015, 0.03), m["brass"], frame=f, segments=14)
    b.lathe((x, y, z + 0.52), [(0.14, 0), (0.1, 0.05), (0.04, 0.1), (0.06, 0.16), (0.03, 0.24), (0.002, 0.34)], m["iron"], segments=20)

    def cap(u, v):
        a = PI * (0.17 + 0.66 * u)
        t = abs(2 * v - 1)
        r = 0.55 + 0.1 * (1 - t ** 4) * math.sin(PI * u) ** 0.5
        return (x + (v - 0.5) * 0.36, y + math.cos(a) * r, z + math.sin(a) * r)
    b.grid(cap, 20, 6, m["snow"], tint=(1, 1, 1))
    b.build(coll, bevel=0.004)
    for s in (-1, 1):
        point_light(coll, f"Stn_ClockGlow_{s}", (x + s * 0.5, y, z), 8, (1.0, 0.85, 0.6), radius=0.2)


def luggage(coll, m):
    """4: a four-wheeled barrow piled with trunks and suitcases."""
    x, y = -1.6, -3.9
    b = Batch("Stn_Luggage")
    f = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(0.22, 4, 'Z')
    for i in range(6):
        b.box((0, -0.36 + i * 0.145, 0.52), (1.9, 0.135, 0.04), m["wood"], frame=f)
    for s in (-1, 1):
        b.box((0, s * 0.42, 0.46), (1.95, 0.06, 0.09), m["red"], frame=f)
        b.box((s * 0.94, 0, 0.46), (0.06, 0.84, 0.09), m["red"], frame=f)
        for t in (-1, 1):
            c = Vector((t * 0.62, s * 0.47, 0.24))
            b.torus(c, 0.21, 0.022, m["black"], rot=(PI / 2, 0, 0), frame=f, segments=32, ring=8)
            b.torus(c, 0.185, 0.014, m["red"], rot=(PI / 2, 0, 0), frame=f, segments=32, ring=6)
            b.cyl(c, 0.045, 0.045, 0.09, m["black"], rot=(PI / 2, 0, 0), frame=f, segments=14)
            for k in range(8):
                a = k * PI / 4
                b.rod(c, c + Vector((math.cos(a), 0, math.sin(a))) * 0.19, 0.011, m["red"], frame=f, segments=6)
    for t in (-1, 1):
        b.rod((t * 0.62, -0.47, 0.24), (t * 0.62, 0.47, 0.24), 0.02, m["black"], frame=f, segments=8)
        b.box((t * 0.62, 0, 0.36), (0.08, 0.6, 0.18), m["black"], frame=f)
    b.tube([(-0.95, 0.3, 0.5), (-1.02, 0.3, 0.9), (-1.05, 0.2, 1.05), (-1.05, -0.2, 1.05), (-1.02, -0.3, 0.9), (-0.95, -0.3, 0.5)], 0.018, m["black"], frame=f, segments=8)

    def trunk(c, size, body, straps, yaw=0.0):
        g = f @ Matrix.Translation(c) @ Matrix.Rotation(yaw, 4, 'Z')
        w, d, h = size
        b.box((0, 0, h * 0.34), (w, d, h * 0.68), m[body], frame=g)
        b.box((0, 0, h * 0.85), (w + 0.012, d + 0.012, h * 0.3), m[body], frame=g)
        for s in (-1, 1):
            b.box((s * w * 0.3, 0, h * 0.5), (0.045, d + 0.03, h + 0.016), m[straps], frame=g)
            for q in (-1, 1):
                for z in (0.02, h - 0.02):
                    b.box((s * (w / 2 - 0.03), q * (d / 2 - 0.03), z), (0.08, 0.08, 0.055), m["brass"], frame=g)
        b.box((0, -d / 2 - 0.008, h * 0.66), (0.09, 0.02, 0.09), m["brass"], frame=g)
        b.tube([(-0.08, -d / 2 - 0.01, h * 0.42), (-0.06, -d / 2 - 0.04, h * 0.4), (0.06, -d / 2 - 0.04, h * 0.4), (0.08, -d / 2 - 0.01, h * 0.42)], 0.01, m[straps], frame=g, segments=6)
    trunk((-0.32, 0.0, 0.54), (1.0, 0.62, 0.5), "case_green", "case_tan")
    trunk((0.6, 0.02, 0.54), (0.62, 0.56, 0.38), "case_tan", "case_dark", 0.08)
    trunk((-0.42, 0.02, 1.05), (0.7, 0.46, 0.24), "case_red", "case_dark", -0.12)
    trunk((0.6, 0.0, 0.93), (0.52, 0.4, 0.2), "case_dark", "case_tan", -0.2)
    # a round hat box and an umbrella
    b.lathe((-0.4, 0.02, 1.3), [(0.17, 0), (0.17, 0.15), (0.18, 0.15), (0.18, 0.21), (0.002, 0.215)], m["gift2"], frame=f, segments=36)
    b.torus((-0.4, 0.02, 1.42), 0.176, 0.007, m["red"], frame=f, segments=36, ring=5)
    b.rod((0.98, -0.2, 0.2), (0.7, -0.34, 1.35), 0.026, m["felt"], frame=f, segments=10, top=0.012)
    b.torus((0.68, -0.35, 1.41), 0.045, 0.009, m["wood"], rot=(PI / 2, 0, 0), frame=f, arc=0.6, segments=18, ring=6)
    b.build(coll, bevel=0.008)
    b = Batch("Stn_LuggageSnow")
    b.pillow(f @ Vector((0.6, 0, 1.135)), (0.5, 0.38, 0.05), m["snow"], yaw=0.02)
    b.build(coll, nocollide=True)
    place(coll, "Stn_Suitcase", "vintage_suitcase", f @ Vector((1.35, -0.45, 0)), yaw=0.9, height=0.45, tris=4000, pick="_01_")


def chestnuts(coll, m, live):
    """5: a chestnut seller's drum stove, pan, paper cones and board."""
    x, y = 2.6, -3.75
    b = Batch("Stn_Chestnuts")
    c = Vector((x, y, 0))
    for i in range(3):
        a = i * 2 * PI / 3 + 0.4
        b.rod(c + Vector((math.cos(a) * 0.36, math.sin(a) * 0.36, 0)), c + Vector((math.cos(a) * 0.26, math.sin(a) * 0.26, 0.34)), 0.025, m["black"], segments=8)
    b.lathe(c, [(0.3, 0.3), (0.36, 0.33), (0.36, 0.86), (0.39, 0.89), (0.39, 0.93), (0.33, 0.93), (0.33, 0.84)], m["drum"], segments=40, cap=False)
    for z in (0.46, 0.72):
        b.torus(c + Vector((0, 0, z)), 0.362, 0.013, m["black"], segments=40, ring=6)
    for i in range(16):  # glowing vents
        a = i * 2 * PI / 16
        b.box(c + Vector((math.cos(a) * 0.358, math.sin(a) * 0.358, 0.59)), (0.014, 0.05, 0.12), m["ember"], rot=(0, 0, a))
    b.lathe(c + Vector((0, 0, 0.82)), [(0.33, 0), (0.2, 0.03), (0.002, 0.04)], m["ember"], segments=30)
    b.lathe(c + Vector((0, 0, 0.94)), [(0.002, 0), (0.36, 0.0), (0.45, 0.09), (0.46, 0.09), (0.37, 0.012), (0.002, 0.012)], m["black"], segments=40, cap=False)
    b.tube([c + Vector((0.44, 0.0, 1.02)), c + Vector((0.7, 0.05, 1.08)), c + Vector((0.95, 0.09, 1.1))], [0.016, 0.014, 0.018], m["wood"], segments=8)
    for _ in range(95):
        a, r = rng.uniform(0, 2 * PI), math.sqrt(rng.random()) * 0.33
        s = rng.uniform(0.024, 0.034)
        b.sphere(c + Vector((math.cos(a) * r, math.sin(a) * r, 0.972 + rng.uniform(0, 0.03))), (s, s * 0.9, s * 0.75), m["chestnut"], rot=(rng.uniform(-1, 1), rng.uniform(-1, 1), 0),
                 segments=8)
    # side table with paper cones
    t = c + Vector((-1.0, 0.1, 0))
    b.box(t + Vector((0, 0, 0.8)), (0.7, 0.5, 0.04), m["wood"])
    for sx in (-1, 1):
        for s in (-1, 1):
            b.rod(t + Vector((sx * 0.3 - s * 0.0, s * 0.2, 0.78)), t + Vector((sx * 0.3, -s * 0.2, 0)), 0.018, m["wood"], segments=8)
    for i in range(5):
        p = t + Vector((-0.24 + i * 0.12, 0.08 - 0.12 * (i % 2), 0.82))
        b.lathe(p, [(0.006, 0), (0.05, 0.17), (0.046, 0.17), (0.004, 0.01)], m["gift2"], segments=14, cap=False)
        for k in range(5):
            b.sphere(p + Vector((math.cos(k * 1.3) * 0.022, math.sin(k * 1.3) * 0.022, 0.165)), (0.022, 0.02, 0.018), m["chestnut"], segments=8)
    # signboard on two poles behind
    for s in (-1, 1):
        b.rod(c + Vector((-0.5 + s * 1.05, -0.55, 0)), c + Vector((-0.5 + s * 1.05, -0.55, 2.3)), 0.025, m["wood"], segments=8)
    b.box(c + Vector((-0.5, -0.55, 2.05)), (1.95, 0.05, 0.64), m["wood"])
    for s in (-1, 1):
        b.decal(c + Vector((-0.5, -0.55 + s * 0.03, 2.05)), (1.8, 0.56), m["nuts_sign"], rot=(PI / 2, 0, PI if s > 0 else 0))
    b.pillow(c + Vector((-0.5, -0.55, 2.36)), (2.0, 0.12, 0.09), m["snow"])
    b.build(coll, bevel=0.004)
    point_light(coll, "Stn_Embers", c + Vector((0, 0, 1.2)), 16, (1.0, 0.36, 0.1), radius=0.2)
    point_light(coll, "Stn_EmberFloor", c + Vector((0, 0.5, 0.5)), 7, (1.0, 0.3, 0.07), radius=0.1)
    live["smoke"].append({"at": [x, y, 1.05], "count": 14, "rise": 0.28, "spread": 0.2, "size": 0.42, "colour": [0.42, 0.42, 0.48], "opacity": 0.16, "drift": [0.1, 0.02, 0], "life": 5})


def telephone_box(coll, m):
    """6: a red box, lit from inside."""
    x, y = 5.7, -5.7
    b = Batch("Stn_PhoneBox")
    g = Batch("Stn_PhoneGlass")
    f0 = frame((x, y, 0), PI)
    w, h = 0.94, 2.25
    b.box((0, 0, 0.07), (w + 0.06, w + 0.06, 0.14), m["black"], frame=f0)
    b.box((0, 0, 0.145), (w - 0.1, w - 0.1, 0.02), m["paving"], frame=f0)
    for a in range(4):
        f = f0 @ Matrix.Rotation(a * PI / 2, 4, 'Z')
        b.box((w / 2 - 0.05, -w / 2 + 0.05, 0.14 + h / 2), (0.1, 0.1, h), m["red"], frame=f)
        b.box((0, -w / 2 + 0.035, 0.3), (w - 0.1, 0.05, 0.34), m["red"], frame=f)
        b.box((0, -w / 2 + 0.035, h - 0.06), (w - 0.1, 0.05, 0.36), m["red"], frame=f)
        b.box((0, -w / 2 - 0.005, h + 0.08), (w - 0.06, 0.03, 0.17), m["red"], frame=f)
        b.decal((0, -w / 2 - 0.022, h + 0.08), (0.82, 0.128), m["telephone"], rot=(PI / 2, 0, 0), frame=f)
        if a != 2:  # glazed sides; the back carries the phone
            for i in range(1, 3):
                b.box((-0.26 + i * 0.52 / 1.5 - 0.17, -w / 2 + 0.035, 1.17), (0.022, 0.035, 1.42), m["red"], frame=f)
            for k in range(1, 8):
                b.box((0, -w / 2 + 0.035, 0.47 + k * 0.178), (w - 0.18, 0.035, 0.018), m["red"], frame=f)
            g.box((0, -w / 2 + 0.035, 1.17), (w - 0.18, 0.004, 1.42), m["pane"], frame=f)
        else:
            b.box((0, -w / 2 + 0.035, 1.17), (w - 0.1, 0.03, 1.45), m["red"], frame=f)

        def dome(u, v, f=f):  # segmental pediment on each side
            t = u * 2 - 1
            return (t * w / 2, -w / 2 + 0.02, h + 0.16 + 0.17 * (1 - t * t) * v)
        b.grid(dome, 14, 1, m["red"], frame=f)
        b.sphere((0, -w / 2 + 0.005, h + 0.25), (0.05, 0.012, 0.04), m["gilt"], frame=f, segments=14)
    def roof(u, v):
        a, c = u * 2 - 1, v * 2 - 1
        return (a * (w / 2 - 0.02), c * (w / 2 - 0.02), h + 0.16 + 0.17 * max(1 - a * a, 1 - c * c) * (0.6 + 0.4 * (1 - a * a) * (1 - c * c)) + 0.05 * (1 - a * a) * (1 - c * c))
    b.grid(roof, 14, 14, m["red"], frame=f0)

    def cap(u, v):
        a, c = u * 2 - 1, v * 2 - 1
        e = (max(0, 1 - a ** 6) * max(0, 1 - c ** 6)) ** 0.4
        return (a * (w / 2 + 0.02), c * (w / 2 + 0.02), h + 0.2 + 0.14 * max(1 - a * a, 1 - c * c) + 0.17 * e)
    b.grid(cap, 16, 16, m["snow"], frame=f0, tint=(1, 1, 1))
    # the instrument
    b.box((0, 0.34, 1.35), (0.4, 0.1, 0.62), m["black"], frame=f0)
    b.cyl((0, 0.28, 1.42), 0.085, 0.085, 0.03, m["steel"], rot=(PI / 2, 0, 0), frame=f0, segments=28)
    for k in range(10):
        a = k * 2 * PI / 12 + 0.4
        b.cyl((math.cos(a) * 0.058, 0.262, 1.42 + math.sin(a) * 0.058), 0.012, 0.012, 0.006, m["black"], rot=(PI / 2, 0, 0), frame=f0, segments=10)
    b.rod((-0.27, 0.27, 1.32), (-0.27, 0.27, 1.54), 0.022, m["black"], frame=f0, segments=12)
    for z in (1.31, 1.55):
        b.sphere((-0.27, 0.25, z), (0.034, 0.045, 0.03), m["black"], frame=f0, segments=12)
    b.box((0, 0.3, 0.98), (0.6, 0.24, 0.03), m["wood"], frame=f0)
    b.box((0.13, 0.28, 1.02), (0.2, 0.16, 0.05), m["yellow"], frame=f0, rot=(0, 0, 0.2))
    b.build(coll, bevel=0.006, recalc=False)
    g.build(coll, nocollide=True)
    point_light(coll, "Stn_PhoneLight", (x, y, 2.1), 13, (1.0, 0.82, 0.55), radius=0.1)


def christmas_tree(coll, m, light, solid, live):
    """7: a tall spruce with coloured lights, baubles, a star, parcels below."""
    x, y, h = 9.0, -5.2, 5.0
    b = Batch("Stn_ChristmasTree")
    f = Foliage("Stn_Spruce", seed=9)
    b.lathe((x, y, 0), [(0.42, 0), (0.46, 0.4), (0.48, 0.42), (0.44, 0.42), (0.4, 0.34)], m["wood"], segments=28, cap=False)
    for z in (0.08, 0.32):
        b.torus((x, y, z), 0.435 + z * 0.06, 0.012, m["black"], segments=32, ring=6)
    b.cyl((x, y, 0.33), 0.4, 0.4, 0.02, m["snow"], segments=24)
    b.tube([(x, y, 0.2), (x, y, h * 0.6), (x, y, h - 0.05)], [0.09, 0.055, 0.01], m["bark"], segments=10)
    tones = [(5, 0.5, 0.3), (5, 3.0, 0.7), (0.5, 3.6, 1.0), (0.6, 1.4, 5.5), (4.5, 1.0, 3.4)]
    layers = 23
    for k in range(layers):
        t = k / layers
        z = 0.62 + (h - 0.75) * t
        r = 1.55 * (1 - t) ** 0.9 + 0.1
        n = max(5, int(17 * (1 - t * 0.72)))
        turn = k * 1.7
        for i in range(n):
            a = turn + i * 2 * PI / n + rng.uniform(-0.12, 0.12)
            out = Vector((math.cos(a), math.sin(a), 0))
            rr = r * rng.uniform(0.86, 1.1)
            d = out + Vector((0, 0, -0.2 + 0.55 * t))
            p = Vector((x, y, z))
            b.rod(p, p + d * rr * 0.75, 0.009, m["bark"], segments=4, top=0.003)
            for s in (0.2, 0.36, 0.52, 0.68, 0.82):
                for q in (-1, 1):
                    side = Vector((-out.y, out.x, 0)) * q
                    f.add("fir", p + d * rr * s, d * 0.85 + side * 0.7 + Vector((0, 0, rng.uniform(-0.12, 0.1))), rr * (0.46 - 0.24 * s) + 0.1, (0.022, 0.075, 0.028), out=out + Vector((0, 0, 0.3)), sway=0.06, roll=rng.uniform(-0.4, 0.4), width=1.2, vary=0.35)
            f.add("bough", p + Vector((0, 0, -0.06)), d, rr * 0.8, (0.008, 0.024, 0.01), out=out, sway=0.06, roll=0, width=1.0, vary=0.2)
            f.add("fir", p + d * rr * 0.4, d, rr * 0.64, (0.03, 0.095, 0.036), out=out + Vector((0, 0, 0.35)), sway=0.06, roll=0, width=1.2, vary=0.3)
            if rng.random() < 0.6:
                f.add("fir", p + d * rr * 0.42 + Vector((0, 0, 0.035)), d, rr * 0.55, WHITE, out=out * 0.3 + Vector((0, 0, 1)), sway=0.06, roll=0, width=1.1, vary=0.05)
            tip = p + d * rr * rng.uniform(0.78, 0.98)
            if rng.random() < 0.62:
                live["bulbs"].append([*(tip + Vector((0, 0, 0.05)) + out * 0.03), *rng.choice(tones)])
            if rng.random() < 0.2 and t < 0.9:
                s = rng.uniform(0.045, 0.075)
                b.sphere(tip - Vector((0, 0, s + 0.05)), (s, s, s), m[f"bauble{rng.randint(0, 3)}"], segments=16)
                b.cyl(tip - Vector((0, 0, 0.045)), 0.014, 0.014, 0.02, m["brass"], segments=8)
    star = []
    for k in range(10):
        a = PI / 2 + k * PI / 5
        r = 0.26 if k % 2 == 0 else 0.105
        star.append((math.cos(a) * r, math.sin(a) * r))
    b.prism(star, 0.06, m["star"], center=(x, y, h + 0.2), rot=(PI / 2, 0, PI / 4))
    for dx, dy, w, hh, g, yaw in ((0.95, 0.6, 0.42, 0.34, 0, 0.3), (0.5, 1.1, 0.34, 0.24, 2, 0.9), (-0.7, 0.95, 0.5, 0.26, 1, -0.3), (1.2, 0.0, 0.3, 0.42, 1, 0.1), (-1.1, 0.35, 0.32, 0.32, 0, 0.6),
                                  (-0.62, 0.9, 0.26, 0.2, 2, 0.4)):
        base = 0.26 if (dx, dy) == (-0.62, 0.9) else 0
        c = Vector((x + dx, y + dy, base))
        b.box(c + Vector((0, 0, hh / 2)), (w, w * 0.8, hh), m[f"gift{g}"], rot=(0, 0, yaw))
        ribbon = m["gilt"] if g != 2 else m["gift0"]
        b.box(c + Vector((0, 0, hh / 2)), (0.05, w * 0.8 + 0.008, hh + 0.008), ribbon, rot=(0, 0, yaw))
        b.box(c + Vector((0, 0, hh / 2)), (w + 0.008, 0.05, hh + 0.008), ribbon, rot=(0, 0, yaw))
        for s in (-1, 1):
            b.torus(c + Vector((s * 0.045, 0, hh + 0.035)), 0.045, 0.013, ribbon, rot=(PI / 2, s * 0.5, yaw), segments=16, ring=6)
    b.build(coll, bevel=0.004)
    f.build(coll, light, solid, 0.9)
    for dx, dy, dz, c in ((0.0, 1.9, 1.2, (1.0, 0.45, 0.2)), (-1.7, 0.4, 1.6, (0.4, 0.6, 1.0)), (1.6, 0.8, 1.6, (1.0, 0.35, 0.4)), (0, 0.6, 5.0, (1.0, 0.8, 0.45))):
        point_light(coll, "Stn_TreeGlow", (x + dx, y + dy, dz), 9, c, radius=0.3)


def footbridge(coll, m):
    """8: riveted lattice girders, wooden treads, up, over and down."""
    deck, xs, xe = 3.7, 12.0, 17.4
    steps = 20
    rise, run = deck / steps, (xe - xs) / steps
    w = 1.7
    b = Batch("Stn_Footbridge")
    lanes = ((-5.6, "a"), (6.0, "b"))
    for y, _ in lanes:
        for i in range(steps):
            z = rise * (i + 1)
            b.box((xs + run * (i + 0.5), y, z - 0.03), (run + 0.03, w, 0.06), m["planks"])
            b.box((xs + run * i + 0.015, y, z - rise / 2 - 0.03), (0.02, w, rise), m["girder"])
        for s in (-1, 1):
            yy = y + s * (w / 2 + 0.04)
            a, c = Vector((xs - 0.05, yy, 0.02)), Vector((xe, yy, deck - 0.12))
            d = c - a
            pitch = -math.atan2(d.z, d.x)
            b.box((a + c) / 2, (d.length, 0.06, 0.3), m["girder"], rot=(0, pitch, 0))
            n = 9
            for off in (0.55, 1.05):
                b.rod(a + Vector((0, 0, off)), c + Vector((0, 0, off + 0.12)), 0.03 if off > 1 else 0.016, m["girder"], segments=10)
            for i in range(n + 1):
                p = a.lerp(c, i / n)
                b.box(p + Vector((0, 0, 0.56)), (0.045, 0.045, 1.08), m["girder"])
                if i < n:
                    q = a.lerp(c, (i + 1) / n)
                    b.rod(p + Vector((0, 0, 0.12)), q + Vector((0, 0, 1.0)), 0.01, m["girder"], segments=6)
                    b.rod(p + Vector((0, 0, 1.0)), q + Vector((0, 0, 0.12)), 0.01, m["girder"], segments=6)
        for x in (15.0,):
            for s in (-1, 1):
                b.box((x, y + s * 0.75, (deck * 0.52) / 2), (0.14, 0.14, deck * 0.52), m["girder"])
    # deck across the tracks
    x0, x1, y0, y1 = xe, xe + w, -5.6 - w / 2 - 0.04, 6.0 + w / 2 + 0.04
    n = 62
    for i in range(n):
        b.box(((x0 + x1) / 2, y0 + (y1 - y0) * (i + 0.5) / n, deck - 0.03), (x1 - x0, (y1 - y0) / n - 0.012, 0.06), m["planks"])
    for x, ya, yb in ((x1 + 0.03, y0, y1), (x0 - 0.03, -5.6 + w / 2 + 0.04, 6.0 - w / 2 - 0.04)):
        b.box((x, (ya + yb) / 2, deck - 0.16), (0.08, yb - ya, 0.34), m["girder"], tint=(1, 1, 1))
        k = max(1, round((yb - ya) / 0.95))
        for z, r in ((0.55, 0.018), (1.1, 0.034)):
            b.rod((x, ya, deck + z), (x, yb, deck + z), r, m["girder"], segments=10)
        for i in range(k + 1):
            p = Vector((x, ya + (yb - ya) * i / k, deck))
            b.box(p + Vector((0, 0, 0.52)), (0.05, 0.05, 1.16), m["girder"])
            b.sphere(p + Vector((0, 0, 1.15)), (0.04, 0.04, 0.04), m["girder"], segments=10)
            if i < k:
                q = Vector((x, ya + (yb - ya) * (i + 1) / k, deck))
                for u, v in ((0.05, 1.05), (1.05, 0.05)):
                    b.rod(p + Vector((0, 0, u)), q + Vector((0, 0, v)), 0.012, m["girder"], segments=6)
        b.pillow((x, (ya + yb) / 2, deck + 1.12), (0.11, yb - ya, 0.07), m["snow"], nv=30, nu=4)
    for y in (y0, y1):
        for z, r in ((0.55, 0.018), (1.1, 0.034)):
            b.rod((x0, y, deck + z), (x1, y, deck + z), r, m["girder"], segments=10)
        for i in range(3):
            b.box((x0 + (x1 - x0) * i / 2, y, deck + 0.52), (0.05, 0.05, 1.16), m["girder"])
    for y in (y0 + 0.15, A1 - 0.4, B0 + 0.4, y1 - 0.15):  # trestle legs
        for x in (x0 + 0.05, x1 - 0.05):
            b.box((x, y, (deck - 0.3) / 2), (0.16, 0.16, deck - 0.3), m["girder"])
            b.box((x, y, 0.05), (0.34, 0.34, 0.1), m["ashlar"])
        for u, v in ((0.3, deck - 0.5), (deck - 0.5, 0.3)):
            b.rod((x0 + 0.05, y, u), (x1 - 0.05, y, v), 0.018, m["girder"], segments=6)
    b.build(coll, bevel=0.004)


def build(coll, m, live):
    m["gilt"] = m["brass"]
    platforms(coll, m)
    gate(coll, m)
    post_clock(coll, m)
    luggage(coll, m)
    chestnuts(coll, m, live)
    telephone_box(coll, m)
    footbridge(coll, m)
    b, g = Batch("Stn_LampPostsA"), Batch("Stn_LampGlassA")
    for i, x in enumerate((-12.3, 0.8, 7.3)):
        lamp_post(b, g, m, coll, x, -2.95, f"Stn_LampA_{i}", power=130)
    b.build(coll)
    g.build(coll, nocollide=True)


