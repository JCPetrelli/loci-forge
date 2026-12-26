"""The station building with its canopy (ticket window, timetable, posters)."""
import math

from mathutils import Vector

from common import A0, LAMP, PI, rng
from loci_build import Batch, place, point_light
from loci_build.batch import frame

X0, X1 = -13.4, 3.6
FRONT = A0 + 0.02
WALL = 3.9
GABLE = (-9.2, -4.4)


def window(b, m, x, z, w, h, cols=2, rows=3, wall=FRONT):
    """A lit sash window in the facade (facing +y)."""
    f = frame((x, wall, z), PI)
    b.box((0, 0.02, 0), (w, 0.04, h), m["window"], frame=f)
    for s in (-1, 1):
        b.box((s * (w / 2 + 0.05), -0.04, 0), (0.12, 0.14, h + 0.2), m["green"], frame=f)
        b.box((0, -0.04, s * (h / 2 + 0.04)), (w + 0.22, 0.14, 0.1), m["green"], frame=f)
        b.box((s * w * 0.3, 0.0, 0.02), (w * 0.3, 0.02, h * 0.96), m["curtain"], frame=f)
    for i in range(1, cols):
        b.box((-w / 2 + w * i / cols, -0.02, 0), (0.035, 0.05, h), m["green"], frame=f)
    for k in range(1, rows):
        b.box((0, -0.02, -h / 2 + h * k / rows), (w, 0.05, 0.035), m["green"], frame=f)
    b.box((0, -0.1, -h / 2 - 0.1), (w + 0.34, 0.24, 0.07), m["edge"], frame=f)
    b.pillow((x, wall + 0.12, z - h / 2 - 0.065), (w + 0.3, 0.2, 0.09), m["snow"], seed=x)


def door(b, m, x):
    f = frame((x, FRONT, 0), PI)
    b.box((0, 0.02, 1.75), (1.4, 0.04, 0.55), m["window"], frame=f)
    for s in (-1, 1):
        b.box((s * 0.36, -0.03, 1.05), (0.7, 0.06, 2.1), m["green"], frame=f)
        b.box((s * 0.36, -0.065, 1.5), (0.44, 0.02, 0.85), m["window"], frame=f)
        b.box((s * 0.36, -0.07, 0.5), (0.46, 0.03, 0.6), m["timber"], frame=f)
        b.box((s * 0.36, -0.08, 1.5), (0.02, 0.02, 0.85), m["green"], frame=f)
        b.sphere((s * 0.07, -0.1, 1.02), (0.025, 0.025, 0.025), m["brass"], frame=f, segments=12)
        b.box((s * 0.78, -0.05, 1.2), (0.14, 0.16, 2.5), m["timber"], frame=f)
    b.box((0, -0.05, 2.52), (1.72, 0.16, 0.14), m["timber"], frame=f)
    b.box((0, -0.05, 2.08), (1.5, 0.1, 0.08), m["timber"], frame=f)
    b.box((0, -0.3, 0.02), (1.6, 0.6, 0.05), m["edge"], frame=f)


