"""Platform B: signal, water crane, snowman, bell, sledge."""
import math

from mathutils import Matrix, Vector

from common import LAMP, PI, rng
from fittings import lamp_post, small_lantern
from loci_build import Batch, point_light


def signal(coll, m):
    """9: a semaphore on a lattice mast, arm at danger, lamp lit red."""
    x, y, top = 10.3, 6.6, 6.0
    b = Batch("Stn_Signal")
    b.box((x, y, 0.12), (0.8, 0.8, 0.24), m["edge"])
    half0, half1 = 0.2, 0.11
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.rod((x + sx * half0, y + sy * half0, 0.2), (x + sx * half1, y + sy * half1, top), 0.022, m["white"], segments=6)
    n = 12
    for k in range(n):
        z0, z1 = 0.3 + (top - 0.4) * k / n, 0.3 + (top - 0.4) * (k + 1) / n
        h0, h1 = half0 + (half1 - half0) * z0 / top, half0 + (half1 - half0) * z1 / top
        for s in (-1, 1):
            q = s if k % 2 else -s
            b.rod((x - q * h0, y + s * h0, z0), (x + q * h1, y + s * h1, z1), 0.009, m["white"], segments=5)
            b.rod((x + s * h0, y - q * h0, z0), (x + s * h1, y + q * h1, z1), 0.009, m["white"], segments=5)
    b.lathe((x, y, top), [(0.16, 0), (0.16, 0.03), (0.05, 0.06), (0.05, 0.12), (0.09, 0.2), (0.06, 0.32), (0.002, 0.46)], m["red"], segments=20)
    # arm across the track side, facing west (towards the walker)
    f = Matrix.Translation((x - 0.2, y, 5.25))
    b.box((0, -0.72, 0), (0.03, 1.45, 0.26), m["red"], frame=f)
    b.box((-0.018, -1.16, 0), (0.01, 0.16, 0.262), m["white"], frame=f)
    b.box((0.018, -0.72, 0), (0.012, 1.42, 0.24), m["white"], frame=f)
    b.cyl((0, 0, 0), 0.07, 0.07, 0.1, m["black"], rot=(0, PI / 2, 0), frame=f, segments=18)
    for dy, dz, mat in ((0.26, 0.1, "signal_red"), (0.2, -0.16, "signal_green")):  # spectacle
        b.torus((0, dy, dz), 0.105, 0.018, m["black"], rot=(0, PI / 2, 0), frame=f, segments=24, ring=6)
        b.cyl((0, dy, dz), 0.1, 0.1, 0.02, m[mat], rot=(0, PI / 2, 0), frame=f, segments=24)
    b.lathe((x + 0.02, y + 0.26, 5.2), [(0.09, 0), (0.09, 0.24), (0.05, 0.3), (0.05, 0.36)], m["black"], segments=16)
    # ladder with hoops, balance lever at the foot
    for s in (-1, 1):
        b.rod((x + 0.55, y + s * 0.17, 0.0), (x + 0.24, y + s * 0.15, 5.2), 0.014, m["black"], segments=6)
    for k in range(17):
        t = (k + 1) / 18
        b.rod((x + 0.55 - 0.31 * t, y - 0.165, 5.2 * t), (x + 0.55 - 0.31 * t, y + 0.165, 5.2 * t), 0.01, m["black"], segments=5)
    b.box((x, y, 4.62), (0.7, 0.66, 0.04), m["planks"])
    b.rod((x - 0.2, y + 0.02, 5.2), (x - 0.24, y - 0.05, 0.9), 0.007, m["steel"], segments=5)
    b.box((x - 0.24, y - 0.15, 0.85), (0.03, 0.6, 0.06), m["black"], rot=(0.25, 0, 0))
    b.cyl((x - 0.24, y - 0.42, 0.78), 0.1, 0.1, 0.08, m["black"], rot=(0, PI / 2, 0), segments=18)
    b.pillow((x - 0.2, y - 0.72, 5.38), (0.07, 1.42, 0.06), m["snow"], nv=12, nu=3)
    b.build(coll)
    point_light(coll, "Stn_SignalLight", (x - 0.45, y + 0.26, 5.35), 7, (1.0, 0.08, 0.04), radius=0.08)


