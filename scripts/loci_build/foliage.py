"""Leaves, petals and needles as small opaque meshes.

They are too many and too small for the lightmap, so each leaf is lit here:
sun and sky visibility are ray-cast from the leaf, and the resulting colour is
stored on its vertices. The alpha channel holds how much the wind moves the
vertex (0 at the stem). The web player draws them unlit.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

LIT = "Lit"

# Outlines in the leaf's own XY plane, stem at the origin, tip along +Y, length 1.
SHAPES = {
    "bamboo": ([(0, 0, 0), (0.07, 0.3, 0.02), (0, 0.32, -0.02), (-0.07, 0.3, 0.02), (0.045, 0.7, -0.02), (0, 0.7, -0.05),
                (-0.045, 0.7, -0.02), (0, 1, -0.14)],
               [(0, 1, 2), (0, 2, 3), (2, 1, 4, 5), (3, 2, 5, 6), (5, 4, 7), (6, 5, 7)]),
    "leaf": ([(0, 0, 0), (0.26, 0.35, 0.05), (0, 0.4, -0.02), (-0.26, 0.35, 0.05), (0.2, 0.72, 0.02), (-0.2, 0.72, 0.02),
              (0, 1, -0.08)],
             [(0, 1, 2), (0, 2, 3), (2, 1, 4, 6), (3, 2, 6, 5)]),
    "ivy": ([(0, 0, 0), (0.42, 0.08, 0.04), (0.28, 0.38, 0.02), (0.5, 0.62, -0.03), (0.17, 0.66, 0), (0, 1.0, -0.06),
             (-0.17, 0.66, 0), (-0.5, 0.62, -0.03), (-0.28, 0.38, 0.02), (-0.42, 0.08, 0.04), (0, 0.42, -0.04)],
            [(0, 1, 2, 10), (10, 2, 3, 4), (10, 4, 5), (10, 5, 6), (10, 6, 7, 8), (10, 8, 9, 0)]),
    "blade": ([(-0.035, 0, 0), (0.035, 0, 0), (0.025, 0.5, 0.05), (-0.025, 0.5, 0.05), (0, 1, 0.2)],
              [(0, 1, 2, 3), (3, 2, 4)]),
    "needle": ([(-0.05, 0, 0), (0.05, 0, 0), (0, 1, 0)], [(0, 1, 2)]),
}


def _blossom():
    pts, faces = [(0, 0, -0.06)], []
    for i in range(5):
        a = i * 2 * math.pi / 5
        for da, r, z in ((-0.42, 0.62, 0.05), (-0.16, 1.0, 0.16), (0.16, 1.0, 0.16), (0.42, 0.62, 0.05)):
            pts.append((math.cos(a + da) * r * 0.5, math.sin(a + da) * r * 0.5, z))
        b = 1 + i * 4
        faces.append((0, b, b + 1, b + 2, b + 3))
    return pts, faces


def _frond(pairs=9, droop=0.25):
    """A conifer twig: a spine with needles on both sides, as one flat fan."""
    pts, faces = [], []
    for i in range(pairs):
        t = i / pairs
        y, z = t, -droop * t * t
        w = 0.34 * (1 - t) ** 0.7 + 0.05
        for s in (-1, 1):
            b = len(pts)
            pts += [(0, y - 0.03, z), (0, y + 0.05, z), (s * w, y + 0.2, z - 0.06)]
            faces.append((b, b + 1, b + 2) if s < 0 else (b, b + 2, b + 1))
    return pts, faces


SHAPES["blossom"] = _blossom()
SHAPES["frond"] = _frond()


def _blob(nu=10, nv=6):
    """A dark ball inside a crown, so no sky shows through. Centred at the stem."""
    pts = [(0.5 * math.sin(math.pi * j / nv) * math.cos(2 * math.pi * i / nu), 0.5 * math.cos(math.pi * j / nv),
            0.5 * math.sin(math.pi * j / nv) * math.sin(2 * math.pi * i / nu)) for j in range(nv + 1) for i in range(nu)]
    return pts, [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]


SHAPES["blob"] = _blob()
# A conifer bough: a drooping fan with toothed edges.
SHAPES["bough"] = ([(0, 0, 0), (0.2, 0.22, -0.02), (0.1, 0.34, 0.0), (0.25, 0.52, -0.07), (0.1, 0.62, -0.03), (0.16, 0.8, -0.11), (0, 1, -0.16),
                    (-0.16, 0.8, -0.11), (-0.1, 0.62, -0.03), (-0.25, 0.52, -0.07), (-0.1, 0.34, 0.0), (-0.2, 0.22, -0.02), (0, 0.5, 0.05)],
                   [(0, 1, 2, 12), (2, 3, 4, 12), (4, 5, 6, 12), (6, 7, 8, 12), (8, 9, 10, 12), (10, 11, 0, 12)])


def _fir(pairs=9):
    """A fir bough close up: a stem with drooping sprigs on both sides."""
    pts, faces = [(-0.035, 0, 0), (0.035, 0, 0), (0, 1, -0.16)], [(0, 1, 2)]
    for k in range(pairs):
        t = 0.04 + 0.86 * k / (pairs - 1)
        length = 0.36 * (1 - t) ** 0.65 * (0.75 + 0.25 * ((k * 7) % 3) / 2) + 0.07
        z = -0.16 * t * t
        for s in (-1, 1):
            i = len(pts)
            pts += [(0, t - 0.045, z), (0, t + 0.05, z), (s * length, t + 0.2 + 0.25 * length, z - 0.12 * length - 0.01)]
            faces.append((i, i + 1, i + 2) if s < 0 else (i + 1, i, i + 2))
    return pts, faces


SHAPES["fir"] = _fir()
# A cheap leaf for things far away: two triangles folded along the vein.
SHAPES["far"] = ([(0, 0, 0), (0.3, 0.45, 0.06), (0, 1, -0.06), (-0.3, 0.45, 0.06)], [(0, 1, 2), (0, 2, 3)])


def leaf_object(collection, name, verts, faces, cols):
    """An object the exporter treats as foliage: `cols` holds its finished light
    (divided by the palace's foliageRange) and, in alpha, how much it sways."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    mesh.shade_smooth()  # shared vertices: half the download
    attr = mesh.color_attributes.new(LIT, 'FLOAT_COLOR', 'POINT')
    attr.data.foreach_set("color", np.array(cols, dtype=np.float32).ravel())
    mesh.color_attributes.active_color = attr
    mat = bpy.data.materials.get("Loci_Foliage") or bpy.data.materials.new("Loci_Foliage")
    mat.use_backface_culling = False
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj["loci_nocollide"] = True
    obj["loci_foliage"] = True
    return obj


class Foliage:
    """Collects leaves, then builds one object per material."""

    def __init__(self, name, seed=1, sway=1.0):
        self.name = name
        self.rng = random.Random(seed)
        self.items = []  # (matrix, shape, colour, outward normal, sway at the leaf's stem)
        self.sway = sway

    def add(self, shape, position, direction, size, colour, out=None, sway=1.0, roll=None, vary=0.18, width=1.0):
        """`direction`: where the tip points. `out`: the crown's outward
        direction here, used for soft shading (default: the direction)."""
        d = Vector(direction)
        q = d.to_track_quat('Y', 'Z').to_matrix().to_4x4()
        r = self.rng.uniform(0, 2 * math.pi) if roll is None else roll
        m = Matrix.Translation(position) @ q @ Matrix.Rotation(r, 4, 'Y') @ Matrix.Diagonal((size * width, size, size, 1))
        k = 1 + self.rng.uniform(-vary, vary)
        c = [max(0, v * k * (1 + self.rng.uniform(-vary, vary) * 0.4)) for v in colour]
        self.items.append((m, shape, c, Vector(out).normalized() if out is not None else d.normalized(), sway))

    def shingle(self, shape, position, out, size, colour, lift=0.45, **options):
        """A leaf on the skin of a crown: it lies along the surface, tip a
        little raised, face outwards, so the crown looks full from anywhere."""
        out = Vector(out).normalized()
        side = out.orthogonal().normalized()
        a = self.rng.uniform(0, 2 * math.pi)
        d = side * math.cos(a) + out.cross(side) * math.sin(a) + out * self.rng.uniform(0.1, 2 * lift) - Vector((0, 0, 0.35))
        local = d.to_track_quat('Y', 'Z').to_matrix().transposed() @ out
        self.add(shape, position, d, size, colour, out=out, roll=math.atan2(local.x, local.z) + self.rng.uniform(-0.5, 0.5), **options)

    def build(self, collection, light, occluders=None, scale=1.0):
        """light: a Light. occluders: a BVHTree to ray-cast against (or None).
        scale: HDR range; stored colours are divided by it."""
        verts, faces, cols = [], [], []
        for m, shape, c, out, sway in self.items:
            pts, fs = SHAPES[shape]
            centre = m @ Vector((0, 0.5, 0))
            n = (m.to_3x3() @ Vector((0, 0, 1))).normalized()
            lit = light.shade(centre, out, n, occluders)
            col = [a * b / scale for a, b in zip(c, lit)]
            b = len(verts)
            for p in pts:
                verts.append(m @ Vector(p))
                # a little darker at the stem, brighter at the tip
                g = 0.78 + 0.34 * min(1, abs(p[1]) + abs(p[0]))
                cols.append((*[min(1.0, v * g) for v in col], min(1.0, sway * (0.35 + 0.65 * min(1, max(0, p[1]))))))
            faces += [tuple(b + i for i in f) for f in fs]
        obj = leaf_object(collection, self.name, verts, faces, cols)
        print(f"[foliage] {self.name}: {len(self.items)} leaves, {len(faces)} faces")
        return obj


class Light:
    """Sun, sky and lamps for lighting leaves outside the lightmap. Units match
    Cycles: a sun of strength E gives irradiance E, a sky of radiance L gives pi*L."""

    def __init__(self, sun_dir=None, sun=(0, 0, 0), sky=(0.2, 0.2, 0.2), ground=(0.1, 0.1, 0.08), lamps=(), samples=7):
        self.sun_dir = Vector(sun_dir).normalized() if sun_dir else None
        self.sun, self.sky, self.ground, self.lamps = sun, sky, ground, lamps
        rng = random.Random(3)
        self.dirs = []
        for i in range(samples):
            z = (i + 0.5) / samples
            a = i * 2.39996 + rng.random() * 0.3
            r = math.sqrt(1 - z * z)
            self.dirs.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))

    def shade(self, p, out, n, bvh):
        """Radiance of a white leaf (times its colour gives what you see)."""
        start = p + out * 0.04
        open_sky = 1.0
        if bvh:
            blocked = sum(1 for d in self.dirs if bvh.ray_cast(start, d, 12)[0] is not None)
            open_sky = 1 - blocked / len(self.dirs) * 0.85
        up = 0.5 + 0.5 * out.z
        e = [math.pi * (s * open_sky * (0.35 + 0.65 * up) + g * (1 - up)) for s, g in zip(self.sky, self.ground)]
        if self.sun_dir:
            vis = 1.0
            if bvh and bvh.ray_cast(start, self.sun_dir, 60)[0] is not None:
                vis = 0.12  # light still filters through leaves
            # half the light goes through a leaf: lit from either side
            face = 0.35 + 0.65 * abs(n.dot(self.sun_dir))
            wrap = max(0.0, 0.35 + 0.65 * out.dot(self.sun_dir))
            e = [a + s * vis * face * wrap for a, s in zip(e, self.sun)]
        for pos, colour, power in self.lamps:
            d = Vector(pos) - p
            r2 = max(0.05, d.length_squared)
            if bvh and bvh.ray_cast(start, d.normalized(), math.sqrt(r2) - 0.3)[0] is not None:
                continue
            k = power / (4 * math.pi * math.pi * r2) * (0.4 + 0.6 * max(0, out.dot(d.normalized())))
            e = [a + c * k * math.pi / 3 for a, c in zip(e, colour)]
        return [v / math.pi for v in e]


def solids(coll):
    """What casts shade on leaves: all of a palace but its leaves and invisible walls."""
    return occluders([o for o in coll.all_objects if not o.get("loci_collider") and not o.get("loci_foliage")])


def occluders(objects):
    """BVH of objects (modifiers ignored) in world space."""
    verts, polys = [], []
    for obj in objects:
        if obj.type != 'MESH':
            continue
        b = len(verts)
        mw = obj.matrix_world
        verts += [mw @ v.co for v in obj.data.vertices]
        polys += [[b + i for i in p.vertices] for p in obj.data.polygons]
    return BVHTree.FromPolygons(verts, polys)
