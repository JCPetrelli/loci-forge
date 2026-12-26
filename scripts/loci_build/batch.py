"""Batch: accumulate many primitives, each with its own material, into one mesh.

One object per piece of furniture keeps the outliner readable and the scene
fast. Positions are world-space; `frame` (a 4x4 matrix) places a group of
primitives together, e.g. a chair built in its own local space.

Every primitive gets texture coordinates in metres (UV map "Tile"), laid out in
its own space with the grain along its longest side, shifted at random so no
two boards show the same knot, and a slightly different brightness ("Tint").
"""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

TILE_UV = "Tile"
TINT = "Tint"  # stored halved, so parts can be up to twice as bright
CHART = "Chart"  # face flag: the Tile map lays this part out flat, see _add


def _rotation(rot):
    if isinstance(rot, Matrix):
        return rot.to_4x4()
    return Euler(rot).to_matrix().to_4x4()


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def frame(location, yaw=0.0):
    """Local frame at `location`, turned `yaw` radians around Z."""
    return Matrix.Translation(location) @ Matrix.Rotation(yaw, 4, 'Z')


def curve(points, steps=6):
    """A smooth line through the points (Catmull-Rom), for hoses and ropes."""
    p = [Vector(q) for q in points]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for k in range(steps):
            t = k / steps
            out.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2)
    return out + [p[-2]]


def look(axis):
    """Rotation that turns local Z towards `axis`."""
    return Vector(axis).to_track_quat('Z', 'Y').to_matrix().to_4x4()


