"""Trees, leaves and cloth of the garden: everything the wind moves."""
import math

import bpy
from mathutils import Vector

from common import HALF_X, HALF_Y, PI, POND, SKY, SKY_STRENGTH, path_distance, rng
from loci_build import Batch, Foliage, Light, occluders
from loci_build.foliage import leaf_object
from structures import ground_height

RANGE = 2.5  # brightest leaf colour stored; the player multiplies it back

PINK = (0.86, 0.5, 0.6)
PALE = (0.95, 0.76, 0.8)
BAMBOO_LEAF = (0.13, 0.26, 0.045)
PINE = (0.045, 0.13, 0.04)
SHRUB = (0.09, 0.2, 0.045)


def branch(b, mat, start, direction, length, radius, depth, tips, spread=0.55, up=0.12, droop=0.0, segments=9):
    """Grow a branch as a bent tube, then its children. Collects tip points."""
    d = Vector(direction).normalized()
    pts, radii = [Vector(start)], [radius]
    steps = 5
    for i in range(steps):
        d = (d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 0.8))) * 0.17 + Vector((0, 0, up - droop * i))).normalized()
        pts.append(pts[-1] + d * length / steps)
        radii.append(radius * (1 - 0.45 * (i + 1) / steps))
    b.tube(pts, radii, mat, segments=max(5, segments))
    if depth <= 1:
        tips += [(p, d.copy()) for p in pts[2:]]
    if depth == 0:
        return
    for k in range(3 if depth > 1 else 4):
        i = steps if k == 0 else rng.randint(2, steps)
        side = d.cross(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 1)))).normalized()
        branch(b, mat, pts[i], d * (1 - spread * 0.5) + side * spread * rng.uniform(0.7, 1.3), length * rng.uniform(0.6, 0.78), radii[i] * 0.72,
               depth - 1, tips, spread, up, droop, segments - 2)


def cherry_tree(coll, m, light, shade):
    x, y = -9.3, 3.9
    b = Batch("Gdn_CherryTree")
    base = Vector((x, y, -0.05))
    trunk = [base, base + Vector((0.05, 0.03, 0.4)), base + Vector((0.18, -0.02, 0.95)), base + Vector((0.12, 0.06, 1.45)), base + Vector((0.2, 0, 1.75))]
    b.tube(trunk, [0.33, 0.22, 0.19, 0.18, 0.2], m["bark"], segments=16)
    for i in range(6):  # roots
        a = i * PI / 3 + 0.3
        d = Vector((math.cos(a), math.sin(a), 0))
        b.tube([base + d * 0.14 + Vector((0, 0, 0.26)), base + d * 0.34 + Vector((0, 0, 0.1)), base + d * 0.62 + Vector((0, 0, 0.0))],
               [0.1, 0.075, 0.03], m["bark"], segments=8)
    tips = []
    for i in range(5):
        a = i * 2 * PI / 5 + 0.3
        out = Vector((math.cos(a), math.sin(a), 0.75))
        if out.x < -0.2:
            out.x *= 0.45  # lean away from the wall
        branch(b, m["bark"], trunk[-1] - Vector((0, 0, 0.1)), out, 1.25, 0.12, 3, tips, spread=0.7, up=0.05, droop=0.02)
    b.build(coll)
    f = Foliage("Gdn_Blossom", seed=5)
    crown = Vector((x + 0.2, y, 2.7))
    count = 13000
    for _ in range(count):
        p, _d = rng.choice(tips)
        off = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.8))) * 0.15
        q = p + off
        if q.x < -HALF_X + 0.15 or q.z < 1.35:
            continue
        out = (q - crown).normalized()
        colour = PINK if rng.random() < 0.38 else PALE
        f.add("blossom", q, out + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(-0.2, 0.9))), rng.uniform(0.06, 0.1), colour,
              out=out + Vector((0, 0, 0.4)), sway=0.55, vary=0.1)
    for _ in range(420):  # fallen petals
        a, r = rng.uniform(0, 2 * PI), rng.uniform(0.2, 1) ** 0.6 * 3.4
        px, py = x + math.cos(a) * r, y + math.sin(a) * r
        if px < -HALF_X + 0.1:
            continue
        gz = max(ground_height(px, py), 0.03 if path_distance(px, py) < 0 else -9)
        f.add("blossom", (px, py, gz + 0.012), (rng.uniform(-1, 1), rng.uniform(-1, 1), 0.05), rng.uniform(0.04, 0.07), PALE, out=(0, 0, 1), sway=0,
              roll=0)
    f.build(coll, light, shade, RANGE)


