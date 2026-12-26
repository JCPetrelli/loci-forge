"""Collections and lights."""
import bpy

from loci_walker.geometry import ensure_collection, remove_objects


def reset_collection(scene, name):
    """Empty (or create) a collection so a build script can re-run cleanly."""
    coll = ensure_collection(scene, name)
    remove_objects(coll.all_objects)
    return coll


def point_light(collection, name, location, energy, color=(1.0, 0.75, 0.48), radius=0.05):
    light = bpy.data.lights.new(name, 'POINT')
    light.energy = energy
    light.color = color
    light.shadow_soft_size = radius
    obj = bpy.data.objects.new(name, light)
    obj.location = location
    collection.objects.link(obj)
    return obj


def collider(collection, name, center, size):
    """An invisible wall: blocks the walker, never drawn or baked."""
    x, y, z = (s / 2 for s in size)
    pts = [(center[0] + a * x, center[1] + b * y, center[2] + c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pts, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj["loci_collider"] = True
    obj.display_type = 'WIRE'
    return obj