def body(coll, m):
    b = Batch("Stn_Building")
    mid, w = (X0 + X1) / 2, X1 - X0
    back = -12.2
    ym, d = (FRONT + back) / 2, FRONT - back
    b.box((mid, ym, 0.45), (w + 0.12, d + 0.12, 0.9), m["ashlar"], tint=(1, 1, 1))
    b.box((mid, ym, (0.9 + WALL) / 2), (w, d, WALL - 0.9), m["plaster"], tint=(1, 1, 1))
    b.box((mid, FRONT + 0.05, 0.93), (w + 0.2, 0.16, 0.1), m["edge"])
    for x in (X0, GABLE[0], GABLE[1], X1):  # brick quoins
        for k in range(8):
            b.box((x, FRONT + 0.01, 1.14 + k * 0.36), (0.5 if k % 2 else 0.34, 0.08, 0.34), m["brick"])
    gx, gw = sum(GABLE) / 2, GABLE[1] - GABLE[0]
    b.box((gx, ym, 5.3), (gw, d, 3.0), m["plaster"], tint=(1, 1, 1))
    b.prism([(-gw / 2, 0), (gw / 2, 0), (0, 2.0)], d, m["plaster"], center=(gx, ym, 6.78), rot=(PI / 2, 0, 0), tint=(1, 1, 1))
    for x in (gx - 1.2, gx, gx + 1.2):
        window(b, m, x, 5.5, 0.72, 1.25)
    for s in (-1, 1):  # half-timbering
        b.box((gx + s * gw * 0.25, FRONT + 0.03, 7.7), (math.hypot(gw / 2, 2.0) + 0.2, 0.07, 0.2), m["timber"], rot=(0, s * math.atan2(2.0, gw / 2), 0))
        b.box((gx + s * 0.8, FRONT + 0.03, 7.3), (0.12, 0.07, 1.0), m["timber"])
    b.box((gx, FRONT + 0.03, 6.85), (gw, 0.08, 0.18), m["timber"])
    b.box((gx, FRONT + 0.03, 7.7), (0.14, 0.07, 1.7), m["timber"])
    b.box((gx, FRONT + 0.03, 4.72), (gw, 0.08, 0.14), m["timber"])
    # roofs: slates under thick snow
    for cx, cw in (((X0 + GABLE[0]) / 2 - 0.2, GABLE[0] - X0 + 0.4), ((GABLE[1] + X1) / 2 + 0.2, X1 - GABLE[1] + 0.4)):
        run, rise = d / 2 + 0.35, 1.7
        ang = math.atan2(rise, run)
        for s in (-1, 1):
            c = Vector((cx, ym + s * run / 2, WALL + rise / 2 + 0.05))
            b.box(c, (cw, math.hypot(run, rise), 0.12), m["slate"], rot=(-s * ang, 0, 0))

            def snow(u, v, s=s, c=c, cw=cw):
                t = 1 - v if s < 0 else v
                e = min(u, 1 - u) * cw
                thick = 0.3 * min(1, e / 0.15) ** 0.5 * min(1, (1 - t) * 14) ** 0.5 + 0.03 * math.sin(u * 40 + v * 7)
                return (cx0(c, cw) + cw * u, ym + s * run * t, WALL + rise * (1 - t) + 0.13 + thick)
            b.grid(snow, 30, 12, m["snow"], tint=(1, 1, 1))
    run, rise = gw / 2 + 0.4, 2.3
    for s in (-1, 1):
        b.box((gx + s * run / 2, ym, 6.75 + rise / 2), (math.hypot(run, rise), d + 0.9, 0.12), m["slate"], rot=(0, s * math.atan2(rise, run), 0))

        def snow2(u, v, s=s):
            t = u if s > 0 else 1 - u
            thick = 0.32 * min(1, (1 - t) * 10) ** 0.5 * min(1, min(v, 1 - v) * 40) ** 0.5
            return (gx + s * run * t, ym - (d + 0.9) / 2 + (d + 0.9) * v, 6.75 + rise * (1 - t) + 0.1 + thick)
        b.grid(snow2, 10, 16, m["snow"], tint=(1, 1, 1))
        b.box((gx + s * run / 2, FRONT + 0.46, 6.72 + rise / 2), (math.hypot(run, rise), 0.05, 0.26), m["green"], rot=(0, s * math.atan2(rise, run), 0))
    for x, y in ((-11.4, -10.8), (0.6, -10.8)):
        b.box((x, y, 5.6), (0.62, 0.62, 2.0), m["brick"])
        b.box((x, y, 6.65), (0.76, 0.76, 0.14), m["brick"])
        b.pillow((x, y, 6.71), (0.74, 0.74, 0.2), m["snow"], seed=x)
    # the ground floor behind the platform
    window(b, m, -12.6, 1.95, 0.8, 1.6)
    door(b, m, -7.9)
    window(b, m, -5.6, 1.95, 1.1, 1.6, 3)
    window(b, m, -2.2, 1.95, 1.1, 1.6, 3)
    door(b, m, 0.0)
    window(b, m, 2.4, 1.95, 1.1, 1.6, 3)
    b.build(coll, bevel=0.01, recalc=False)


def cx0(c, cw):
    return c.x - cw / 2