def bamboo_grove(coll, m, light):
    """The skyline beyond the walls, never a locus."""
    b = Batch("Gdn_BambooGrove")
    f = Foliage("Gdn_BambooLeaves", seed=8)
    for i in range(190):
        side = rng.random()
        if side < 0.32:
            x, y = rng.uniform(-HALF_X - 4, HALF_X + 4), HALF_Y + rng.uniform(0.9, 4.0)
        elif side < 0.5:
            x, y = rng.uniform(-HALF_X - 4, HALF_X + 4), -HALF_Y - rng.uniform(1.4, 4.0)
        elif side < 0.75:
            x, y = -HALF_X - rng.uniform(0.9, 4.0), rng.uniform(-HALF_Y, HALF_Y)
        else:
            x, y = HALF_X + rng.uniform(0.9, 4.0), rng.uniform(-HALF_Y, HALF_Y)
        h = rng.uniform(5.2, 8.8)
        lean = Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), 0))
        pts = [Vector((x, y, 0)) + lean * (t ** 2.4) + Vector((0, 0, h * t - 0.25 * t ** 4)) for t in (k / 9 for k in range(10))]
        r = rng.uniform(0.03, 0.052)
        rings, radii = [], []
        for p0, p1 in zip(pts[2:], pts[3:]):  # only what shows above the wall
            rings += [p0, p0.lerp(p1, 0.06), p0.lerp(p1, 0.94)]
            radii += [r * 1.16, r, r]
        b.tube(rings, [q * (1 - 0.5 * k / len(radii)) for k, q in enumerate(radii)], m["bamboo"], segments=6, cap=False)
        for _ in range(17):
            t = rng.uniform(0.36, 1.0)
            k = t * 9
            p = pts[int(k)].lerp(pts[min(9, int(k) + 1)], k % 1)
            a = rng.uniform(0, 2 * PI)
            out = Vector((math.cos(a), math.sin(a), 0.35))
            twig = p + out * rng.uniform(0.15, 0.75)
            for _ in range(4):
                d = out + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(-1.1, 0.0)))
                f.add("bamboo", twig + Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), rng.uniform(-0.08, 0.08))), d, rng.uniform(0.24, 0.42),
                      BAMBOO_LEAF, out=out, sway=0.4 + 1.2 * t, width=1.5)
    b.build(coll, nocollide=True)
    f.build(coll, light, None, RANGE)


def treeline(coll, light):
    """Round crowns behind the bamboo: green depth instead of bare sky."""
    f = Foliage("Gdn_Treeline", seed=21)
    kinds = [(0.05, 0.13, 0.03), (0.09, 0.17, 0.03), (0.035, 0.1, 0.035), (0.14, 0.2, 0.035)]
    spots = [(x, y) for x in range(-17, 18, 4) for y in (-14.5, 14.8)] + [(x, y) for y in range(-11, 12, 4) for x in (-16.8, 16.8)]
    for i, (x, y) in enumerate(spots):
        x, y = x + rng.uniform(-1, 1), y + rng.uniform(-0.8, 0.8)
        r, z = rng.uniform(2.0, 2.9), rng.uniform(3.0, 4.6)
        colour = (0.42, 0.075, 0.025) if i % 7 == 3 else kinds[i % 4]
        toward = Vector((-x, -y, 0)).normalized()
        for _ in range(5):  # each crown is a few clumps
            c = Vector((x, y, z)) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.9))) * r * 0.62
            s = r * rng.uniform(0.42, 0.62)
            f.add("blob", c, (0, 0, 1), s * 1.5, [v * 0.22 for v in colour], out=toward + Vector((0, 0, 0.3)), sway=0, vary=0, width=1.16)
            for _ in range(int(560 * s)):
                out = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.25, 1))).normalized()
                if out.dot(toward) < -0.25:
                    continue  # never seen
                depth = rng.uniform(0.84, 1.06)
                f.shingle("far", c + Vector((out.x * s, out.y * s, out.z * s * 0.85)) * depth, out, rng.uniform(0.15, 0.27),
                          [v * (0.35 + 0.8 * (depth - 0.84) / 0.22) for v in colour], sway=0.6, vary=0.32, width=1.35)
    f.build(coll, light, None, RANGE)


