"""What grew in: ivy on one column, vines through the roof, ferns and a
sapling in the light of the hole."""
import math

from mathutils import Vector

from common import HOLE, PI, SKY, SKY_STRENGTH, WARM, rng
from loci_build import Batch, Foliage, Light, occluders

RANGE = 1.6
IVY = (0.07, 0.17, 0.035)


def ivy_column(b, f, m):
    """One column of six is a locus that can't be mistaken for the others."""
    x, y = -5.5, -6.0
    for k in range(9):
        a = k * 2 * PI / 9 + rng.uniform(-0.2, 0.2)
        top = rng.uniform(3.2, 5.6) if -2.4 < a - PI * 2 * (a > PI) < 1.2 else rng.uniform(1.6, 3.4)
        z, pts = 0.0, []
        turn = rng.choice((-1, 1)) * rng.uniform(0.15, 0.5)
        while z < top:
            r = 0.40 if z < 0.25 else 0.33 if z < 0.5 else 0.275 - 0.004 * z
            aa = a + turn * z * 0.6 + 0.16 * math.sin(z * 2.4 + k)
            pts.append(Vector((x + math.cos(aa) * r, y + math.sin(aa) * r, z)))
            thin = 1 - 0.5 * z / top
            for _ in range(rng.randint(4, 7)):
                out = Vector((math.cos(aa), math.sin(aa), 0.15))
                side = Vector((-math.sin(aa), math.cos(aa), 0))
                p = pts[-1] + side * rng.gauss(0, 0.1) * thin + Vector((0, 0, rng.uniform(-0.06, 0.06))) + out * rng.uniform(0.01, 0.07)
                f.add("ivy", p, out * 0.55 + side * rng.uniform(-0.7, 0.7) + Vector((0, 0, rng.uniform(-0.9, 0.25))), rng.uniform(0.07, 0.125) * (0.6 + 0.4 * thin), IVY,
                      out=out, sway=0.12, vary=0.3)
            z += 0.085
        b.tube(pts, [0.014 * (1 - 0.7 * i / len(pts)) for i in range(len(pts))], m["vine"], segments=6)


def hanging_vines(b, f, m):
    x0, y0, x1, y1 = HOLE
    for k in range(17):
        edge = k % 4
        p = Vector(((rng.uniform(x0, x1), y0 + 0.05, 9.0), (rng.uniform(x0, x1), y1 - 0.05, 9.0), (x0 + 0.05, rng.uniform(y0, y1), 9.0),
                    (x1 - 0.05, rng.uniform(y0, y1), 9.0))[edge])
        n = rng.randint(6, 18)
        pts = [p.copy()]
        for i in range(n):
            pts.append(pts[-1] + Vector((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), -0.2)))
            for _ in range(5):
                out = Vector((rng.gauss(0, 1), rng.gauss(0, 1), 0.2)).normalized()
                f.add("ivy", pts[-1] + out * 0.05, out + Vector((0, 0, -0.8)), rng.uniform(0.08, 0.14), IVY, out=out, sway=0.5 + 1.4 * i / n, vary=0.3)
        b.tube(pts, 0.008, m["vine"], segments=5)


def undergrowth(b, f, m):
    cx, cy = 0.2, 2.5
    for _ in range(11):  # ferns
        a, r = rng.uniform(0, 2 * PI), rng.uniform(0.2, 1.5)
        c = Vector((cx + math.cos(a) * r, cy + math.sin(a) * r * 0.72, 0.3 * max(0, 1 - r / 1.6)))
        n = rng.randint(9, 14)
        for i in range(n):
            t = i * 2 * PI / n + rng.uniform(-0.2, 0.2)
            d = Vector((math.cos(t), math.sin(t), rng.uniform(0.5, 1.1)))
            f.add("frond", c, d, rng.uniform(0.35, 0.62), (0.09, 0.2, 0.035), out=d, sway=0.5, roll=0, vary=0.25)
    for _ in range(420):  # moss and seedlings
        a, r = rng.uniform(0, 2 * PI), abs(rng.gauss(0, 0.6))
        c = Vector((cx + math.cos(a) * r * 1.8, cy + math.sin(a) * r * 1.3, 0.32 * max(0, 1 - r) ** 1.3 + 0.01))
        for _ in range(3):
            f.add("blade", c, (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 1), rng.uniform(0.06, 0.16), (0.12, 0.22, 0.04), out=(0, 0, 1), sway=0.3)
    # a young tree, reaching for the opening
    pts = [Vector((-0.35, 2.75, 0.2)), Vector((-0.3, 2.7, 0.9)), Vector((-0.12, 2.62, 1.6)), Vector((-0.1, 2.5, 2.3)), Vector((0.05, 2.45, 2.9))]
    b.tube(pts, [0.045, 0.036, 0.028, 0.02, 0.01], m["vine"], segments=10)
    for i in range(15):
        t = 0.3 + 0.7 * i / 14
        k = t * 4
        p = pts[int(min(3, k))].lerp(pts[int(min(3, k)) + 1], k - int(min(3, k)))
        a = i * 2.4
        d = Vector((math.cos(a), math.sin(a), 0.55))
        q = p + d * (0.75 - 0.45 * t)
        b.tube([p, p.lerp(q, 0.5) + Vector((0, 0, 0.03)), q], [0.011, 0.007, 0.003], m["vine"], segments=5)
        for j in range(15):
            s = rng.uniform(0.3, 1.05)
            f.add("leaf", p.lerp(q, s) + Vector([rng.gauss(0, 0.05) for _ in range(3)]), d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.9, 0.3))),
                  rng.uniform(0.07, 0.12), (0.16, 0.27, 0.04), out=d, sway=0.9, vary=0.25)


def build(coll, m):
    b = Batch("Arc_Vines")
    f = Foliage("Arc_Leaves", seed=6)
    ivy_column(b, f, m)
    hanging_vines(b, f, m)
    undergrowth(b, f, m)
    b.build(coll, nocollide=True)
    # Leaves are lit by the roof opening, the pendant lamps and a soft bounce.
    lamps = [((-2.6, -6.0, 4.6), WARM, 130), ((-8.3, -6.15, 1.6), WARM, 90), ((0.2, 2.35, 8.6), (0.75, 0.88, 1.0), 900), ((-7.4, -5.0, 4.4), (1.0, 0.85, 0.65), 500)]
    light = Light(None, sky=[0.05 * v * SKY_STRENGTH / 5 for v in SKY], ground=(0.05, 0.04, 0.03), lamps=lamps)
    f.build(coll, light, occluders([o for o in coll.all_objects if not o.get("loci_collider") and "Glass" not in o.name and "Pane" not in o.name]), RANGE)