def water_crane(coll, m):
    """10: the column and swinging arm that fill the locomotives."""
    x, y = 7.0, 4.05
    b = Batch("Stn_WaterCrane")
    g = Batch("Stn_CraneIce")
    b.lathe((x, y, 0), [(0.42, 0), (0.42, 0.1), (0.3, 0.16), (0.29, 0.5), (0.22, 0.6), (0.24, 0.68), (0.17, 0.78), (0.155, 2.3), (0.21, 2.36), (0.21, 2.46), (0.17, 2.52), (0.17, 2.95),
                        (0.22, 3.0), (0.22, 3.12), (0.12, 3.22), (0.06, 3.3), (0.05, 3.42), (0.09, 3.5), (0.002, 3.62)], m["girder"], segments=32)
    for i in range(10):
        a = i * PI / 5
        b.cyl((x + math.cos(a) * 0.36, y + math.sin(a) * 0.36, 0.13), 0.025, 0.025, 0.05, m["black"], segments=6, smooth=False)
    # arm out over the track, then a leather bag
    arm = [(x, y, 2.72), (x, y - 0.5, 2.78), (x, y - 1.5, 2.86), (x, y - 2.15, 2.84), (x, y - 2.38, 2.68), (x, y - 2.42, 2.45)]
    b.tube(arm, [0.13, 0.125, 0.12, 0.12, 0.12, 0.125], m["girder"], segments=18)
    for t in (1, 3):
        b.torus(arm[t], 0.13, 0.022, m["black"], rot=(PI / 2, 0, 0), segments=24, ring=6)
    b.tube([(x, y - 2.42, 2.5), (x + 0.02, y - 2.43, 2.1), (x - 0.02, y - 2.42, 1.7), (x + 0.01, y - 2.44, 1.35)], [0.12, 0.1, 0.115, 0.09], m["case_dark"], segments=16)
    b.rod((x, y, 3.45), (x, y - 2.1, 2.98), 0.014, m["black"], segments=6)
    b.torus((x + 0.32, y, 1.25), 0.2, 0.017, m["red"], rot=(0, PI / 2, 0), segments=30, ring=8)  # hand wheel
    for k in range(5):
        a = k * 2 * PI / 5
        b.rod((x + 0.32, y, 1.25), (x + 0.32, y + math.cos(a) * 0.2, 1.25 + math.sin(a) * 0.2), 0.01, m["red"], segments=6)
    b.rod((x, y, 1.25), (x + 0.34, y, 1.25), 0.025, m["steel"], segments=8)
    b.rod((x, y + 0.1, 2.6), (x, y + 1.0, 2.5), 0.02, m["black"], segments=8)
    b.sphere((x, y + 1.05, 2.49), (0.1, 0.1, 0.1), m["black"], segments=14)
    b.pillow((x, y - 1.15, 2.92), (0.2, 1.8, 0.09), m["snow"], nv=14, nu=5)
    for i in range(26):
        yy = y - rng.uniform(0.3, 2.45)
        h = rng.uniform(0.08, 0.42)
        g.lathe((x + rng.uniform(-0.05, 0.05), yy, 2.76), [(0.018, 0), (0.01, -h * 0.5), (0.001, -h)], m["ice"], segments=7)
    b.build(coll)
    g.build(coll, nocollide=True)