def bonsai(coll, m, light, shade):
    x, y, z = 9.3, 8.3, 1.07
    b = Batch("Gdn_Bonsai")
    trunk = [Vector((x - 0.02, y, z)), Vector((x + 0.1, y, z + 0.13)), Vector((x + 0.08, y + 0.02, z + 0.28)), Vector((x - 0.08, y + 0.03, z + 0.4)),
             Vector((x - 0.07, y, z + 0.55)), Vector((x + 0.06, y - 0.02, z + 0.68)), Vector((x + 0.05, y, z + 0.8))]
    b.tube(trunk, [0.085, 0.06, 0.052, 0.046, 0.036, 0.026, 0.014], m["pine_bark"], segments=12)
    for i in range(5):
        a = i * 1.26
        b.tube([trunk[0] + Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, 0.05)), trunk[0] + Vector((math.cos(a) * 0.15, math.sin(a) * 0.12, 0.0))],
               [0.03, 0.012], m["pine_bark"], segments=7)
    pads = ((3, (-0.36, 0.0, 0.42), 0.21), (2, (0.42, 0.05, 0.36), 0.2), (4, (-0.24, 0.1, 0.62), 0.16), (5, (0.3, -0.04, 0.68), 0.17),
            (6, (0.04, 0.0, 0.88), 0.19), (4, (0.05, -0.2, 0.56), 0.13))
    f = Foliage("Gdn_BonsaiNeedles", seed=3)
    for i, (dx, dy, dz), s in pads:
        c = Vector((x + dx, y + dy, z + dz))
        mid = trunk[i].lerp(c, 0.55) + Vector((0, 0, 0.03))
        b.tube([trunk[i], mid, c - Vector((0, 0, 0.02))], [0.022, 0.015, 0.008], m["pine_bark"], segments=7)
        for k in range(6):
            a = k * PI / 3
            b.tube([c - Vector((0, 0, 0.02)), c + Vector((math.cos(a) * s * 0.7, math.sin(a) * s * 0.55, 0.0))], [0.006, 0.003], m["pine_bark"], segments=4)
        for _ in range(int(1500 * s)):
            a, r = rng.uniform(0, 2 * PI), math.sqrt(rng.random())
            p = c + Vector((math.cos(a) * r * s, math.sin(a) * r * s * 0.8, 0.045 * (1 - r * r) + rng.uniform(-0.01, 0.02)))
            out = Vector((math.cos(a) * r, math.sin(a) * r, 0.9))
            for _ in range(5):
                f.add("needle", p, out + Vector((rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), rng.uniform(-0.1, 0.5))), rng.uniform(0.045, 0.075), PINE,
                      out=out, sway=0.05, vary=0.3)
    for _ in range(700):  # moss in the pot
        a, r = rng.uniform(0, 2 * PI), math.sqrt(rng.random())
        f.add("needle", (x + math.cos(a) * r * 0.34, y + math.sin(a) * r * 0.2, z + 0.005), (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 1), 0.03,
              (0.13, 0.24, 0.04), out=(0, 0, 1), sway=0, width=2)
    b.build(coll)
    f.build(coll, light, shade, RANGE)


# Clipped azaleas and grasses: soft edges that hide where walls meet the ground.
SHRUBS = [(-6.7, -9.0, 0.5), (-2.1, -9.25, 0.42), (-11.2, -8.9, 0.75), (-11.2, -6.6, 0.5), (-11.3, -2.6, 0.55), (-11.2, 1.3, 0.48), (-6.3, 9.0, 0.6),
          (0.35, 9.3, 0.42), (7.1, 9.0, 0.55), (11.2, 6.4, 0.6), (11.2, 2.2, 0.5), (11.25, -1.9, 0.62), (11.2, -6.3, 0.55), (11.0, -8.9, 0.6),
          (2.3, -9.1, 0.5), (-5.9, 2.9, 0.42), (5.9, -3.1, 0.48), (-6.0, -3.3, 0.36), (5.9, 3.3, 0.4)]


