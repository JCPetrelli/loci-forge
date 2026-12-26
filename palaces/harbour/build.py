"""Builds harbour.blend: a small Mediterranean fishing port in low sun, the
fourth palace, reached through the Station's tunnel.

    blender -b --factory-startup --python palaces/harbour/build.py

The route is an L: east along the quay, then north along the mole to the
lighthouse. Its 15 loci (see loci.json):

   1 sea gate             6 drying nets        11 lateen boat
   2 fish stall           7 treadwheel crane   12 coin telescope
   3 café table           8 rowing boat        13 lifebuoy post
   4 lobster pots         9 sundial            14 lighthouse
   5 lemon tree          10 stone steps        15 diving bell onward

Bright, warm and wide open where the Station is dark and cold.
town.py: gate, houses, hill. quay.py and mole.py: the ground and the loci.
boats.py: hulls.
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, "scripts"), HERE]

import mole  # noqa: E402
import quay  # noqa: E402
import town  # noqa: E402
from common import SEA, SKY, SKY_STRENGTH, SUN, SUN_AZIMUTH, SUN_COLOUR, SUN_ELEVATION, materials  # noqa: E402
from loci_build import Light, blendfile, occluders  # noqa: E402
from loci_walker import geometry  # noqa: E402

OUTPUT = os.path.join(REPO, "harbour.blend")
SPAWN = (-14.6, -3.3, 0.0)  # just inside the gate, looking along the quay
RANGE = 2.6


def web_scene(sun):
    return {
        "exposure": 0.82,
        "background": [0.7, 0.65, 0.6],
        "fog": {"range": [50, 420], "colour": [0.95, 0.62, 0.36]},
        "foliageRange": RANGE,
        "sky": {"zenith": [0.025, 0.2, 0.78], "horizon": [1.15, 0.66, 0.3], "glow": [2.6, 1.1, 0.25], "sun": list(sun), "disk": [14, 11, 7], "diskSize": 0.9994,
                "clouds": 0.3, "cloudColour": [2.1, 1.2, 0.8], "stars": 0, "hills": 0.12, "trees": 0, "hillNear": [0.2, 0.24, 0.36], "hillFar": [0.5, 0.42, 0.5], "snowLine": 0},
        "probe": {"at": [-1.0, -2.6, 2.0], "ref": 1.0, "strength": 1.0},
        "grade": {"bloom": 0.2, "threshold": 2.2, "radius": 0.7, "vignette": 0.26, "lift": [0.004, 0.004, 0.008], "gain": [1.02, 1.0, 0.97], "sat": 1.36, "contrast": 1.14},
        "live": {
            "wind": 1.1,
            "water": [{"outline": [[-190, -70], [210, -70], [210, 300], [-190, 300]], "z": SEA, "colour": [0.012, 0.13, 0.17], "sky": [0.45, 0.52, 0.66], "sun": list(sun),
                       "sunColour": [9, 6.4, 3.6], "ripple": 0.55, "tint": 0.72}],
            "birds": [{"count": 9, "at": [2, 14, 11], "radius": 13, "size": 0.62, "speed": 0.24, "colour": [1.35, 1.25, 1.12]}],
            "particles": [{"count": 260, "box": [-16, -6, 0.2, 15, 14, 5], "colour": [1.0, 0.86, 0.6], "size": 0.012, "drift": 0.25, "opacity": 0.4, "twinkle": 0.7}],
        },
    }


def main():
    blendfile.clear_scene()
    scene = bpy.context.scene
    scene.name = "Harbour"
    coll = geometry.ensure_collection(scene, "Harbour")
    m = materials()
    houses_at = town.build(coll, m)
    quay.build(coll, m)
    mole.build(coll, m)
    lighting = geometry.ensure_collection(scene, "Hbr_Lighting")
    blendfile.sun(lighting, "Hbr_Sun", SUN, elevation=SUN_ELEVATION, azimuth=SUN_AZIMUTH, color=SUN_COLOUR, angle=1.2)
    blendfile.sky(scene, SKY, SKY_STRENGTH)
    bpy.context.view_layer.update()

    sun = blendfile.sun_vector(SUN_ELEVATION, SUN_AZIMUTH)
    light = Light(sun, [v * SUN for v in SUN_COLOUR], [v * SKY_STRENGTH for v in SKY], (0.42, 0.36, 0.28))
    solid = occluders([o for o in coll.all_objects if not o.get("loci_collider") and not o.get("loci_foliage")])
    town.plant(coll, m, light, solid, houses_at, RANGE)
    quay.lemon_tree(coll, m, light, solid, RANGE)
    quay.pot_plants(coll, light, solid, RANGE)

    scene["loci_export"] = {"density": 62, "samples": 48}
    scene["loci_scene"] = json.dumps(web_scene(sun))
    blendfile.finish(scene, OUTPUT, SPAWN, yaw=-math.pi / 2, location=(0, 4, 1), distance=44.0)


main()
