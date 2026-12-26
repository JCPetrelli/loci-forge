"""14: the steam locomotive with its tender, waiting to leave westwards."""
import math

from mathutils import Vector

from common import PI, RAIL_Z, TRACKS, rng
from loci_build import Batch, point_light

FRONT, Y = -11.6, TRACKS[1]
R = RAIL_Z


def wheel(b, m, x, side, r, spokes, crank=None, weight=True):
    c = Vector((x, Y + side * 0.74, R + r))
    turn = (PI / 2, 0, 0)
    b.lathe(c, [(r - 0.075, -0.06), (r, -0.06), (r, 0.05), (r + 0.028, 0.06), (r + 0.028, 0.075), (r - 0.075, 0.075), (r - 0.075, -0.06)], m["steel"], rot=turn if side < 0 else (-PI / 2, 0, 0),
            segments=48, cap=False)
    b.lathe(c, [(r - 0.11, -0.045), (r - 0.07, -0.045), (r - 0.07, 0.045), (r - 0.11, 0.045), (r - 0.11, -0.045)], m["red"], rot=turn, segments=48, cap=False)
    b.cyl(c, 0.12, 0.12, 0.15, m["red"], rot=turn, segments=20)
    b.cyl(c + Vector((0, side * 0.08, 0)), 0.06, 0.06, 0.04, m["steel"], rot=turn, segments=16)
    for k in range(spokes):
        a = k * 2 * PI / spokes
        d = Vector((math.cos(a), 0, math.sin(a)))
        b.rod(c + d * 0.08, c + d * (r - 0.09), 0.028, m["red"], segments=6, top=0.02)
    if weight and crank is not None:
        a0 = crank + PI
        pts = [(math.cos(a0 + t) * (r - 0.1), math.sin(a0 + t) * (r - 0.1)) for t in (-0.62, -0.3, 0, 0.3, 0.62)]
        outline = pts + [(math.cos(a0) * (r - 0.4), math.sin(a0) * (r - 0.4))]
        b.prism(outline, 0.07, m["red"], center=c, rot=(PI / 2, 0, 0))
    return c


