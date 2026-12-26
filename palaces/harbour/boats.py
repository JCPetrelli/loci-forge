"""Clinker-built boats: a rowing boat, dinghies, and the hull of the lateen boat."""
import math

from mathutils import Vector

PI = math.pi


def hull(b, f, length, beam, depth, planks, inside, rail, keel, strakes=7, seats=3, transom=True, rake=0.16):
    """A hull along local x, bow at +x, keel at z = 0. `planks`: one material
    per strake from the keel up (the last repeats)."""
    n = 26

    def half(u):  # half the beam at the rail, 0..1 from stern to bow
        back = 0.72 if transom else 0.02
        return beam / 2 * ((back + (1 - back) * math.sin(min(1, u / 0.5) * PI / 2)) if u < 0.5 else max(0.0, 1 - ((u - 0.5) / 0.5) ** 2.6))

    def sheer(u):
        return depth * (1 + 0.32 * max(0, u - 0.4) ** 1.7 * 2 + 0.1 * max(0, 0.4 - u))

    def section(u, v, grow=0.0):
        """v 0 at the keel, 1 at the rail."""
        over, v = max(0.0, v - 1), min(1.0, v)
        a = v * PI / 2
        w = half(u) + grow
        full = 0.62 - 0.32 * max(0, u - 0.6) / 0.4
        y = w * (math.sin(a) ** full)
        z = 0.02 + sheer(u) * (1 + over - max(0.0, math.cos(a)) ** (1.25 + 0.5 * max(0, u - 0.6))) - grow * (1 - v)
        x = (u - 0.5) * length + rake * length * 0.5 * v * max(0, u - 0.7) / 0.3
        return x, y, z

    for s in (-1, 1):
        for k in range(strakes):
            v0, v1 = k / strakes, (k + 1) / strakes
            mat = planks[min(k, len(planks) - 1)]

            def strake(u, v, s=s, v0=v0, v1=v1):
                x, y, z = section(u, v0 + (v1 - v0) * v * 1.04, 0.022 * (1 - v))
                return x, s * y, z
            b.grid(strake if s < 0 else (lambda u, v, g=strake: g(1 - u, v)), n, 2, mat, frame=f, tint=(1, 1, 1), keep=True)

        def lining(u, v, s=s):
            x, y, z = section(0.015 + u * 0.965, v, -0.024)
            return x, s * max(0.0, y), z + 0.02
        b.grid(lining if s > 0 else (lambda u, v, g=lining: g(1 - u, v)), n, 8, inside, frame=f, tint=(0.9, 0.9, 0.9), keep=True)
        b.tube([Vector((section(i / n, 1)[0], s * section(i / n, 1)[1], section(i / n, 1)[2] + 0.012)) for i in range(n + 1)], 0.03, rail, frame=f, segments=8)
        for i in range(1, 9):  # ribs
            u = 0.08 + i * 0.09
            b.tube([Vector((section(u, v / 6, -0.035)[0], s * max(0.0, section(u, v / 6, -0.035)[1]), section(u, v / 6, -0.035)[2] + 0.02)) for v in range(7)], 0.014, rail, frame=f, segments=5)
    b.tube([(section(u, 0)[0], 0, 0.0) for u in (0, 0.3, 0.6, 0.9, 1)] + [(section(1, v)[0] + 0.012, 0, section(1, v)[2]) for v in (0.3, 0.6, 0.85, 1.0)] + [(section(1, 1)[0] + 0.02, 0, section(1, 1)[2] + 0.12)],
           0.038, keel, frame=f, segments=8)
    if transom:
        pts = [(section(0, v / 10)[1], section(0, v / 10)[2]) for v in range(11)]
        x = section(0, 1)[0]
        outline = [(-y, z) for y, z in reversed(pts)] + [(y, z) for y, z in pts[1:]]
        for dx, way in ((-0.012, 1), (0.03, -1)):
            b._keep(b._add([(x + dx, y, z) for y, z in outline], [tuple(range(len(outline)))[::-way]], f, planks[-1] if way > 0 else inside, False))
    for k in range(seats):
        u = 0.16 + k * 0.56 / max(1, seats - 1)
        x, y, z = section(u, 0.72, -0.02)
        b.box((x, 0, z), (0.24, 2 * y, 0.035), rail, frame=f)
    return section


def oar(b, f, length, wood, tip):
    b.rod((0, 0, 0), (length * 0.76, 0, 0), 0.024, wood, frame=f, segments=8)
    b.box((length * 0.87, 0, 0), (length * 0.26, 0.13, 0.016), tip, frame=f)
    b.rod((-0.15, 0, 0), (0, 0, 0), 0.017, wood, frame=f, segments=8)