def ticket_window(coll, m):
    """2: an arched counter window under a sign."""
    x = -10.3
    b = Batch("Stn_TicketWindow")
    f = frame((x, FRONT, 0), PI)
    n = 14
    spring, r = 1.95, 0.75
    b.box((0, -0.05, 0.62), (2.1, 0.12, 1.24), m["timber"], frame=f)
    for i in range(3):
        b.box((-0.66 + i * 0.66, -0.12, 0.62), (0.54, 0.02, 0.9), m["green"], frame=f)
    for s in (-1, 1):
        b.box((s * 0.95, -0.09, 1.55), (0.22, 0.2, 3.1), m["timber"], frame=f)
        b.box((s * 0.95, -0.13, 0.12), (0.28, 0.24, 0.24), m["timber"], frame=f)
    glow = [(math.cos(PI * i / n) * r, math.sin(PI * i / n) * r + spring) for i in range(n + 1)] + [(-r, 1.25), (r, 1.25)]
    b.prism(glow, 0.03, m["window"], center=(0, -0.045, 0), rot=(PI / 2, 0, 0), frame=f)
    b.box((0, -0.24, 1.24), (1.9, 0.5, 0.06), m["timber"], frame=f)  # counter
    b.box((0, -0.24, 1.275), (1.8, 0.44, 0.012), m["brass"], frame=f)
    for i in range(9):  # brass grille
        gx = -0.6 + i * 0.15
        top = spring + math.sqrt(max(0, r * r - gx * gx))
        if abs(gx) < 0.2:
            b.rod((gx, -0.09, 1.62), (gx, -0.09, top), 0.009, m["brass"], frame=f, segments=8)
        else:
            b.rod((gx, -0.09, 1.28), (gx, -0.09, top), 0.009, m["brass"], frame=f, segments=8)
    for z in (1.62, spring):
        b.rod((-r, -0.09, z), (r, -0.09, z), 0.011, m["brass"], frame=f, segments=8)
    b.torus((0, -0.08, spring), r + 0.03, 0.05, m["timber"], rot=(PI / 2, 0, 0), frame=f, arc=0.5, segments=40)
    for i in range(1, 6):
        a = PI * i / 6
        b.rod((math.cos(a) * 0.2, -0.09, spring + math.sin(a) * 0.2), (math.cos(a) * r, -0.09, spring + math.sin(a) * r), 0.009, m["brass"], frame=f, segments=8)
    b.torus((0, -0.09, spring), 0.2, 0.01, m["brass"], rot=(PI / 2, 0, 0), frame=f, arc=0.5, segments=24)
    b.box((0, -0.12, 3.0), (2.0, 0.1, 0.44), m["timber"], frame=f)
    b.decal((0, -0.175, 3.0), (1.86, 0.35), m["tickets"], rot=(PI / 2, 0, 0), frame=f)
    # a stack of tickets, a bell, coins
    for i in range(6):
        b.box((-0.45 + 0.004 * i, -0.3, 1.286 + i * 0.005), (0.12, 0.07, 0.004), m["gift2"], frame=f, rot=(0, 0, rng.uniform(-0.2, 0.2)))
    b.lathe((0.45, -0.32, 1.28), [(0.055, 0), (0.055, 0.012), (0.05, 0.016), (0.045, 0.035), (0.02, 0.05), (0.008, 0.052), (0.008, 0.066), (0.002, 0.07)], m["brass"], frame=f, segments=24)
    for i in range(4):
        b.cyl((0.2 + i * 0.035, -0.36 + 0.02 * (i % 2), 1.284), 0.013, 0.013, 0.004, m["brass"], frame=f, segments=14)
    # timetable and posters beside it
    for px, image, pw, ph in ((-3.85, "timetable", 0.8, 1.07), (1.3, "alps", 0.72, 1.02), (-1.1, "sea", 0.72, 1.02)):
        g = frame((px, FRONT, 1.9), PI)
        b.decal((0, -0.035, 0), (pw, ph), m[image], rot=(PI / 2, 0, 0), frame=g)
        for s in (-1, 1):
            b.box((s * (pw / 2 + 0.025), -0.03, 0), (0.06, 0.07, ph + 0.11), m["timber"], frame=g)
            b.box((0, -0.03, s * (ph / 2 + 0.025)), (pw, 0.07, 0.06), m["timber"], frame=g)
    b.build(coll, bevel=0.005, recalc=False)
    point_light(coll, "Stn_TicketLight", (x, FRONT + 0.55, 2.75), 20, LAMP, radius=0.1)
    place(coll, "Stn_Bench", "painted_wooden_bench", (-3.9, FRONT + 0.45, 0), yaw=PI, scale=1.15, tris=2500)


