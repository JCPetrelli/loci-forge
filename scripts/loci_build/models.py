"""Place Poly Haven models (CC0, downloaded by scripts/fetch_assets.py).

A model keeps its own texture layout; its materials are renamed and given a
`loci_web` recipe pointing at the model's texture files, so the exporter treats
it like everything else. Heavy models are decimated on import.
"""
import json
import os

import bpy
from mathutils import Matrix, Vector

from loci_walker.geometry import principled, socket

from .batch import TILE_UV, frame
from .pbr import REPO, WEB

_cache = {}


def _image_mean(image):
    """Mean linear colour of an image, from its smallest useful sampling."""
    import numpy as np
    px = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(-1, 4)[::97, :3]
    px = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4)
    return [float(v) for v in px.mean(axis=0)]


def _find_image(node):
    """The first image texture upstream of a node."""
    if node.type == 'TEX_IMAGE':
        return node.image
    for inp in node.inputs:
        for link in inp.links:
            found = _find_image(link.from_node)
            if found:
                return found
    return None


def _recipe(mat, tint, rough, metal):
    bsdf = principled(mat)
    paths = {}
    for key, name in (("diff", "Base Color"), ("nor", "Normal"), ("arm", "Roughness")):
        s = socket(bsdf, name)
        image = _find_image(s.links[0].from_node) if s.is_linked else None
        if image:
            path = os.path.relpath(bpy.path.abspath(image.filepath), REPO)
            if key == "arm" and "_arm" not in os.path.basename(path):
                key = "rough"  # a grey roughness map: no occlusion or metalness in it
            paths[key] = path
            if key == "diff":
                mean = _image_mean(image)
    base = [min(0.92, m * t) for m, t in zip(mean, tint)] if "diff" in paths else list(tint)
    for name in ("Base Color", "Normal", "Roughness", "Metallic", "Alpha"):
        s = socket(bsdf, name)
        for link in list(s.links):
            mat.node_tree.links.remove(link)
    socket(bsdf, "Base Color").default_value = (*base, 1)
    socket(bsdf, "Alpha").default_value = 1
    mat.surface_render_method = 'DITHERED'
    mat[WEB] = json.dumps({"files": paths, "scale": 1.0, "tint": list(tint), "rough": rough, "metal": metal,
                           "normal": 1.0, "macro": 0.0, "clamp": True})
    mat["loci_jitter"] = 0.0
    return mat


def load(asset, tris=4000, tint=(1, 1, 1), rough=1.0, metal=None, pick=None):
    """Import a model once; returns its template meshes (name, mesh). `tris`:
    decimation target for the whole model. `pick`: only the parts whose name contains it."""
    cache_key = (asset, tris, tuple(tint), rough, metal, pick)
    if cache_key in _cache:
        return _cache[cache_key]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, "models", asset, f"{asset}.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    extra = bpy.data.collections.get("glTF_not_exported")  # the importer's own ball for drawing bones
    shapes = {o.name for o in extra.objects} if extra else set()
    total = sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons)
    parts = []
    done = {}
    for obj in meshes:
        if (pick and pick not in obj.name) or obj.name in shapes:
            continue
        for slot in obj.material_slots:
            m = slot.material
            if m.name in done:
                slot.material = done[m.name]
                continue
            new_mat = m.copy()
            new_mat.name = f"{asset}_{m.name}"[:50] if tint == (1, 1, 1) else f"{asset}_{m.name}_{abs(hash(tint)) % 1000}"
            done[m.name] = _recipe(new_mat, tint, rough, metal)
            slot.material = done[m.name]
        if total > tris:
            mod = obj.modifiers.new("Decimate", 'DECIMATE')
            mod.ratio = tris / total
        bpy.context.view_layer.update()
        mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        mesh.transform(obj.matrix_world)
        mesh.name = f"tpl_{obj.name}"
        if mesh.uv_layers:
            mesh.uv_layers[0].name = TILE_UV
            for layer in list(mesh.uv_layers)[1:]:
                mesh.uv_layers.remove(layer)
        for a in list(mesh.color_attributes):
            mesh.color_attributes.remove(a)
        parts.append((obj.name, mesh))
    for obj in new:
        bpy.data.objects.remove(obj)
    _cache[cache_key] = parts
    return parts


def bounds(parts):
    pts = [v.co for _, m in parts for v in m.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def place(coll, name, asset, location, yaw=0.0, height=None, scale=1.0, **options):
    """Put a model at `location`: scaled to `height` metres if given, its base
    on location.z, centred in x and y."""
    parts = load(asset, **options)
    lo, hi = bounds(parts)
    if height:
        scale = height / (hi.z - lo.z)
    base = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    m = frame(location, yaw) @ Matrix.Scale(scale, 4) @ Matrix.Translation(-base)
    objs = []
    for i, (_, mesh) in enumerate(parts):
        obj = bpy.data.objects.new(name if len(parts) == 1 else f"{name}_{i}", mesh.copy())
        obj.matrix_world = m
        coll.objects.link(obj)
        objs.append(obj)
    return objs