class Batch:
    """Primitives merged into one mesh; each primitive's material gets a slot
    on first use."""

    def __init__(self, name, seed=None, courses=False):
        self.name = name
        self.courses = courses  # masonry: rows stay level and run on from block to block
        self.materials = []
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new(TILE_UV)
        self.tint = self.bm.loops.layers.float_color.new(TINT)
        self.chart = self.bm.faces.layers.int.new(CHART)
        self.rng = random.Random(seed if seed is not None else name)
        self.kept = set()  # faces that already look the right way: build() leaves them alone

    # -- shared plumbing --------------------------------------------------------

    def _matrix(self, center, rot, frame):
        m = Matrix.Translation(center) @ _rotation(rot)
        return frame @ m if frame is not None else m

    def _finish(self, faces, mat, smooth, tint=None):
        """Material, shading and tint for new faces whose UVs are already set."""
        if mat not in self.materials:
            self.materials.append(mat)
        index = self.materials.index(mat)
        j = mat.get("loci_jitter", 0.1)
        k = 0.5 * (1 + self.rng.uniform(-j, j))
        c = tuple(min(1.0, k * v) for v in (tint or (1, 1, 1))) + (1.0,)
        for f in faces:
            f.material_index = index
            f.smooth = smooth
            for loop in f.loops:
                loop[self.tint] = c

    def _box_uv(self, faces, local, up=None, m=None):
        """Project faces along their dominant local axis; u runs along the
        primitive's longest side. `local` maps vert -> local position."""
        pts = list(local.values())
        size = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
        order = sorted(range(3), key=lambda i: -size[i])
        ou, ov = self.rng.uniform(0, 7), self.rng.uniform(0, 7)
        if up is not None:
            order = [i for i in order if i != up] + [up]
            ou, ov = 0.0, m.translation.z
        for f in faces:
            p = [local[l.vert] for l in f.loops]
            n = Vector((0, 0, 0))
            for i in range(1, len(p) - 1):
                n += (p[i] - p[0]).cross(p[i + 1] - p[0])
            drop = max(range(3), key=lambda i: abs(n[i]))
            a, b = [i for i in order if i != drop]
            for l, q in zip(f.loops, p):
                l[self.uv].uv = (q[a] + ou, q[b] + ov)

    def _add(self, points, faces, m, mat, smooth, uvs=None, tint=None, chart=True, keep=False):
        """Raw mesh from local points; `uvs` per face corner, or box-projected.
        chart: the given uvs lay the part out flat without overlaps, so the
        exporter can use the same layout for the lightmap. keep: the winding is
        right as given, build() must not guess it."""
        verts = [self.bm.verts.new(m @ Vector(p)) for p in points]
        made = []
        for i, idx in enumerate(faces):
            try:
                f = self.bm.faces.new([verts[k] for k in idx])
            except ValueError:
                continue
            made.append(f)
            if uvs:
                f[self.chart] = int(chart)
                for l, t in zip(f.loops, uvs[i]):
                    l[self.uv].uv = t
        if not uvs:
            up = max(range(3), key=lambda i: abs(m.col[i].z)) if self.courses else None
            self._box_uv(made, {v: Vector(p) for v, p in zip(verts, points)}, up, m)
        self._finish(made, mat, smooth, tint)
        if keep:
            self.kept.update(made)
        return made

    # -- primitives ---------------------------------------------------------------

    def box(self, center, size, mat, rot=(0, 0, 0), frame=None, tint=None):
        x, y, z = (s / 2 for s in size)
        pts = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        self._add(pts, faces, self._matrix(center, rot, frame), mat, False, tint=tint)

    def lathe(self, center, profile, mat, rot=(0, 0, 0), frame=None, segments=32, smooth=True, cap=True, tint=None):
        """Turn a profile [(radius, z), ...] round the local Z axis. Repeat a
        point for a crisp edge."""
        m = self._matrix(center, rot, frame)
        ou, ov = self.rng.uniform(0, 7), self.rng.uniform(0, 7)
        rmean = max(r for r, _ in profile) or 0.01
        pts, faces, uvs = [], [], []
        rows, v, prev = [], 0.0, None
        for r, z in profile:
            if prev:
                v += math.hypot(r - prev[0], z - prev[1])
            prev = (r, z)
            row = len(pts)
            for i in range(segments):
                a = 2 * math.pi * i / segments
                pts.append((r * math.cos(a), r * math.sin(a), z))
            rows.append((row, v))
        for (r0, v0), (r1, v1) in zip(rows, rows[1:]):
            if abs(v1 - v0) < 1e-6:
                continue
            for i in range(segments):
                j = (i + 1) % segments
                faces.append((r0 + i, r0 + j, r1 + j, r1 + i))
                u0, u1 = (2 * math.pi * rmean * k / segments + ou for k in (i, i + 1))
                uvs.append(((v0 + ov, u0), (v0 + ov, u1), (v1 + ov, u1), (v1 + ov, u0)))
        if cap:
            for (row, _), flip in ((rows[0], True), (rows[-1], False)):
                if math.hypot(*pts[row][:2]) < 1e-5:
                    continue
                idx = [row + i for i in range(segments)]
                faces.append(tuple(reversed(idx)) if flip else tuple(idx))
                uvs.append([(pts[k][0] + ou, pts[k][1] + ov) for k in faces[-1]])
        made = self._add(pts, faces, m, mat, smooth, uvs, tint)
        if cap:
            for f in made:
                if len(f.verts) > 4:
                    f.smooth = False

    def cyl(self, center, r_bottom, r_top, depth, mat, rot=(0, 0, 0), frame=None, segments=24, smooth=True, tint=None):
        d = depth / 2
        self.lathe(center, [(r_bottom, -d), (r_top, d)], mat, rot, frame, segments, smooth, tint=tint)

    def sphere(self, center, radii, mat, rot=(0, 0, 0), frame=None, segments=20, tint=None):
        n = segments // 2 + 2
        m = self._matrix(center, rot, frame) @ Matrix.Diagonal((*radii, 1.0))
        r = max(radii)
        pts, faces, uvs = [], [], []
        ou, ov = self.rng.uniform(0, 7), self.rng.uniform(0, 7)
        for j in range(n + 1):
            t = math.pi * j / n
            for i in range(segments):
                a = 2 * math.pi * i / segments
                pts.append((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t)))
        for j in range(n):
            for i in range(segments):
                k = (i + 1) % segments
                idx = [j * segments + i, j * segments + k, (j + 1) * segments + k, (j + 1) * segments + i]
                uv = [(ou + math.pi * r * (q % segments if q % segments or p in (0, 3) else segments) / segments * 1.4,
                       ov + math.pi * r * (q // segments) / n) for p, q in enumerate(idx)]
                if j == 0:
                    idx, uv = idx[1:], uv[1:]
                elif j == n - 1:
                    idx, uv = idx[:3], uv[:3]
                faces.append(idx)
                uvs.append(uv)
        self._add(pts, faces, m, mat, True, uvs, tint)

    def torus(self, center, major, minor, mat, rot=(0, 0, 0), frame=None, segments=48, ring=10, tint=None, arc=1.0):
        """Torus lying in the local XY plane; arc < 1 leaves it open."""
        m = self._matrix(center, rot, frame)
        pts, faces, uvs = [], [], []
        ou = self.rng.uniform(0, 7)
        rows = segments if arc >= 1 else segments + 1
        for i in range(rows):
            a = 2 * math.pi * arc * i / segments
            for j in range(ring):
                b = 2 * math.pi * j / ring
                r = major + minor * math.cos(b)
                pts.append((r * math.cos(a), r * math.sin(a), minor * math.sin(b)))
        for i in range(segments):
            for j in range(ring):
                n, k = (i + 1) % rows, (j + 1) % ring
                faces.append((i * ring + j, n * ring + j, n * ring + k, i * ring + k))
                u0, u1 = (ou + 2 * math.pi * major * arc * q / segments for q in (i, i + 1))
                v0, v1 = (2 * math.pi * minor * q / ring for q in (j, j + 1))
                uvs.append(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
        self._add(pts, faces, m, mat, True, uvs, tint)

    def rod(self, start, end, radius, mat, frame=None, segments=12, top=None, tint=None):
        """Cylinder from `start` to `end` (radius `top` at the end)."""
        start, end = Vector(start), Vector(end)
        axis = end - start
        self.cyl((start + end) / 2, radius, radius if top is None else top, axis.length, mat, rot=look(axis),
                 frame=frame, segments=segments, tint=tint)

    def tube(self, points, radii, mat, frame=None, segments=10, tint=None, cap=True):
        """A smooth tube along points (branches, hoses, rails). `radii`: one
        number or one per point."""
        pts3 = [Vector(p) for p in points]
        if not hasattr(radii, "__len__"):
            radii = [radii] * len(pts3)
        m = frame if frame is not None else Matrix.Identity(4)
        pts, faces, uvs = [], [], []
        ou, ov = self.rng.uniform(0, 7), self.rng.uniform(0, 7)
        up = None
        length = 0.0
        lengths = []
        for i, p in enumerate(pts3):
            d = (pts3[min(i + 1, len(pts3) - 1)] - pts3[max(i - 1, 0)]).normalized()
            if up is None:
                up = d.orthogonal().normalized()
            up = (up - d * up.dot(d)).normalized()
            side = d.cross(up)
            if i:
                length += (p - pts3[i - 1]).length
            lengths.append(length)
            for k in range(segments):
                a = 2 * math.pi * k / segments
                pts.append(p + (up * math.cos(a) + side * math.sin(a)) * radii[i])
        rmax = max(radii)
        for i in range(len(pts3) - 1):
            for k in range(segments):
                n = (k + 1) % segments
                faces.append((i * segments + k, i * segments + n, (i + 1) * segments + n, (i + 1) * segments + k))
                a0, a1 = (ov + 2 * math.pi * rmax * q / segments for q in (k, k + 1))
                u0, u1 = lengths[i] + ou, lengths[i + 1] + ou
                uvs.append(((u0, a0), (u0, a1), (u1, a1), (u1, a0)))
        if cap:
            for base, flip in ((0, True), ((len(pts3) - 1) * segments, False)):
                idx = [base + k for k in range(segments)]
                faces.append(tuple(reversed(idx)) if flip else tuple(idx))
                uvs.append([(ou - 0.1 + rmax * math.cos(2 * math.pi * k / segments), ov + rmax * math.sin(2 * math.pi * k / segments)) for k in idx])
        self._add(pts, faces, m, mat, True, uvs, tint)

    def prism(self, outline, depth, mat, center=(0, 0, 0), rot=(0, 0, 0), frame=None, smooth=False, tint=None):
        """Extrude a 2D outline [(x, y), ...] (counter-clockwise) by `depth`,
        centred on the local XY plane."""
        n = len(outline)
        d = depth / 2
        pts = [(x, y, -d) for x, y in outline] + [(x, y, d) for x, y in outline]
        faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self._add(pts, faces, self._matrix(center, rot, frame), mat, smooth, tint=tint)

    def rock(self, center, radii, mat, rot=(0, 0, 0), frame=None, detail=3, rough=0.25, tint=None, flat=0.0):
        """A boulder: a noisy icosphere with a few planar cuts. flat > 0 slices the top."""
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=detail, radius=1.0)
        seed = Vector([self.rng.uniform(-50, 50) for _ in range(3)])
        cuts = [Vector([self.rng.gauss(0, 1) for _ in range(3)]).normalized() for _ in range(9)]
        dist = [self.rng.uniform(0.62, 0.95) for _ in cuts]
        if flat:
            cuts.append(Vector((0, 0, 1)))
            dist.append(1 - flat)
        pts = []
        for v in tmp.verts:
            p = v.co.copy()
            p *= 1 + rough * noise.fractal(p * 1.3 + seed, 0.9, 2.0, 4)
            for c, d in zip(cuts, dist):
                over = p.dot(c) - d
                if over > 0:
                    p -= c * over * 0.88
            pts.append(Vector((p.x * radii[0], p.y * radii[1], p.z * radii[2])))
        faces = [[v.index for v in f.verts] for f in tmp.faces]
        tmp.free()
        self._add(pts, faces, self._matrix(center, rot, frame), mat, True, tint=tint)

    def grid(self, fn, nu, nv, mat, smooth=True, tint=None, uv=None, frame=None, keep=False):
        """Surface from fn(u, v) -> point, u and v in 0..1. UVs follow arc
        length unless `uv(u, v)` gives them. Used for terrain, cloth, roofs.
        keep: it is seen from the side u x v points to; otherwise build() guesses."""
        m = frame if frame is not None else Matrix.Identity(4)
        pts = [Vector(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
        w = nu + 1
        ou, ov = self.rng.uniform(0, 7), self.rng.uniform(0, 7)
        if uv is None:
            lu = [0.0]
            mid = (nv // 2) * w
            for i in range(nu):
                lu.append(lu[-1] + (pts[mid + i + 1] - pts[mid + i]).length)
            lv = [0.0]
            for j in range(nv):
                lv.append(lv[-1] + (pts[(j + 1) * w + nu // 2] - pts[j * w + nu // 2]).length)
            at = lambda i, j: (lu[i] + ou, lv[j] + ov)  # noqa: E731
        else:
            at = lambda i, j: uv(i / nu, j / nv)  # noqa: E731
        faces, uvs = [], []
        for j in range(nv):
            for i in range(nu):
                faces.append((j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i))
                uvs.append((at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)))
        self._add(pts, faces, m, mat, smooth, uvs, tint, chart=uv is None, keep=keep)

    def sheet(self, fn, nu, nv, mat, thick=0.012, frame=None, tint=(1, 1, 1)):
        """Cloth from fn(u, v), seen from both sides: two skins, each facing away
        from the other, so neither bakes black."""
        p = [[Vector(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]

        def skin(side):
            def at(u, v):
                i, j = round(u * nu), round(v * nv)
                i = i if side > 0 else nu - i
                du = p[j][min(nu, i + 1)] - p[j][max(0, i - 1)]
                dv = p[min(nv, j + 1)][i] - p[max(0, j - 1)][i]
                n = du.cross(dv)
                return p[j][i] + (n.normalized() if n.length > 1e-9 else Vector()) * side * thick / 2
            return at
        for side in (1, -1):
            self.grid(skin(side), nu, nv, mat, tint=tint, frame=frame, keep=True)

    def decal(self, center, size, mat, rot=(0, 0, 0), frame=None):
        """An image on a flat card: width along local x, height along local y,
        seen from local +Z."""
        x, y = size[0] / 2, size[1] / 2
        self._add([(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0)], [(0, 1, 2, 3)], self._matrix(center, rot, frame),
                  mat, False, [((0, 0), (1, 0), (1, 1), (0, 1))], keep=True)

    def disc(self, center, radius, mat, rot=(0, 0, 0)):
        """A round image seen from local +Z: a dial."""
        segments = 48
        ring = [(math.cos(2 * math.pi * i / segments), math.sin(2 * math.pi * i / segments)) for i in range(segments)]
        self._add([(x * radius, y * radius, 0) for x, y in ring] + [(0, 0, 0)], [(segments, i, (i + 1) % segments) for i in range(segments)], self._matrix(center, rot, None), mat, False,
                  [[(0.5, 0.5)] + [(0.5 + ring[k % segments][0] / 2, 0.5 + ring[k % segments][1] / 2) for k in (i, i + 1)] for i in range(segments)], keep=True)

    def pillow(self, center, size, mat, yaw=0.0, nu=10, nv=6, seed=0.0):
        """Snow lying on something: a soft-edged cushion size = (x, y, thickness)."""
        sx, sy, h = size
        f = frame(center, yaw)

        def surface(u, v):
            a, c = 2 * u - 1, 2 * v - 1
            soft = (max(0.0, 1 - a ** 8) * max(0.0, 1 - c ** 6)) ** 0.4
            lump = 0.82 + 0.3 * noise.noise(Vector((a * sx * 0.9 + seed, c * sy * 0.9, seed * 1.7)))
            return (a * sx / 2 * (1 + 0.012 * soft), c * sy / 2, h * soft * lump)
        self.grid(surface, nu, nv, mat, frame=f, tint=(1, 1, 1))

    # -- output ---------------------------------------------------------------------

    def build(self, collection, bevel=0.0, nocollide=False, recalc=True, far=False):
        """Make the object. far: scenery nobody gets near, which gets by with a
        quarter of the lightmap resolution."""
        if recalc:
            bmesh.ops.recalc_face_normals(self.bm, faces=[f for f in self.bm.faces if f not in self.kept])
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mat in self.materials:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        if bevel:
            mod = obj.modifiers.new("Bevel", 'BEVEL')
            mod.width = bevel
            mod.segments = 2
            mod.limit_method = 'ANGLE'
            mod.harden_normals = True
        if nocollide:
            obj["loci_nocollide"] = True
        if far:
            obj["loci_far"] = True
        return obj