def locomotive(coll, m, live):
    b = Batch("Stn_Locomotive")
    x0 = FRONT
    axis = R + 2.42  # boiler centre line
    G, K = m["loco"], m["black"]
    along = (0, PI / 2, 0)

    def ring(x, r, w, mat, **o):
        b.cyl((x, Y, axis), r, r, w, mat, rot=along, segments=o.get("segments", 48))
    # frames, running board, buffer beam
    b.box((x0 + 3.7, Y, R + 0.95), (7.3, 1.05, 0.42), K)
    for s in (-1, 1):
        b.box((x0 + 3.9, Y + s * 1.05, R + 1.62), (7.0, 0.62, 0.05), K)
        b.box((x0 + 3.9, Y + s * 1.36, R + 1.58), (7.0, 0.03, 0.14), m["red"])
        b.box((x0 + 0.33, Y + s * 1.05, R + 1.37), (0.05, 0.6, 0.55), K)
    b.box((x0 + 0.1, Y, R + 1.05), (0.12, 2.7, 0.42), m["red"])
    for s in (-1, 1):  # buffers
        c = Vector((x0, Y + s * 0.87, R + 1.05))
        b.cyl(c + Vector((-0.12, 0, 0)), 0.12, 0.1, 0.26, K, rot=along, segments=20)
        b.cyl(c + Vector((-0.33, 0, 0)), 0.055, 0.055, 0.2, m["steel"], rot=along, segments=16)
        b.lathe(c + Vector((-0.42, 0, 0)), [(0.21, 0.02), (0.22, 0.0), (0.16, -0.025), (0.002, -0.04)], m["steel"], rot=along, segments=28)
    b.torus((x0 - 0.1, Y, R + 0.92), 0.08, 0.02, m["steel"], rot=(PI / 2, 0, 0), segments=18, ring=6)
    # smokebox
    ring(x0 + 1.0, 0.86, 1.25, K)
    b.lathe((x0 + 0.375, Y, axis), [(0.86, 0), (0.83, -0.05), (0.72, -0.06), (0.7, -0.09), (0.5, -0.17), (0.25, -0.22), (0.002, -0.235)], K, rot=along, segments=48)
    b.torus((x0 + 0.3, Y, axis), 0.71, 0.018, m["steel"], rot=along, segments=48, ring=6)
    for k in range(14):
        a = k * 2 * PI / 14
        b.sphere((x0 + 0.33, Y + math.cos(a) * 0.79, axis + math.sin(a) * 0.79), (0.02, 0.026, 0.026), K, segments=8)
    for dz in (0.28, -0.28):  # door straps
        b.box((x0 + 0.2, Y + 0.1, axis + dz), (0.03, 1.15, 0.07), K, rot=(0, 0.0, 0))
    b.rod((x0 + 0.17, Y, axis), (x0 + 0.02, Y, axis), 0.022, m["steel"], segments=10)
    for a in (0.5, 2.3):
        b.rod((x0 + 0.05, Y, axis), (x0 + 0.05, Y + math.cos(a) * 0.24, axis + math.sin(a) * 0.24), 0.014, m["steel"], segments=8)
    b.decal((x0 + 0.115, Y, axis - 0.5), (0.52, 0.26), m["number"], rot=(PI / 2, 0, -PI / 2))
    # boiler with brass bands, firebox
    ring(x0 + 3.35, 0.8, 3.5, G)
    for bx in (1.66, 2.5, 3.35, 4.2, 5.05):
        ring(x0 + bx, 0.812, 0.055, m["brass"])
    b.cyl((x0 + 5.75, Y, axis), 0.87, 0.87, 1.4, G, rot=along, segments=48)
    b.box((x0 + 5.75, Y, axis - 0.55), (1.4, 1.5, 1.1), G)
    for bx in (5.07, 6.4):
        b.torus((x0 + bx, Y, axis), 0.875, 0.02, m["brass"], rot=along, segments=48, ring=6)
    # chimney, dome, sandbox, safety valves, whistle
    top = axis + 0.8
    b.lathe((x0 + 0.95, Y, top - 0.08), [(0.32, 0), (0.24, 0.1), (0.2, 0.2), (0.19, 0.62), (0.23, 0.72), (0.27, 0.78), (0.27, 0.84), (0.21, 0.85), (0.19, 0.6)], K, segments=32, cap=False)
    b.torus((x0 + 0.95, Y, top + 0.74), 0.262, 0.026, m["copper"], segments=36, ring=8)
    b.lathe((x0 + 3.0, Y, top - 0.06), [(0.36, 0), (0.29, 0.08), (0.27, 0.2), (0.26, 0.4), (0.2, 0.55), (0.1, 0.62), (0.002, 0.64)], m["brass"], segments=36)
    b.lathe((x0 + 2.05, Y, top - 0.06), [(0.27, 0), (0.22, 0.06), (0.21, 0.3), (0.15, 0.38), (0.002, 0.4)], G, segments=28)
    for s in (-1, 1):
        b.lathe((x0 + 5.5, Y + s * 0.12, axis + 0.86), [(0.06, 0), (0.05, 0.2), (0.065, 0.22), (0.05, 0.3), (0.002, 0.31)], m["brass"], segments=16)
        # handrail with stanchions, feed pipe
        b.rod((x0 + 1.0, Y + s * 0.92, axis + 0.25), (x0 + 6.4, Y + s * 0.92, axis + 0.25), 0.017, m["steel"], segments=8)
        for k in range(6):
            hx = x0 + 1.05 + k * 1.05
            b.rod((hx, Y + s * 0.76, axis + 0.21), (hx, Y + s * 0.92, axis + 0.25), 0.012, m["steel"], segments=6)
        b.tube([(x0 + 3.0, Y + s * 0.35, axis + 0.72), (x0 + 2.75, Y + s * 0.74, axis + 0.38), (x0 + 1.7, Y + s * 0.86, axis - 0.05), (x0 + 1.4, Y + s * 0.9, R + 1.65)], 0.045, m["copper"], segments=10)
        b.box((x0 + 2.6, Y + s * 1.12, R + 1.88), (1.3, 0.42, 0.44), G)  # side tanks for tools
        b.box((x0 + 2.6, Y + s * 1.335, R + 1.88), (1.2, 0.01, 0.34), G)
        # cylinder and piston
        cyl = Vector((x0 + 1.15, Y + s * 1.12, R + 0.72))
        b.cyl(cyl, 0.31, 0.31, 0.86, G, rot=along, segments=32)
        for q in (-1, 1):
            b.cyl(cyl + Vector((q * 0.45, 0, 0)), 0.33, 0.33, 0.07, m["steel"], rot=along, segments=32)
            b.torus(cyl + Vector((q * 0.32, 0, 0)), 0.312, 0.012, m["brass"], rot=along, segments=32, ring=5)
        b.cyl(cyl + Vector((0, 0, 0.42)), 0.17, 0.17, 0.95, G, rot=along, segments=24)
        # lamps on the buffer beam, lit
        lamp = Vector((x0 + 0.05, Y + s * 0.87, R + 1.52))
        b.cyl(lamp + Vector((0.03, 0, 0)), 0.15, 0.15, 0.2, K, rot=along, segments=24)
        b.torus(lamp + Vector((-0.08, 0, 0)), 0.145, 0.018, m["brass"], rot=along, segments=28, ring=6)
        b.lathe(lamp + Vector((-0.075, 0, 0)), [(0.13, 0), (0.1, -0.03), (0.002, -0.05)], m["bulb"], rot=along, segments=24)
        b.lathe(lamp + Vector((0.03, 0, 0.14)), [(0.05, 0), (0.05, 0.06), (0.08, 0.08), (0.002, 0.11)], K, segments=14)
        point_light(coll, f"Stn_HeadLamp_{s}", lamp + Vector((-0.32, 0, 0)), 26, (1.0, 0.78, 0.5), radius=0.1)
    head = Vector((x0 + 0.42, Y, axis + 1.0))
    b.cyl(head, 0.17, 0.17, 0.24, K, rot=along, segments=24)
    b.torus(head + Vector((-0.12, 0, 0)), 0.165, 0.018, m["brass"], rot=along, segments=28, ring=6)
    b.lathe(head + Vector((-0.115, 0, 0)), [(0.15, 0), (0.11, -0.03), (0.002, -0.05)], m["bulb"], rot=along, segments=24)
    point_light(coll, "Stn_HeadLampTop", head + Vector((-0.4, 0, 0)), 22, (1.0, 0.78, 0.5), radius=0.1)
    b.pillow((x0 + 3.35, Y, axis + 0.78), (3.3, 0.6, 0.0), G)
    # wheels and rods
    r, drivers = 0.72, (x0 + 2.75, x0 + 4.3, x0 + 5.85)
    crank = -0.5
    for s in (-1, 1):
        for wx in (x0 + 0.6, x0 + 1.72):
            wheel(b, m, wx, s, 0.4, 9)
        for wx in drivers:
            wheel(b, m, wx, s, r, 14, crank)
        pins = [Vector((wx + math.cos(crank) * 0.3, Y + s * 0.93, R + r + math.sin(crank) * 0.3)) for wx in drivers]
        for p, q in zip(pins, pins[1:]):
            b.box((p + q) / 2, ((q - p).length, 0.035, 0.09), m["steel"])
        for p in pins:
            b.cyl(p, 0.085, 0.085, 0.075, m["steel"], rot=(PI / 2, 0, 0), segments=20)
            b.cyl(p + Vector((0, s * 0.05, 0)), 0.04, 0.04, 0.04, m["brass"], rot=(PI / 2, 0, 0), segments=12)
        head = Vector((x0 + 2.35, Y + s * 1.12, R + 0.72))
        b.rod((x0 + 1.5, Y + s * 1.12, R + 0.72), head, 0.032, m["steel"], segments=12)
        for z in (-0.13, 0.13):
            b.box((x0 + 2.25, Y + s * 1.12, R + 0.72 + z), (1.1, 0.06, 0.05), m["steel"])
        b.box(head, (0.24, 0.1, 0.24), m["steel"])
        end = pins[1] + Vector((0, s * 0.09, 0))
        d = end - head
        b.box((head + end) / 2 + Vector((0, 0.0, 0)), (d.length, 0.035, 0.1), m["steel"], rot=(0, -math.atan2(d.z, d.x), math.atan2(d.y, d.x)))
        b.box((x0 + 3.5, Y + s * 1.13, R + 1.3), (0.9, 0.03, 0.05), m["steel"], rot=(0, 0.12, 0))
        b.torus((x0 + 3.3, Y + s * 1.13, R + 1.2), 0.24, 0.025, m["steel"], rot=(PI / 2, 1.3, 0), segments=24, ring=6, arc=0.5)
    # cab
    cx, cz = x0 + 7.05, R + 1.62
    for s in (-1, 1):
        b.box((cx, Y + s * 1.3, cz + 0.55), (1.45, 0.05, 1.1), G)
        b.box((cx - 0.67, Y + s * 1.3, cz + 1.4), (0.12, 0.05, 0.75), G)
        b.box((cx + 0.6, Y + s * 1.3, cz + 1.4), (0.25, 0.05, 0.75), G)
        b.box((cx, Y + s * 1.3, cz + 1.82), (1.45, 0.05, 0.16), G)
        for z in (1.08, 1.75):
            b.box((cx - 0.06, Y + s * 1.328, cz + z), (1.12, 0.012, 0.03), m["brass"])
        b.box((cx - 0.08, Y + s * 1.33, cz + 0.55), (0.62, 0.012, 0.31), m["brass"])
        b.decal((cx - 0.08, Y + s * 1.342, cz + 0.55), (0.56, 0.27), m["number"], rot=(PI / 2, 0, 0 if s < 0 else PI))
        b.box((cx + 0.5, Y + s * 1.25, R + 0.95), (0.4, 0.3, 0.04), K)
        b.box((cx + 0.5, Y + s * 1.25, R + 0.5), (0.4, 0.3, 0.04), K)
        b.rod((cx + 0.78, Y + s * 1.33, R + 1.2), (cx + 0.78, Y + s * 1.33, cz + 1.3), 0.018, m["steel"], segments=8)
    b.box((cx - 0.71, Y, cz + 0.6), (0.05, 2.6, 1.2), G)
    b.box((cx - 0.71, Y, cz + 1.8), (0.05, 2.6, 0.3), G)
    for s in (-1, 1):
        b.torus((cx - 0.745, Y + s * 0.98, cz + 1.42), 0.17, 0.02, m["brass"], rot=along, segments=24, ring=6)
        b.cyl((cx - 0.71, Y + s * 0.98, cz + 1.42), 0.16, 0.16, 0.03, m["window"], rot=along, segments=24)
    b.box((cx, Y, cz + 0.02), (1.5, 2.6, 0.05), m["planks"])
    b.lathe((cx - 0.66, Y, cz + 0.62), [(0.62, 0), (0.62, 0.06), (0.002, 0.07)], K, rot=along, segments=32)
    b.box((cx - 0.57, Y, cz + 0.4), (0.03, 0.42, 0.26), m["ember"])
    for k in range(4):
        b.cyl((cx - 0.56, Y - 0.45 + k * 0.3, cz + 1.05 + 0.08 * (k % 2)), 0.075, 0.075, 0.04, m["brass"], rot=along, segments=20)

    def roof(u, v, lift=0.0):
        t = 2 * u - 1
        return (cx - 0.95 + 1.95 * v, Y + t * 1.42, cz + 1.9 + 0.32 * (1 - t * t) + lift)
    b.grid(lambda u, v: roof(u, v), 16, 2, K)  # lining, seen from the cab
    b.grid(lambda u, v: roof(1 - u, v, 0.04), 16, 2, K)
    b.grid(lambda u, v: (lambda p: (p[0], p[1], p[2] + 0.02 + 0.14 * (max(0, 1 - (2 * u - 1) ** 8) * max(0, 1 - (2 * v - 1) ** 10)) ** 0.5))(roof(1 - u, v, 0.04)), 20, 12, m["snow"], tint=(1, 1, 1))
    point_light(coll, "Stn_CabFire", (cx - 0.1, Y, cz + 0.85), 26, (1.0, 0.42, 0.14), radius=0.15)
    # snow along the running boards
    for s in (-1, 1):
        b.pillow((x0 + 4.6, Y + s * 1.12, R + 1.65), (2.5, 0.4, 0.07), m["snow"], nu=20)
    b.build(coll, bevel=0.006, recalc=False)

    # tender
    t0 = x0 + 8.25
    b = Batch("Stn_Tender")
    mid, L = t0 + 1.75, 3.5
    b.box((mid, Y, R + 1.05), (L, 2.3, 0.3), K)
    b.box((mid, Y, R + 1.85), (L - 0.1, 2.5, 1.3), G)
    for s in (-1, 1):
        b.box((mid, Y + s * 1.26, R + 2.56), (L - 0.1, 0.05, 0.16), G, rot=(-s * 0.3, 0, 0))
        for z in (1.32, 2.42):
            b.box((mid, Y + s * 1.256, R + z), (L - 0.3, 0.01, 0.03), m["brass"])
        for q in (-1, 1):
            b.box((mid + q * (L / 2 - 0.17), Y + s * 1.256, R + 1.87), (0.03, 0.01, 1.1), m["brass"])
        for wx in (t0 + 0.6, t0 + 1.75, t0 + 2.9):
            wheel(b, m, wx, s, 0.44, 10)
            b.box((wx, Y + s * 0.98, R + 0.5), (0.3, 0.14, 0.26), K)
            for k in range(4):
                b.box((wx, Y + s * 0.98, R + 0.68 + k * 0.03), (0.75 - k * 0.14, 0.09, 0.022), K)
    b.grid(lambda u, v: (t0 + 0.35 + (L - 0.9) * u, Y + (v - 0.5) * 2.1, R + 2.46 + 0.42 * math.sin(PI * u) ** 0.6 * math.sin(PI * v) ** 0.6 + 0.05 * math.sin(u * 37 + v * 9) * math.sin(v * 31)), 34, 24,
           m["coal"], tint=(1, 1, 1))
    for _ in range(46):
        u, v = rng.uniform(0.12, 0.88), rng.uniform(0.15, 0.85)
        s = rng.uniform(0.06, 0.13)
        b.rock((t0 + 0.35 + (L - 0.9) * u, Y + (v - 0.5) * 2.1, R + 2.47 + 0.42 * (math.sin(PI * u) * math.sin(PI * v)) ** 0.6), (s, s * 0.8, s * 0.7), m["coal"], rot=(rng.uniform(0, 3), 0, rng.uniform(0, 3)),
               detail=1, rough=0.3)
    for s in (-1, 1):
        b.cyl((t0 + L + 0.1, Y + s * 0.87, R + 1.05), 0.1, 0.1, 0.2, K, rot=along, segments=16)
        b.lathe((t0 + L + 0.22, Y + s * 0.87, R + 1.05), [(0.2, 0), (0.15, 0.03), (0.002, 0.04)], m["steel"], rot=along, segments=24)
    b.build(coll, bevel=0.006)
    grey = [0.36, 0.39, 0.48]
    live["smoke"] += [
        {"at": [x0 + 0.95, Y, top + 0.85], "count": 34, "rise": 0.62, "spread": 0.55, "size": 0.95, "colour": grey, "opacity": 0.42, "drift": [0.32, 0.08, 0], "life": 8},
        {"at": [x0 + 1.0, Y - 1.35, R + 0.5], "count": 16, "rise": 0.16, "spread": 0.55, "size": 0.75, "colour": [0.5, 0.48, 0.5], "opacity": 0.24, "drift": [-0.03, -0.12, 0], "life": 5},
        {"at": [x0 + 1.0, Y + 1.35, R + 0.5], "count": 16, "rise": 0.2, "spread": 0.5, "size": 0.75, "colour": [0.5, 0.48, 0.5], "opacity": 0.24, "drift": [-0.03, 0.1, 0], "life": 5.5},
        {"at": [x0 + 5.5, Y, axis + 1.15], "count": 10, "rise": 0.5, "spread": 0.2, "size": 0.35, "colour": grey, "opacity": 0.3, "drift": [0.1, 0, 0], "life": 3},
    ]