def undergrowth(coll, m, light, shade):
    f = Foliage("Gdn_Undergrowth", seed=12)
    b = Batch("Gdn_ShrubCores")
    for i, (x, y, r) in enumerate(SHRUBS):
        z = ground_height(x, y)
        b.sphere((x, y, z + r * 0.3), (r * 0.86, r * 0.86, r * 0.62), m["cloth_leaf"], segments=14)
        flower = i % 4 == 0
        for _ in range(int(1150 * r)):
            a, t = rng.uniform(0, 2 * PI), math.acos(rng.uniform(-0.1, 1))
            out = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
            depth = rng.uniform(0.84, 1.04)
            p = Vector((x, y, z + r * 0.3)) + Vector((out.x * r, out.y * r, out.z * r * 0.74)) * depth
            if p.z < z:
                continue
            if flower and rng.random() < 0.1:
                f.add("blossom", p + out * 0.02, out, 0.07, (0.8, 0.16, 0.34), out=out, sway=0.1)
            else:
                deep = (depth - 0.84) / 0.2  # inner leaves sit in shade
                f.shingle("leaf", p, out, rng.uniform(0.06, 0.1), [v * (0.4 + 0.75 * deep) for v in SHRUB], sway=0.12, vary=0.3)
    b.build(coll)

    def tuft(x, y, z, n, h, colour, spread=0.4):
        for _ in range(n):
            a = rng.uniform(0, 2 * PI)
            lean = rng.uniform(0.05, spread)
            f.add("blade", (x + math.cos(a) * 0.05 * rng.random(), y + math.sin(a) * 0.05 * rng.random(), z),
                  (math.cos(a) * lean, math.sin(a) * lean, 1), h * rng.uniform(0.6, 1.1), colour, out=(math.cos(a) * 0.4, math.sin(a) * 0.4, 1),
                  sway=0.7, roll=rng.uniform(0, 6.3))
    for i in range(46):  # irises and rushes at the water's edge
        a = rng.uniform(0, 2 * PI)
        x, y = math.cos(a) * POND[0] * 1.15, math.sin(a) * POND[1] * 1.17
        if abs(x) < 1.3:
            continue
        tuft(x, y, ground_height(x, y) - 0.02, 15, rng.uniform(0.3, 0.62), (0.13, 0.25, 0.06))
        if i % 3 == 0:
            f.add("blossom", (x, y, ground_height(x, y) + 0.56), (0.1, 0.1, 1), 0.13, (0.2, 0.12, 0.62), out=(0, 0, 1), sway=0.8)
            f.add("blade", (x, y, ground_height(x, y)), (0, 0, 1), 0.56, (0.13, 0.25, 0.06), sway=0.7, out=(0, 0, 1))
    for _ in range(3000):  # short grass on the moss, thickest away from the paths
        x, y = rng.uniform(-HALF_X + 0.1, HALF_X - 0.1), rng.uniform(-HALF_Y + 0.1, HALF_Y - 0.1)
        if path_distance(x, y) < 0.12 or math.hypot(x / POND[0], y / POND[1]) < 1.12 or (abs(x) < 1.1 and abs(y) < 7) or (abs(x) < 1.1 and y < -7):
            continue
        if any(abs(x - cx) < w and abs(y - cy) < d for cx, cy, w, d in ((3.6, 8.2, 2.6, 1.6), (-3.2, 8.4, 2.3, 1.6), (9.3, -4.1, 0.8, 0.8))):
            continue
        tuft(x, y, ground_height(x, y) - 0.01, 3, rng.uniform(0.05, 0.12), (0.17, 0.27, 0.06), 0.8)
    for _ in range(26):  # lily pads
        a, r = rng.uniform(0, 2 * PI), rng.uniform(0.55, 0.9)
        x, y = math.cos(a) * POND[0] * r, math.sin(a) * POND[1] * r
        if abs(x) < 1.2:
            continue
        s = rng.uniform(0.12, 0.22)
        for k in range(7):
            t = k * 2 * PI / 8 + a
            f.add("leaf", (x, y, -0.085), (math.cos(t), math.sin(t), 0.0), s, (0.11, 0.24, 0.05), out=(0, 0, 1), sway=0, roll=0, vary=0.04, width=1.9)
        if rng.random() < 0.4:
            for k in range(3):
                f.add("blossom", (x + 0.03, y, -0.06 + 0.025 * k), (0.1, 0, 1), 0.17 - 0.04 * k, (0.95, 0.72, 0.8), out=(0, 0, 1), sway=0, vary=0.05)
    f.build(coll, light, shade, RANGE)


