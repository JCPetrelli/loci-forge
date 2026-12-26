"""Denoise a baked image with Blender's own OpenImageDenoise, through the compositor.

Blender keeps about 2 GB per 4096 px denoise until it quits, and one palace
needs dozens. So `denoise` runs each one in a short-lived Blender of its own.
"""
import os
import subprocess
import sys

import bpy
import numpy as np


def to_image(array, name):
    h, w = array.shape[:2]
    image = bpy.data.images.new(name, w, h, float_buffer=True, alpha=False)
    image.colorspace_settings.name = 'Non-Color'
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = array
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    return image


def to_array(image):
    w, h = image.size
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    return px.reshape(h, w, 4)[..., :3].copy()


def denoise(array, path, guides=None):
    """`path`: a scratch .exr file. `guides`: (albedo, normal) images that keep
    neighbouring lightmap islands apart. Returns the denoised array."""
    noisy, clean = path + ".in.npy", path + ".out.npy"
    try:
        np.save(noisy, np.stack([array, *(guides or ())]).astype(np.float32))
        run = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1",
                              "--python", os.path.abspath(__file__), "--", noisy, clean, path], capture_output=True, text=True)
        if run.returncode or not os.path.exists(clean):
            raise RuntimeError(f"denoising failed:\n{run.stdout[-2000:]}\n{run.stderr[-2000:]}")
        return np.load(clean)
    finally:
        for f in (noisy, clean):
            if os.path.exists(f):
                os.remove(f)


def _denoise_here(array, path, guides=None):
    h, w = array.shape[:2]
    scene = bpy.data.scenes.new("loci_denoise")
    image = to_image(array, "loci_noisy")
    extra = []
    tree = None
    camera = bpy.data.cameras.new("loci_denoise_cam")
    try:
        cam = bpy.data.objects.new("loci_denoise_cam", camera)
        scene.collection.objects.link(cam)
        scene.camera = cam
        r = scene.render
        r.engine = 'BLENDER_WORKBENCH'
        r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
        r.use_compositing = True
        scene.view_settings.view_transform = 'Raw'
        tree = bpy.data.node_groups.new("loci_denoise", 'CompositorNodeTree')
        tree.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
        scene.compositing_node_group = tree
        src = tree.nodes.new('CompositorNodeImage')
        src.image = image
        dn = tree.nodes.new('CompositorNodeDenoise')
        out = tree.nodes.new('NodeGroupOutput')
        tree.links.new(src.outputs["Image"], dn.inputs["Image"])
        for name, guide in zip(("Albedo", "Normal"), guides or ()):
            aux = tree.nodes.new('CompositorNodeImage')
            aux.image = to_image(guide, f"loci_{name}")
            extra.append(aux.image)
            tree.links.new(aux.outputs["Image"], dn.inputs[name])
        tree.links.new(dn.outputs["Image"], out.inputs[0])
        s = r.image_settings
        s.file_format = 'OPEN_EXR'
        s.color_mode = 'RGB'
        s.color_depth = '32'
        r.filepath = path
        bpy.ops.render.render(write_still=True, scene=scene.name)
        done = bpy.data.images.load(path)
        done.colorspace_settings.name = 'Non-Color'
        result = to_array(done)
        bpy.data.images.remove(done)
        return result
    finally:
        # Everything goes, or each call would keep a gigabyte of float images alive.
        for im in [image, *extra]:
            bpy.data.images.remove(im)
        bpy.data.scenes.remove(scene)
        if tree:
            bpy.data.node_groups.remove(tree)
        bpy.data.cameras.remove(camera)  # takes its object along


if __name__ == "__main__":
    source, target, scratch = sys.argv[sys.argv.index("--") + 1:]
    layers = np.load(source)
    np.save(target, _denoise_here(layers[0], scratch, tuple(layers[1:]) or None))
