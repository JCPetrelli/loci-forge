"""Setting up a palace .blend from a headless build script: an empty scene,
sky and sun, the embedded walker loader and a sensible viewport."""
import math
import os

import bpy
from mathutils import Euler, Vector

from loci_walker import character

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)


def sky(scene, color, strength=1.0):
    """A flat-coloured world: the sky light the bake picks up."""
    world = scene.world or bpy.data.worlds.new("Loci_World")
    scene.world = world
    world.color = color
    if bpy.app.version < (5, 0, 0) and not world.use_nodes:
        world.use_nodes = True
    bg = next((n for n in world.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if bg:
        bg.inputs[0].default_value = (*color, 1.0)
        bg.inputs[1].default_value = strength


def sun(collection, name, energy, elevation, azimuth, color=(1.0, 1.0, 1.0), angle=3.0):
    """A sun `elevation` degrees above the horizon, shining from `azimuth`
    degrees (0 = from +Y, 90 = from +X)."""
    light = bpy.data.lights.new(name, 'SUN')
    light.energy = energy
    light.color = color
    light.angle = math.radians(angle)
    obj = bpy.data.objects.new(name, light)
    # A sun shines along its local -Z: tilt it down from the zenith, then turn it.
    obj.rotation_euler = (math.radians(90 - elevation), 0, math.radians(180 - azimuth))
    collection.objects.link(obj)
    return obj


def sun_vector(elevation, azimuth):
    """Unit vector towards the sun that `sun` makes from the same angles."""
    e, a = math.radians(elevation), math.radians(azimuth)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


def embed_loader():
    """Embed scripts/loci_boot.py as a registered text block, so the file loads
    Loci Walker from the repo whenever it opens."""
    path = os.path.join(REPO, "scripts", "loci_boot.py")
    text = bpy.data.texts.get("loci_boot.py") or bpy.data.texts.new("loci_boot.py")
    with open(path) as fh:
        text.from_string(fh.read())
    text.use_module = True


def frame_views(location=(1.0, 0.0, 0.5), distance=30.0):
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            space = area.spaces.active
            space.shading.type = 'SOLID'
            space.shading.color_type = 'MATERIAL'
            space.shading.light = 'STUDIO'
            space.clip_end = 500
            rv3d = space.region_3d
            rv3d.view_perspective = 'PERSP'
            rv3d.view_location = location
            rv3d.view_distance = distance
            rv3d.view_rotation = Euler((math.radians(60), 0, math.radians(-30))).to_quaternion()


def finish(scene, output, spawn, yaw=None, **view):
    """Put the player at `spawn` (turned by `yaw`), leave the file tidy and save
    it. `view`: location and distance for the viewports, see frame_views."""
    root = character.ensure_player(bpy.context, location=spawn)
    if yaw is not None:
        root.rotation_euler = (0, 0, yaw)
    scene.cursor.location = spawn
    for obj in scene.objects:
        obj.select_set(False)
    bpy.context.view_layer.objects.active = root
    embed_loader()
    frame_views(**view)
    bpy.ops.wm.save_as_mainfile(filepath=output, compress=True)
    print(f"Saved {output}")