def snowman(coll, m):
    """11: with a guard's cap, a scarf, and a broom."""
    x, y = 3.9, 6.3
    b = Batch("Stn_Snowman")
    f = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(0.12, 4, 'Z')

    def ball(z, r, lump):
        def surface(u, v):
            a, t = u * 2 * PI, (v - 0.5) * PI
            k = r * (1 + lump * math.sin(a * 3 + z * 9) * math.cos(t * 4 + z) + lump * 0.6 * math.sin(a * 7 + t * 5))
            return (math.cos(t) * math.cos(a) * k, math.cos(t) * math.sin(a) * k, z + math.sin(t) * k * 0.93)
        b.grid(surface, 36, 20, m["snow"], frame=f, tint=(1, 1, 1))
    ball(0.42, 0.56, 0.022)
    ball(1.14, 0.41, 0.022)
    ball(1.68, 0.275, 0.018)
    for a in (-0.42, 0.42):
        b.sphere((math.sin(a) * 0.245, -math.cos(a) * 0.245, 1.75), (0.032, 0.022, 0.034), m["felt"], frame=f, segments=12)
    b.rod((0, -0.25, 1.68), (0.03, -0.56, 1.65), 0.036, m["carrot"], frame=f, segments=14, top=0.006)
    for k in range(7):
        a = -0.45 + k * 0.15
        b.sphere((math.sin(a) * 0.262, -math.cos(a) * 0.262, 1.585 - 0.045 * math.cos(a * 3.1)), (0.017, 0.013, 0.017), m["felt"], frame=f, segments=8)
    for z, d in ((1.32, 0.375), (1.17, 0.41), (1.02, 0.395)):
        b.sphere((0, -d, z), (0.028, 0.018, 0.028), m["brass"], frame=f, segments=12)
    # knitted scarf: a thick ring and two hanging ends, striped
    for k in range(30):
        a0, a1 = k * 2 * PI / 30, (k + 1.05) * 2 * PI / 30
        mat = m["wool_red"] if (k // 3) % 2 else m["wool_white"]
        b.tube([(math.cos(a) * 0.25, math.sin(a) * 0.25, 1.46 + 0.02 * math.sin(a)) for a in (a0, (a0 + a1) / 2, a1)], 0.066, mat, frame=f, segments=10, cap=False)
    for dx, length in ((0.1, 0.62), (0.21, 0.45)):
        k = 9
        for i in range(k):
            z = 1.45 - length * (i + 0.5) / k
            yy = -math.sqrt(max(0.03, 0.42 ** 2 - max(0, z - 1.14) ** 2 - dx * dx)) - 0.035
            b.box((dx, yy, z), (0.12, 0.035, length / k + 0.004), m["wool_red"] if (i // 2) % 2 else m["wool_white"], frame=f, rot=(-0.35 + 0.6 * i / k, 0, 0))
    # station master's cap
    b.lathe((0, 0.02, 1.89), [(0.2, 0), (0.205, 0.08), (0.27, 0.15), (0.275, 0.18), (0.2, 0.2), (0.002, 0.205)], m["cap_blue"], frame=f, segments=36, rot=(0.1, 0, 0))
    b.torus((0, 0.02, 1.915), 0.206, 0.018, m["red"], frame=f, segments=36, ring=8, rot=(0.1, 0, 0))
    b.sphere((0, -0.215, 1.99), (0.034, 0.014, 0.034), m["brass"], frame=f, segments=14)

    def visor(u, v):
        a = -PI / 2 + (u - 0.5) * 2.1
        r = 0.2 + 0.13 * v * math.cos((u - 0.5) * 2.4)
        return (math.cos(a) * r, 0.02 + math.sin(a) * r, 1.9 - 0.05 * v)
    b.grid(visor, 16, 3, m["felt"], frame=f)
    # stick arms, and a broom
    b.tube([(-0.36, -0.02, 1.25), (-0.62, -0.12, 1.42), (-0.86, -0.16, 1.72)], [0.018, 0.015, 0.009], m["bark"], frame=f, segments=7)
    for e in ((-0.98, -0.12, 1.86), (-0.84, -0.22, 1.9), (-0.74, -0.18, 1.6)):
        b.rod((-0.8, -0.15, 1.65), e, 0.007, m["bark"], frame=f, segments=5)
    b.tube([(0.36, -0.02, 1.22), (0.56, -0.16, 1.18), (0.7, -0.24, 1.26)], [0.018, 0.014, 0.012], m["bark"], frame=f, segments=7)
    b.rod((0.7, -0.26, 0.42), (0.71, -0.24, 1.75), 0.015, m["wood"], frame=f, segments=8)
    for i in range(70):
        a, r = rng.uniform(0, 2 * PI), rng.uniform(0, 1)
        b.rod((0.7 + math.cos(a) * 0.02, -0.26 + math.sin(a) * 0.02, 0.5), (0.7 + math.cos(a) * 0.12 * r, -0.26 + math.sin(a) * 0.09 * r, 0.02), 0.004, m["straw"], frame=f, segments=4)
    b.torus((0.7, -0.26, 0.42), 0.028, 0.01, m["red"], frame=f, segments=14, ring=5)
    b.build(coll)


def bell(coll, m):
    """12: the departure bell in a timber frame with its own little roof."""
    x, y = 0.6, 5.9
    b = Batch("Stn_Bell")
    for s in (-1, 1):
        b.box((x + s * 0.62, y, 1.15), (0.14, 0.14, 2.3), m["timber"])
        b.box((x + s * 0.62, y, 0.1), (0.24, 0.9, 0.2), m["timber"])
        for t in (-1, 1):
            b.box((x + s * 0.62, y + t * 0.24, 0.42), (0.09, 0.09, 0.72), m["timber"], rot=(t * 0.62, 0, 0))
        b.box((x + s * 0.4, y, 2.02), (0.09, 0.09, 0.62), m["timber"], rot=(0, -s * 0.8, 0))
    b.box((x, y, 2.28), (1.7, 0.16, 0.16), m["timber"])
    for t in (-1, 1):
        b.box((x, y + t * 0.24, 2.56), (1.85, 0.62, 0.05), m["slate"], rot=(-t * 0.6, 0, 0))
        b.pillow((x, y + t * 0.24, 2.6), (1.9, 0.6, 0.0), m["snow"])

    def snow(u, v):
        t = 2 * v - 1
        e = min(u, 1 - u) * 1.9
        return (x + (u - 0.5) * 1.9, y + t * 0.52, 2.79 - 0.36 * abs(t) ** 1.3 + 0.13 * min(1, e / 0.12) ** 0.5 * (1 - abs(t) ** 6) ** 0.5)
    b.grid(snow, 24, 14, m["snow"], tint=(1, 1, 1))
    c = Vector((x, y, 1.72))
    b.box((x, y, 2.13), (0.34, 0.1, 0.14), m["black"])
    b.lathe(c, [(0.33, -0.3), (0.335, -0.27), (0.29, -0.22), (0.235, -0.1), (0.205, 0.06), (0.19, 0.18), (0.14, 0.26), (0.06, 0.3), (0.05, 0.36), (0.002, 0.38)], m["brass"], segments=48)
    b.lathe(c, [(0.318, -0.3), (0.27, -0.21), (0.21, -0.08), (0.18, 0.08), (0.15, 0.2), (0.002, 0.25)], m["dark"], segments=36)
    for z in (-0.25, -0.02, 0.16):
        r = {-0.25: 0.322, -0.02: 0.221, 0.16: 0.196}[z]
        b.torus(c + Vector((0, 0, z)), r, 0.007, m["brass"], segments=48, ring=6)
    b.rod(c + Vector((0, 0, 0.1)), c + Vector((0.02, 0, -0.3)), 0.012, m["black"], segments=8)
    b.sphere(c + Vector((0.02, 0, -0.33)), (0.05, 0.05, 0.05), m["black"], segments=14)
    b.tube([c + Vector((0.02, 0, -0.36)), c + Vector((0.03, 0.01, -0.6)), c + Vector((0.02, 0, -0.86))], [0.012, 0.012, 0.014], m["wool_red"], segments=8)
    b.sphere(c + Vector((0.02, 0, -0.93)), (0.04, 0.04, 0.07), m["wool_red"], segments=12)
    b.build(coll, bevel=0.008, recalc=False)


def sledge(coll, m):
    """13: a horned wooden sledge with a blanket and a lantern."""
    x, y = -3.0, 6.1
    b = Batch("Stn_Sledge")
    g = Batch("Stn_SledgeLantern")
    f = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(PI + 0.35, 4, 'Z')
    for s in (-1, 1):
        runner = [(-0.95, 0.03), (-0.3, 0.02), (0.45, 0.03), (0.85, 0.1), (1.12, 0.3), (1.2, 0.58), (1.08, 0.78), (0.92, 0.78)]
        b.tube([(px, s * 0.32, pz) for px, pz in runner], [0.024, 0.024, 0.024, 0.024, 0.023, 0.021, 0.019, 0.016], m["wood"], frame=f, segments=10)
        b.tube([(px, s * 0.32, pz - 0.026) for px, pz in runner[:5]], 0.012, m["steel"], frame=f, segments=6)
        for px in (-0.7, -0.05, 0.55):
            b.rod((px, s * 0.32, 0.04), (px, s * 0.28, 0.36), 0.018, m["wood"], frame=f, segments=8)
        b.tube([(-0.95, s * 0.28, 0.37), (0.6, s * 0.28, 0.37), (1.08, s * 0.3, 0.62)], 0.018, m["wood"], frame=f, segments=8)
    for px in (-0.7, -0.05, 0.55):
        b.rod((px, -0.3, 0.34), (px, 0.3, 0.34), 0.017, m["wood"], frame=f, segments=8)
    for i in range(7):
        b.box((-0.18, -0.24 + i * 0.08, 0.385), (1.6, 0.066, 0.02), m["wood"], frame=f)
    b.rod((1.1, -0.32, 0.66), (1.1, 0.32, 0.66), 0.016, m["wood"], frame=f, segments=8)

    def blanket(u, v):
        sx, sy = (u - 0.5) * 0.82 - 0.35, (v - 0.5) * 0.95
        over = max(0, abs(sy) - 0.32)
        return (sx, math.copysign(min(abs(sy), 0.335), sy), 0.41 - over + 0.008 * math.sin(u * 30) * (over > 0) + 0.006 * math.sin(u * 9 + v * 7))
    for i in range(6):  # broad stripes
        b.grid(lambda u, v, i=i: blanket((i + u) / 6, v), 6, 18, m["wool_red"] if i % 2 else m["wool_white"], frame=f, tint=(1, 1, 1))
    b.tube([(1.15, 0.25, 0.6), (1.5, 0.15, 0.25), (1.75, -0.1, 0.03), (2.0, 0.1, 0.02), (1.7, 0.4, 0.02), (1.45, 0.1, 0.03), (1.15, -0.25, 0.6)], 0.011, m["straw"], frame=f, segments=6)
    small_lantern(b, g, m, f @ Vector((0.35, 0.0, 0.395)), 1.35)
    b.sphere(f @ Vector((0.35, 0, 0.52)), (0.02, 0.02, 0.035), m["bulb"], segments=10)
    b.build(coll)
    g.build(coll, nocollide=True)
    p = f @ Vector((0.35, 0, 0.56))
    point_light(coll, "Stn_SledgeLight", p, 11, LAMP, radius=0.05)


def signs(coll, m):
    b = Batch("Stn_PlatformSigns")
    x, y = -12.5, 6.9
    for s in (-1, 1):
        b.box((x + s * 1.35, y, 1.2), (0.1, 0.1, 2.4), m["timber"])
    b.box((x, y, 2.05), (2.9, 0.06, 0.56), m["timber"])
    b.decal((x, y - 0.034, 2.05), (2.78, 0.46), m["name"], rot=(PI / 2, 0, 0))
    b.pillow((x, y, 2.32), (3.0, 0.14, 0.12), m["snow"], nu=20)
    x, y = 12.9, 4.2
    b.rod((x, y, 0), (x, y, 2.7), 0.04, m["iron"], segments=12)
    b.box((x, y, 2.45), (0.05, 0.56, 0.56), m["timber"])
    for s in (-1, 1):
        b.decal((x + s * 0.03, y, 2.45), (0.5, 0.5), m["platform2"], rot=(PI / 2, 0, s * PI / 2))
    b.build(coll, bevel=0.005)


def build(coll, m):
    signal(coll, m)
    water_crane(coll, m)
    snowman(coll, m)
    bell(coll, m)
    sledge(coll, m)
    signs(coll, m)
    b, g = Batch("Stn_LampPostsB"), Batch("Stn_LampGlassB")
    for i, x in enumerate((8.7, 2.2, -5.2, -13.9)):
        lamp_post(b, g, m, coll, x, 7.0 if i else 7.2, f"Stn_LampB_{i}", power=170)
    b.build(coll)
    g.build(coll, nocollide=True)
