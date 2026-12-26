"""Cycles lighting bakes: irradiance, and where the light comes from.

`irradiance` is the light falling on a surface, without the surface's colour.
`direction` bakes it again with the normals bent three ways; the differences
say which way the light comes from, so the browser can light bumps, mortar
and wood grain far finer than the lightmap itself.
"""
import bpy
import numpy as np

from loci_walker.geometry import principled, socket

from .collect import materials_of, select_only
from .denoise import to_array

NODE_NAME = "LociBakeTarget"
BEND = 0.45


def setup_cycles(scene, samples, use_gpu=True):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'  # unless a GPU is found below
    if use_gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = backend
            except TypeError:
                continue
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type != 'CPU']
            if gpus:
                for d in prefs.devices:
                    d.use = d.type != 'CPU'
                scene.cycles.device = 'GPU'
                print(f"[bake] GPU: {', '.join(d.name for d in gpus)}")
                break
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.sample_clamp_indirect = 8.0
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 5
    bake = scene.render.bake
    bake.target = 'IMAGE_TEXTURES'
    bake.use_pass_direct = True
    bake.use_pass_indirect = True
    bake.use_pass_color = False


def prepare_materials(materials):
    """Metals bake as if painted: their light is needed, not their mirror."""
    for mat in materials:
        bsdf = principled(mat)
        if bsdf is None:
            continue
        for name, value in (("Metallic", 0.0), ("Roughness", 1.0)):
            s = socket(bsdf, name)
            for link in list(s.links):
                mat.node_tree.links.remove(link)
            s.default_value = value
        if socket(bsdf, "Specular IOR Level"):
            socket(bsdf, "Specular IOR Level").default_value = 0.0


def _bend_group():
    """Node group: the geometry normal, bent towards one axis (away from the
    side it already faces, so the three bends always differ)."""
    tree = bpy.data.node_groups.get("LociBend")
    if tree:
        return tree
    tree = bpy.data.node_groups.new("LociBend", 'ShaderNodeTree')
    tree.interface.new_socket("Normal", in_out='OUTPUT', socket_type='NodeSocketVector')
    n, l = tree.nodes, tree.links
    geo = n.new("ShaderNodeNewGeometry")
    axis = n.new("ShaderNodeCombineXYZ")
    axis.name = "axis"
    add = n.new("ShaderNodeVectorMath")
    add.operation = 'ADD'
    norm = n.new("ShaderNodeVectorMath")
    norm.operation = 'NORMALIZE'
    out = n.new("NodeGroupOutput")
    l.new(geo.outputs["Normal"], add.inputs[0])
    l.new(axis.outputs[0], add.inputs[1])
    l.new(add.outputs[0], norm.inputs[0])
    l.new(norm.outputs[0], out.inputs[0])
    return tree


def _bake(objects, size, kind, margin, name):
    image = bpy.data.images.new(name, size, size, float_buffer=True)
    image.colorspace_settings.name = 'Non-Color'
    for mat in materials_of(objects):
        nodes = mat.node_tree.nodes
        node = nodes.get(NODE_NAME) or nodes.new("ShaderNodeTexImage")
        node.name = NODE_NAME
        node.image = image
        for n in nodes:
            n.select = False
        node.select = True
        nodes.active = node
    select_only(objects)
    if kind == 'NORMAL':
        bpy.ops.object.bake(type='NORMAL', normal_space='OBJECT', use_clear=True, margin=margin)
    elif kind == 'EMIT':
        bpy.ops.object.bake(type='EMIT', use_clear=True, margin=margin)
    else:
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True, margin=margin)
    array = to_array(image)
    bpy.data.images.remove(image)
    return array


def irradiance(objects, size, margin=12):
    # Cycles divides by pi when it leaves the colour out: this is radiance of a white wall.
    return _bake(objects, size, 'DIFFUSE', margin, "loci_irradiance")


def guides(objects, size, margin=12):
    """Two clean images that tell the denoiser where one surface ends and the
    next begins: a colour that varies slowly with position, and the normal."""
    mat = bpy.data.materials.new("loci_guide")
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    n.clear()
    geo, emit, out = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
    wave = n.new("ShaderNodeVectorMath")
    wave.operation = 'MULTIPLY_ADD'
    wave.inputs[1].default_value = (1.3, 1.3, 1.3)
    sine = n.new("ShaderNodeVectorMath")
    sine.operation = 'SINE'
    half = n.new("ShaderNodeVectorMath")
    half.operation = 'MULTIPLY_ADD'
    half.inputs[1].default_value = half.inputs[2].default_value = (0.5, 0.5, 0.5)
    l.new(geo.outputs["Position"], wave.inputs[0])
    l.new(geo.outputs["Normal"], wave.inputs[2])
    l.new(wave.outputs[0], sine.inputs[0])
    l.new(half.outputs[0], emit.inputs["Color"])
    l.new(emit.outputs[0], out.inputs["Surface"])
    slots = [(s, s.material) for o in objects for s in o.material_slots]
    samples, bpy.context.scene.cycles.samples = bpy.context.scene.cycles.samples, 1
    try:
        for s, _ in slots:
            s.material = mat
        result = []
        for source in (sine.outputs[0], geo.outputs["Normal"]):
            l.new(source, half.inputs[0])
            result.append(_bake(objects, size, 'EMIT', margin, "loci_guide"))
    finally:
        for s, old in slots:
            s.material = old
        bpy.context.scene.cycles.samples = samples
        bpy.data.materials.remove(mat)
    return result[0], result[1] * 2 - 1


def direction(objects, base, size, clean, margin=6):
    """World-space vector per texel: how much brighter the surface gets when its
    normal leans that way, relative to `base` (irradiance at the same size)."""
    normal = _bake(objects, size, 'NORMAL', margin, "loci_normal") * 2 - 1
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    group = _bend_group()
    links = []
    for mat in materials_of(objects):
        bsdf = principled(mat)
        if bsdf is None:
            continue
        node = mat.node_tree.nodes.new("ShaderNodeGroup")
        node.node_tree = group
        links.append((mat, node))
        mat.node_tree.links.new(node.outputs[0], socket(bsdf, "Normal"))
    ata = np.zeros(normal.shape[:2] + (3, 3), dtype=np.float32)
    atb = np.zeros(normal.shape[:2] + (3,), dtype=np.float32)
    lum0 = base.mean(axis=-1)
    try:
        for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            for sign in (1, -1):
                bend = np.array(axis, dtype=np.float32) * BEND * sign
                for i in range(3):
                    group.nodes["axis"].inputs[i].default_value = float(bend[i])
                lum = clean(_bake(objects, size, 'DIFFUSE', margin, "loci_bent")).mean(axis=-1)
                bent = normal + bend
                bent /= np.maximum(np.linalg.norm(bent, axis=-1, keepdims=True), 1e-4)
                d = bent - normal
                e = lum - lum0
                ata += d[..., :, None] * d[..., None, :]
                atb += d * e[..., None]
    finally:
        for mat, node in links:
            mat.node_tree.nodes.remove(node)
    ata += np.eye(3, dtype=np.float32) * 0.03  # the direction along the normal itself is unknown: leave it 0
    b = np.linalg.solve(ata, atb[..., None])[..., 0]
    b -= normal * (b * normal).sum(axis=-1, keepdims=True)
    b /= np.maximum(lum0, lum0.mean() * 0.03)[..., None]
    length = np.linalg.norm(b, axis=-1, keepdims=True)
    return b * np.minimum(1, 1 / np.maximum(length, 1e-4))
