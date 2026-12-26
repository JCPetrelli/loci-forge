"""Group objects into lightmap atlases and lay out their UVs.

Two UV maps leave Blender: "Tile" (texture coordinates in metres, made by the
modelling toolkit) and "Light" (the lightmap). Objects without a Tile map get
one here, projected part by part with the grain along the longest side.
"""
import math
import random

import bmesh
import bpy
import numpy as np

from loci_build.batch import CHART, TILE_UV, TINT

from .collect import select_only

LIGHT_UV = "Light"
PACKING = 0.55  # share of an atlas that islands actually cover


def group(areas, size, density):
    """Split objects into atlases so each holds about the same texel density
    (`density` pixels per metre). `areas` maps object -> world area.
    Biggest objects first, greedy fill."""
    budget = (size / density) ** 2 * PACKING
    atlases, current, used = [], [], 0.0
    for obj, area in sorted(areas.items(), key=lambda kv: kv[1], reverse=True):
        if current and used + area > budget:
            atlases.append(current)
            current, used = [], 0.0
        current.append(obj)
        used += area
    if current:
        atlases.append(current)
    return atlases


def project_tile_uv(obj):
    """Box-project every loose part in metres, u along its longest side."""
    rng = random.Random(obj.name)
    scale = obj.matrix_world.to_scale()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.new(TILE_UV)
    tint = bm.loops.layers.float_color.new(TINT)
    seen = set()
    for seed in bm.verts:
        if seed in seen:
            continue
        part, stack = [], [seed]
        seen.add(seed)
        while stack:
            v = stack.pop()
            part.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o not in seen:
                    seen.add(o)
                    stack.append(o)
        size = [(max(v.co[i] for v in part) - min(v.co[i] for v in part)) * scale[i] for i in range(3)]
        order = sorted(range(3), key=lambda i: -size[i])
        ou, ov, k = rng.uniform(0, 7), rng.uniform(0, 7), 0.5 * rng.uniform(0.88, 1.12)
        for f in {f for v in part for f in v.link_faces}:
            drop = max(range(3), key=lambda i: abs(f.normal[i]))
            a, b = [i for i in order if i != drop]
            for l in f.loops:
                co = l.vert.co
                l[uv].uv = (co[a] * scale[a] + ou, co[b] * scale[b] + ov)
                l[tint] = (k, k, k, 1)
    bm.to_mesh(obj.data)
    bm.free()


def prepare(obj):
    """Exactly two UV maps (Tile, Light) and one colour attribute (Tint)."""
    mesh = obj.data
    if TILE_UV not in mesh.uv_layers:
        for layer in list(mesh.uv_layers):
            mesh.uv_layers.remove(layer)
        project_tile_uv(obj)
    for layer in [l for l in mesh.uv_layers if l.name != TILE_UV]:
        mesh.uv_layers.remove(layer)
    colours = np.full((len(mesh.loops), 4), 0.5, dtype=np.float32)
    colours[:, 3] = 1
    old = mesh.color_attributes.get(TINT)
    if old is not None and old.domain == 'CORNER':
        old.data.foreach_get("color", colours.ravel())
    for a in list(mesh.color_attributes):
        mesh.color_attributes.remove(a)
    attr = mesh.color_attributes.new(TINT, 'FLOAT_COLOR', 'CORNER')
    attr.data.foreach_set("color", colours.ravel())
    mesh.color_attributes.active_color = attr
    layer = mesh.uv_layers.new(name=LIGHT_UV)
    mesh.uv_layers.active = layer
    for a in [a for a in mesh.attributes if not a.is_required and not a.is_internal
              and a.name not in (TILE_UV, LIGHT_UV, TINT, CHART, "material_index", "sharp_face", "sharp_edge", "custom_normal")]:
        try:
            mesh.attributes.remove(a)
        except RuntimeError:
            pass