def carp_streamers(coll, light, shade):
    """Cloth carp: scales painted into the vertex colours, tails free to swim."""
    x, y, top = 9.7, 4.3, 6.2
    nu, nv = 28, 64
    verts, faces, cols = [], [], []
    fish = ((top - 0.62, 2.7, 0.3, (0.03, 0.035, 0.05), (0.5, 0.52, 0.55)), (top - 1.5, 2.2, 0.255, (0.72, 0.05, 0.035), (0.95, 0.62, 0.5)),
            (top - 2.3, 1.75, 0.215, (0.03, 0.12, 0.5), (0.5, 0.68, 0.9)))
    for i, (z, length, r, body, edge) in enumerate(fish):
        head = Vector((x - 0.16, y, z))
        base = len(verts)
        for j in range(nv + 1):
            t = j / nv
            wide = r * (0.86 + 0.28 * math.sin(min(1, t * 2.2) * PI * 0.5)) * (1 - 0.62 * max(0, t - 0.2) ** 1.1 / 0.84)
            flat = 1.0
            if t > 0.8:  # the tail opens and flattens
                k = (t - 0.8) / 0.2
                wide *= 1 + 1.3 * k
                flat = 1 - 0.8 * k
            c = head + Vector((-length * t, 0.12 * math.sin(t * 5 + i) * t, -0.34 * t * t * length / 2.2 + 0.05 * math.sin(t * 6 + i * 2)))
            for k in range(nu):
                a = k * 2 * PI / nu
                p = c + Vector((0, math.cos(a) * wide * flat, math.sin(a) * wide))
                out = Vector((0.1, math.cos(a), math.sin(a)))
                lit = light.shade(p, out.normalized(), out.normalized(), shade)
                if t < 0.17:
                    col = (0.92, 0.88, 0.8) if t < 0.04 else body
                    eye = math.hypot((t - 0.1) * length, (abs(math.cos(a)) - 0.86) * r * 2.4 + (math.sin(a) - 0.4) * r * 0.9)
                    if math.sin(a) > -0.1 and eye < 0.085:
                        col = (0.95, 0.93, 0.88) if eye > 0.05 else (0.01, 0.01, 0.01)
                elif t < 0.8:
                    row = t * length / 0.115
                    u = (k / nu * 11 + 0.5 * (int(row) % 2)) % 1 - 0.5
                    d = math.hypot(u, (row % 1) - 0.15)
                    mix = min(1, max(0, (d - 0.42) * 6))
                    col = [p0 * (1 - mix) + q * mix for p0, q in zip(body, edge)]
                    if math.sin(a) < -0.55:
                        col = (0.9, 0.86, 0.78)
                else:
                    stripe = 0.5 + 0.5 * math.sin(k / nu * 2 * PI * 9)
                    col = [p0 * (1 - stripe * 0.5) + q * stripe * 0.5 for p0, q in zip(body, edge)]
                verts.append(p)
                cols.append((*[min(1, c0 * l / RANGE) for c0, l in zip(col, lit)], min(1, 0.05 + 1.0 * t ** 1.4)))
        for j in range(nv):
            for k in range(nu):
                n = (k + 1) % nu
                faces.append((base + j * nu + k, base + j * nu + n, base + (j + 1) * nu + n, base + (j + 1) * nu + k))
    leaf_object(coll, "Gdn_Carp", verts, faces, cols)
    b = Batch("Gdn_CarpRings")
    for z, _, r, *_ in fish:
        b.torus((x - 0.16, y, z), r * 0.87, 0.012, bpy.data.materials["Gdn_Black"], rot=(0, PI / 2, 0), segments=28, ring=6)
        for s in (-1, 1):
            b.rod((x - 0.16, y, z + s * r * 0.87), (x, y, z + 0.1), 0.004, bpy.data.materials["Gdn_Rope"], segments=4)
    b.build(coll, nocollide=True)


def build(coll, m, sun):
    from loci_build import pbr
    m["cloth_leaf"] = pbr("Gdn_ShrubDark", tint=(0.02, 0.045, 0.012), rough=1.0)
    light = Light(sun, [v * 7.5 for v in (1.0, 0.84, 0.64)], [v * SKY_STRENGTH for v in SKY], (0.12, 0.13, 0.07))
    solid = occluders([o for o in coll.all_objects if not o.get("loci_collider")])
    cherry_tree(coll, m, light, solid)
    bamboo_grove(coll, m, light)
    treeline(coll, light)
    bonsai(coll, m, light, solid)
    undergrowth(coll, m, light, solid)
    carp_streamers(coll, light, solid)

