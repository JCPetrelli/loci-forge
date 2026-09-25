"""Builds loci_base.blend: a small sandbox to walk around in, the player, and
the embedded loader for the Loci Walker add-on.

    blender -b --factory-startup --python scripts/build_base.py

The sandbox has what a walker needs to be tested: open ground, a room with a
doorway, stairs up to a terrace, a ramp, and five numbered pedestals as sample
loci along a route.
"""
import math
import os
import sys

import bpy

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))

from loci_build import Batch, blendfile  # noqa: E402
from loci_walker import character, geometry  # noqa: E402

OUTPUT = os.path.join(REPO, "loci_base.blend")
SANDBOX = "Loci_Sandbox"
SPAWN = (0.0, -9.0, 0.0)


def build_sandbox(scene):
    coll = geometry.ensure_collection(scene, SANDBOX)
    ground = geometry.material("Loci_Ground", (0.32, 0.34, 0.33), 0.9)
    wall = geometry.material("Loci_Wall", (0.78, 0.76, 0.72), 0.8)
    stone = geometry.material("Loci_Stone", (0.55, 0.53, 0.5), 0.7)
    accent = geometry.material("Loci_Accent", (0.85, 0.35, 0.2), 0.4)

    b = Batch("Ground")
    b.box((0, 0, -0.1), (40, 40, 0.2), ground)
    b.build(coll)

    # Room, 8 x 8 x 3 m, doorway in the south wall
    cx, cy, w, h, t = 0.0, 6.0, 8.0, 3.0, 0.2
    door = 1.6
    side = (w - door) / 2
    b = Batch("Room")
    b.box((cx, cy + w / 2, h / 2), (w + t, t, h), wall)
    b.box((cx - w / 2, cy, h / 2), (t, w, h), wall)
    b.box((cx + w / 2, cy, h / 2), (t, w, h), wall)
    b.box((cx - door / 2 - side / 2, cy - w / 2, h / 2), (side, t, h), wall)
    b.box((cx + door / 2 + side / 2, cy - w / 2, h / 2), (side, t, h), wall)
    b.box((cx, cy - w / 2, 2.6), (door, t, 0.8), wall)
    b.box((cx, cy, h + t / 2), (w + t, w + t, t), wall)
    b.build(coll)

    # Stairs up to a terrace, and a ramp back down on the other side
    rise, run, n = 0.18, 0.32, 9
    sx, sy = 9.0, -4.0
    terrace_h = rise * n
    length, angle = 6.0, math.atan2(terrace_h, 6.0)
    b = Batch("Stairs_Terrace_Ramp")
    for i in range(n):
        top = rise * (i + 1)
        b.box((sx, sy + run * i + run / 2, top / 2), (2.4, run, top), stone)
    b.box((sx, sy + run * n + 2.5, terrace_h / 2), (5.0, 5.0, terrace_h), stone)
    b.box((sx, sy + run * n + 5.0 + length / 2 * math.cos(angle), terrace_h / 2 - 0.1),
          (2.4, length / math.cos(angle) + 0.1, 0.2), stone, rot=(-angle, 0, 0))
    b.build(coll)

    # Sample loci: five numbered pedestals along a route, one object each
    route = [(-6, -4), (-3, -1), (-2, 4), (2, 7), (9, 1.5)]
    for i, (x, y) in enumerate(route, start=1):
        z = terrace_h if i == 5 else 0.0
        b = Batch(f"Locus_{i}")
        b.box((x, y, z + 0.5), (0.6, 0.6, 1.0), stone)
        b.box((x, y, z + 1.2), (0.35, 0.35, 0.35), accent, rot=(0.6, 0.6, 0))
        b.build(coll)
        curve = bpy.data.curves.new(f"Locus_{i}_Label", 'FONT')
        curve.body = str(i)
        curve.align_x = 'CENTER'
        curve.size = 0.5
        label = bpy.data.objects.new(f"Locus_{i}_Label", curve)
        label.location = (x, y, z + 1.6)
        label.rotation_euler = (math.pi / 2, 0, 0)
        coll.objects.link(label)

    b = Batch("Pillars")
    for x, y in [(-8, 8), (-8, -8), (6, -8)]:
        b.cyl((x, y, 2.0), 0.35, 0.35, 4.0, stone, smooth=False)
    b.build(coll)


def build_lighting(scene):
    coll = geometry.ensure_collection(scene, "Loci_Lighting")
    blendfile.sun(coll, "Loci_Sun", 3.5, elevation=40, azimuth=145)  # as before: tilt 50°, turn 35°
    blendfile.sky(scene, (0.55, 0.62, 0.72), 0.8)


def main():
    blendfile.clear_scene()
    scene = bpy.context.scene
    scene.name = "Loci"
    build_sandbox(scene)
    build_lighting(scene)
    root = character.ensure_player(bpy.context, location=SPAWN)
    scene.cursor.location = SPAWN
    for obj in scene.objects:
        obj.select_set(False)
    bpy.context.view_layer.objects.active = root
    blendfile.embed_loader()
    blendfile.frame_views()
    bpy.ops.wm.save_as_mainfile(filepath=OUTPUT, compress=True)
    print(f"Saved {OUTPUT}")


main()