def _islands(loop_vertex, loop_next, uv):
    """Island number of every loop: loops joined by faces, or by sharing both
    a vertex and a UV position."""
    keys = np.stack([loop_vertex, np.round(uv[:, 0] * 1e6), np.round(uv[:, 1] * 1e6)], axis=1).astype(np.int64)
    order = np.lexsort(keys.T)
    fresh = np.ones(len(order), dtype=bool)
    fresh[1:] = (keys[order[1:]] != keys[order[:-1]]).any(axis=1)
    node = np.empty(len(order), dtype=np.int64)
    node[order] = np.cumsum(fresh) - 1
    a, b = node, node[loop_next]
    label = np.arange(node.max() + 1)
    while True:
        low = np.minimum(label[a], label[b])
        new = label.copy()
        np.minimum.at(new, label[a], low)
        np.minimum.at(new, label[b], low)
        new = new[new]
        if (new == label).all():
            return np.unique(label[node], return_inverse=True)[1]
        label = new


def widen(objects, least):
    """Stretch islands narrower than `least` (in UV units): a sliver that no
    pixel centre falls on would bake black. Returns (islands, widened)."""
    total = wide = 0
    for obj in objects:
        mesh = obj.data
        n = len(mesh.loops)
        uv = np.empty(n * 2, dtype=np.float32)
        layer = mesh.uv_layers[LIGHT_UV]
        layer.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        vertex = np.empty(n, dtype=np.int32)
        mesh.loops.foreach_get("vertex_index", vertex)
        start = np.empty(len(mesh.polygons), dtype=np.int32)
        count = np.empty(len(mesh.polygons), dtype=np.int32)
        mesh.polygons.foreach_get("loop_start", start)
        mesh.polygons.foreach_get("loop_total", count)
        after = np.arange(1, n + 1)
        after[start + count - 1] = start
        island = _islands(vertex, after, uv)
        k = island.max() + 1
        lo, hi = np.full((k, 2), np.inf), np.full((k, 2), -np.inf)
        np.minimum.at(lo, island, uv)
        np.maximum.at(hi, island, uv)
        size = np.maximum(hi - lo, 1e-9)
        factor = np.maximum(1, least / size)
        total += k
        wide += int((factor > 1).any(axis=1).sum())
        mid = ((lo + hi) / 2)[island]
        uv = (mid + (uv - mid) * factor[island]).astype(np.float32)
        layer.data.foreach_set("uv", uv.ravel())
    return total, wide


def _pack(objects, margin):
    select_only(objects)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin=margin, shape_method='AABB', rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')


def _use_charts(objects):
    """Faces the toolkit already laid out flat keep that layout for the
    lightmap; the others are left selected for smart projection, which would
    cut small balls and tubes into slivers. Returns whether any are left."""
    left = False
    for obj in objects:
        mesh = obj.data
        n = len(mesh.polygons)
        chart = np.zeros(n, dtype=np.int32)
        flags = mesh.attributes.get(CHART)
        if flags is not None and flags.domain == 'FACE':
            flags.data.foreach_get("value", chart)
            uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
            mesh.uv_layers[TILE_UV].data.foreach_get("uv", uv)
            mesh.uv_layers[LIGHT_UV].data.foreach_set("uv", uv)
            mesh.attributes.remove(flags)
        rest = chart == 0
        left |= bool(rest.any())
        mesh.vertices.foreach_set("select", np.zeros(len(mesh.vertices), dtype=bool))
        mesh.edges.foreach_set("select", np.zeros(len(mesh.edges), dtype=bool))
        mesh.polygons.foreach_set("select", rest)
        mesh.uv_layers.active = mesh.uv_layers[LIGHT_UV]
    return left


def unwrap(objects, size, margin=0.0015):
    """Lay all objects out together in one 0..1 lightmap of `size` pixels."""
    select_only(objects)
    bpy.context.scene.tool_settings.mesh_select_mode = (False, False, True)
    left = _use_charts(objects)
    bpy.ops.object.mode_set(mode='EDIT')
    if left:
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=margin,
                                 area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    _pack(objects, margin)
    counts = widen(objects, 2.6 / size)
    _pack(objects, margin)
    return counts