def canopy(coll, m):
    """Cast-iron columns, a scalloped wooden fascia, snow on top."""
    x0, x1 = X0 - 0.2, X1 + 0.2
    front, z = -4.55, 3.35
    b = Batch("Stn_Canopy")
    g = Batch("Stn_CanopyGlass")
    ym, d = (FRONT + front) / 2, front - FRONT
    b.box(((x0 + x1) / 2, ym, z + 0.13), (x1 - x0, d, 0.06), m["planks_dry"], rot=(0.045, 0, 0), tint=(1, 1, 1))
    n = 10
    for i in range(n + 1):
        x = x0 + 0.2 + (x1 - x0 - 0.4) * i / n
        b.box((x, ym, z + 0.05), (0.08, d, 0.14), m["green"], rot=(0.045, 0, 0))
    for y in (front, ym):
        b.box(((x0 + x1) / 2, y, z + (0.05 if y == ym else 0.0)), (x1 - x0, 0.1, 0.16), m["green"])
    k = int((x1 - x0) / 0.16)
    for i in range(k):  # valance boards with pointed ends
        x = x0 + (x1 - x0) * (i + 0.5) / k
        b.prism([(-0.074, 0.18), (-0.074, -0.12), (0, -0.2), (0.074, -0.12), (0.074, 0.18)], 0.022, m["green"], center=(x, front + 0.07, z), rot=(PI / 2, 0, 0))
    for x in (-12.6, -8.6, -4.6, -0.6, 3.2):
        b.lathe((x, front - 0.1, 0), [(0.17, 0), (0.17, 0.12), (0.12, 0.18), (0.12, 0.5), (0.085, 0.56), (0.07, 1.3), (0.09, 1.34), (0.065, 1.4), (0.058, 2.65), (0.09, 2.7),
                                      (0.07, 2.76), (0.12, 2.95), (0.14, 3.0), (0.14, 3.3)], m["iron"], segments=20)
        for s in (-1, 1):  # scrolled brackets
            b.tube([(x + s * 0.06, front - 0.1, 2.72), (x + s * 0.2, front - 0.1, 2.8), (x + s * 0.42, front - 0.1, 3.05), (x + s * 0.72, front - 0.1, 3.27)],
                   [0.024, 0.022, 0.022, 0.024], m["iron"], segments=8)
            b.torus((x + s * 0.3, front - 0.1, 3.12), 0.105, 0.013, m["iron"], rot=(PI / 2, 0, 0), segments=24, ring=6)
        b.tube([(x, front - 0.16, 2.72), (x, front - 0.4, 2.95), (x, front - 0.9, 3.25)], 0.022, m["iron"], segments=8)

    def snow(u, v):
        e, t = min(u, 1 - u) * (x1 - x0), v * (d + 0.09)
        thick = 0.3 * min(1, e / 0.2) ** 0.5 * min(1, (d + 0.09 - t) / 0.25) ** 0.45 * (0.85 + 0.25 * math.sin(u * 31) * math.sin(u * 13 + v * 4))
        return (x0 + (x1 - x0) * u, FRONT + t, z + 0.22 + 0.045 * (v - 0.5) * d + thick)
    b.grid(snow, 90, 12, m["snow"], tint=(1, 1, 1))
    for i in range(70):  # icicles
        x, h = rng.uniform(x0, x1), rng.uniform(0.06, 0.26)
        g.lathe((x, front + 0.09, z + 0.16), [(0.012, 0), (0.007, -h * 0.6), (0.0008, -h)], m["ice"], segments=6)
    # hanging lamps and the name of the place
    for i, x in enumerate((-10.6, -6.6, -2.6, 1.4)):
        b.rod((x, -5.6, z), (x, -5.6, 2.95), 0.008, m["black"], segments=6)
        b.lathe((x, -5.6, 2.72), [(0.21, 0), (0.2, 0.03), (0.1, 0.11), (0.05, 0.14), (0.045, 0.24)], m["iron"], segments=28, cap=False)
        b.sphere((x, -5.6, 2.74), (0.05, 0.05, 0.065), m["bulb"], segments=14)
        point_light(coll, f"Stn_CanopyLamp_{i}", (x, -5.6, 2.64), 34, LAMP, radius=0.07)
    for x in (-7.0,):
        for s in (-1, 1):
            b.rod((x + s * 1.3, -4.9, z), (x + s * 1.3, -4.9, 2.98), 0.01, m["black"], segments=6)
        b.box((x, -4.9, 2.76), (3.1, 0.06, 0.52), m["timber"])
        for s in (-1, 1):
            b.decal((x, -4.9 + s * 0.036, 2.76), (3.0, 0.45), m["name"], rot=(PI / 2, 0, PI if s > 0 else 0))
    b.build(coll, bevel=0.005, recalc=False)
    g.build(coll, nocollide=True)


def build(coll, m):
    body(coll, m)
    ticket_window(coll, m)
    canopy(coll, m)
