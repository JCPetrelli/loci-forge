"""Things that repeat along the platforms: lamp posts, benches, lanterns."""
import math

from mathutils import Vector

from common import LAMP, PI
from loci_build import point_light


def lamp_post(b, g, m, coll, x, y, name, power=48, height=3.3):
    """A cast-iron post with a four-sided gas lantern and a cap of snow."""
    b.lathe((x, y, 0), [(0.2, 0), (0.2, 0.08), (0.15, 0.12), (0.14, 0.4), (0.1, 0.46), (0.12, 0.52), (0.07, 0.6), (0.055, 1.1), (0.08, 1.14), (0.055, 1.19),
                        (0.042, height - 0.55), (0.07, height - 0.5), (0.045, height - 0.44), (0.05, height - 0.36)], m["iron"], segments=20)
    b.rod((x - 0.3, y, height - 0.68), (x + 0.3, y, height - 0.68), 0.016, m["iron"], segments=8)
    for s in (-1, 1):
        b.sphere((x + s * 0.31, y, height - 0.68), (0.028, 0.028, 0.028), m["iron"], segments=10)
    turn = PI / 4
    z = height - 0.36
    b.lathe((x, y, z), [(0.1, 0), (0.13, 0.02), (0.13, 0.04)], m["iron"], rot=(0, 0, turn), segments=4, smooth=False)
    for i in range(4):
        a = turn + i * PI / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        b.rod(Vector((x, y, z + 0.03)) + d * 0.12, Vector((x, y, z + 0.44)) + d * 0.2, 0.01, m["iron"], segments=6)
    g.lathe((x, y, z + 0.035), [(0.115, 0), (0.195, 0.4)], m["lamp_glass"], rot=(0, 0, turn), segments=4, smooth=False, cap=False)
    b.lathe((x, y, z + 0.44), [(0.25, 0), (0.25, 0.02), (0.09, 0.15), (0.06, 0.22), (0.075, 0.24), (0.002, 0.33)], m["iron"], rot=(0, 0, turn), segments=4, smooth=False)
    b.lathe((x, y, z + 0.47), [(0.25, 0), (0.235, 0.05), (0.13, 0.17), (0.085, 0.2)], m["snow"], rot=(0, 0, turn), segments=16)
    b.lathe((x, y, z + 0.04), [(0.02, 0), (0.02, 0.08), (0.045, 0.13), (0.05, 0.2), (0.03, 0.27), (0.002, 0.3)], m["bulb"], segments=12)
    point_light(coll, name, (x, y, z + 0.2), power, LAMP, radius=0.09)


def small_lantern(b, g, m, p, s=1.0):
    p = Vector(p)
    b.lathe(p, [(0.07 * s, 0), (0.07 * s, 0.03 * s), (0.045 * s, 0.05 * s)], m["red"], segments=18)
    g.lathe(p + Vector((0, 0, 0.05 * s)), [(0.042 * s, 0), (0.055 * s, 0.05 * s), (0.04 * s, 0.13 * s)], m["lamp_glass"], segments=16, cap=False)
    b.lathe(p + Vector((0, 0, 0.18 * s)), [(0.045 * s, 0), (0.05 * s, 0.02 * s), (0.025 * s, 0.05 * s), (0.03 * s, 0.07 * s), (0.002, 0.08 * s)], m["red"], segments=18)
    for k in (-1, 1):
        b.tube([p + Vector((k * 0.062 * s, 0, 0.03 * s)), p + Vector((k * 0.068 * s, 0, 0.12 * s)), p + Vector((k * 0.045 * s, 0, 0.2 * s))], 0.005 * s, m["red"], segments=5)
    b.torus(p + Vector((0, 0, 0.26 * s)), 0.055 * s, 0.004 * s, m["black"], rot=(PI / 2, 0, 0), segments=20, ring=5)
