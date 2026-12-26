"""Decide what goes into the export, and turn it into plain, single-user meshes."""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from loci_walker.character import COLLECTION as PLAYER_COLLECTION
from loci_walker.geometry import is_volume_only, principled

GEOMETRY_TYPES = {'MESH', 'CURVE', 'SURFACE', 'FONT', 'META'}


def select_only(objects):
    """Select exactly `objects`, the first one active (what most operators expect)."""
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def materials_of(objects):
    return {s.material for o in objects for s in o.material_slots
            if s.material and s.material.node_tree}


def is_glass(mat):
    """Transparent materials are exported unbaked and drawn see-through."""
    if mat is None or not mat.node_tree:
        return False
    if getattr(mat, "surface_render_method", "") == 'BLENDED' or getattr(mat, "blend_method", "") == 'BLEND':
        return True
    bsdf = principled(mat)
    if bsdf is None:
        return False
    transmission = next((s for s in bsdf.inputs if s.identifier == "Transmission Weight"), None)
    return transmission is not None and not transmission.is_linked and transmission.default_value > 0.5


def _in_player(obj):
    return any(c.name == PLAYER_COLLECTION for c in obj.users_collection)


def collect(scene):
    """Renderable, visible geometry; plus the objects to hide while baking."""
    keep, hide = [], []
    for obj in scene.objects:
        if obj.type not in GEOMETRY_TYPES:
            continue
        if _in_player(obj) or obj.particle_systems or is_volume_only(obj):
            hide.append(obj)
            continue
        if obj.hide_render or not obj.visible_get():
            continue
        keep.append(obj)
    return keep, hide


def realize(objects):
    """Replace every object's data with a single-user mesh, modifiers applied."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    result = []
    for obj in objects:
        mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph),
                                               preserve_all_data_layers=True, depsgraph=depsgraph)
        if not mesh.polygons:
            continue
        if obj.type == 'MESH':
            obj.modifiers.clear()
            obj.data = mesh
            target = obj
        else:  # curves, text: swap in a mesh object at the same place
            target = bpy.data.objects.new(obj.name + "_mesh", mesh)
            for coll in obj.users_collection:
                coll.objects.link(target)
            target.matrix_world = obj.matrix_world
            for key in obj.keys():
                target[key] = obj[key]
            obj.hide_render = True
        result.append(target)
    return result


def split_glass(obj):
    """Move glass faces into their own object. Returns (solid or None, glass or None)."""
    glass_slots = {i for i, s in enumerate(obj.material_slots) if is_glass(s.material)}
    if not glass_slots:
        return obj, None
    faces_glass = [p.material_index in glass_slots for p in obj.data.polygons]
    if all(faces_glass):
        return None, obj
    glass = obj.copy()
    glass.data = obj.data.copy()
    glass.name = obj.name + "_glass"
    for coll in obj.users_collection:
        coll.objects.link(glass)
    for target, drop_glass in ((obj, True), (glass, False)):
        bm = bmesh.new()
        bm.from_mesh(target.data)
        doomed = [f for f in bm.faces if (f.material_index in glass_slots) == drop_glass]
        bmesh.ops.delete(bm, geom=doomed, context='FACES')
        bm.to_mesh(target.data)
        bm.free()
    return obj, glass


def world_area(obj):
    s = obj.matrix_world.to_scale()
    factor = (abs(s.x * s.y * s.z)) ** (2 / 3)
    areas = np.empty(len(obj.data.polygons), dtype=np.float32)
    obj.data.polygons.foreach_get("area", areas)
    return float(areas.sum()) * factor


def cull_exterior(obj, bounds, margin=0.02):
    """Delete faces nobody inside the room can see: outside the interior box,
    and facing away from every corner of it (the outside of walls, the roof's
    top, the floor's underside). A face that any part of the room can see, such
    as the rim of a roof opening or a window jamb, stays."""
    lo = [b - margin for b in bounds[:3]]
    hi = [b + margin for b in bounds[3:]]
    corners = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    mw = obj.matrix_world
    normal_matrix = mw.to_3x3().inverted_safe().transposed()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    doomed = []
    for f in bm.faces:
        c = mw @ f.calc_center_median()
        if all(lo[i] <= c[i] <= hi[i] for i in range(3)):
            continue
        n = normal_matrix @ f.normal
        if all(sum(n[i] * (q[i] - c[i]) for i in range(3)) <= 0 for q in corners):
            doomed.append(f)
    if doomed:
        bmesh.ops.delete(bm, geom=doomed, context='FACES')
        bm.to_mesh(obj.data)
    bm.free()
    return len(obj.data.polygons) > 0


def _directions():
    """The hemisphere round +Z, steepest first."""
    out = [Vector((0, 0, 1))]
    for tilt, n in ((40, 6), (70, 8), (84, 8)):
        for i in range(n):
            a, t = 2 * math.pi * (i + tilt / 90) / n, math.radians(tilt)
            out.append(Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))))
    return out


def cull_hidden(objects, lift=0.0015, near=0.03, smallest=2e-5):
    """Delete faces that lie inside, or flat against, something solid: they are
    never seen, waste lightmap space and bake black next to visible faces.
    Of faces in exactly the same place only the first stays. A face goes when, from every sample point on it, every ray meets the inside
    of a surface or something closer than `near`. Returns how many went."""
    verts, polys = [], []
    for obj in objects:
        base = len(verts)
        verts += [obj.matrix_world @ v.co for v in obj.data.vertices]
        polys += [tuple(base + i for i in p.vertices) for p in obj.data.polygons]
    tree = BVHTree.FromPolygons(verts, polys)
    directions = _directions()

    def buried(point, frame):
        for d in directions:
            ray = frame @ d
            hit, normal, _, distance = tree.ray_cast(point, ray)
            if hit is None or (distance > near and normal.dot(ray) < 0):
                return False
        return True

    seen = set()
    k = gone = 0
    for obj in objects:
        doomed = []
        for i, _ in enumerate(obj.data.polygons):
            pts = [verts[j] for j in polys[k]]
            k += 1
            n = Vector((0, 0, 0))
            for a, b in zip(pts[1:], pts[2:]):
                n += (a - pts[0]).cross(b - pts[0])
            if n.length / 2 < smallest:
                continue
            area = n.length / 2
            n.normalize()
            centre = sum(pts, Vector((0, 0, 0))) / len(pts)
            key = tuple(round(v, 4) for v in (*centre, area, *(abs(x) for x in n)))
            if key in seen:  # two faces in the same place shade each other black
                doomed.append(i)
                continue
            seen.add(key)
            samples = [centre] + [centre.lerp(p, t) for t in (0.97, 0.71, 0.37) for p in pts]
            samples += [centre.lerp((p + q) / 2, 0.97) for p, q in zip(pts, pts[1:] + pts[:1])]
            frame = n.to_track_quat('Z', 'Y').to_matrix() if n.length else Matrix.Identity(3)
            if all(buried(p + n * lift, frame) for p in samples):
                doomed.append(i)
        if doomed:
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in doomed], context='FACES')
            bm.to_mesh(obj.data)
            bm.free()
            gone += len(doomed)
    return gone
