"""Builds ship.blend: a galleon asleep on the sea floor, the fifth palace,
reached through the Harbour's diving bell.

    blender -b --factory-startup --python palaces/ship/build.py

The route goes west along the south side of the wreck, round the bow, in
through the hull, up to the deck and down the far side. Its 15 loci (see
loci.json):

   1 giant anchor         6 golden seahorse    11 stern lantern
   2 giant clam           7 hole in the hull   12 gangplank
   3 cannon               8 hammock            13 octopus
   4 amphorae             9 treasure chest     14 diving suit
   5 crow's nest         10 ship's wheel       15 glowing cave onward

seabed.py: sand, reef, kelp. hull.py: the galleon. south.py, aboard.py and
north.py: the loci.
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, "scripts"), HERE]

import aboard  # noqa: E402
import hull  # noqa: E402
import north  # noqa: E402
import seabed  # noqa: E402
import south  # noqa: E402
from common import SKY, SKY_STRENGTH, SUN, SUN_AZIMUTH, SUN_COLOUR, SUN_ELEVATION, materials  # noqa: E402
from loci_build import Light, blendfile, occluders  # noqa: E402
from loci_walker import geometry  # noqa: E402

OUTPUT = os.path.join(REPO, "ship.blend")
SPAWN = (17.0, -4.6, 0.1)
RANGE = 2.2


def web_scene(sun):
    haze = [0.012, 0.16, 0.2]
    return {
        "exposure": 0.86,
        "background": haze,
        "fog": {"range": [2, 40], "colour": haze},
        "foliageRange": RANGE,
        "sky": {"zenith": [0.12, 0.62, 0.66], "horizon": haze, "glow": [0.25, 0.75, 0.7], "sun": list(sun), "disk": [1.2, 2.6, 2.4], "diskSize": 0.985,
                "clouds": 0, "cloudColour": [0, 0, 0], "stars": 0, "hills": 0, "hillNear": haze, "hillFar": haze, "snowLine": 0},
        "probe": {"at": [3.0, -7.0, 1.7], "ref": 1.0, "strength": 1.0},
        "grade": {"bloom": 0.42, "threshold": 1.3, "radius": 0.85, "vignette": 0.36, "lift": [0.0, 0.008, 0.012], "gain": [0.98, 1.02, 1.02], "sat": 1.24, "contrast": 1.13},
        "live": {
            "wind": 1.5,
            "caustics": {"strength": 0.75, "scale": 0.42, "sun": list(sun)},
            "particles": [
                {"count": 700, "box": [-17, -11, 0.2, 18, 17, 8], "colour": [0.6, 1.0, 0.95], "size": 0.011, "drift": 0.3, "opacity": 0.4, "twinkle": 0.5},
                {"count": 90, "box": [9.4, -8.8, 0.6, 10.6, -7.8, 9], "colour": [0.8, 1.0, 1.0], "size": 0.022, "fall": -0.75, "drift": 0.12, "opacity": 0.6},
                {"count": 90, "box": [-5.1, 12.8, 1.9, -4.3, 13.6, 10], "colour": [0.8, 1.0, 1.0], "size": 0.026, "fall": -0.9, "drift": 0.12, "opacity": 0.65},
                {"count": 60, "box": [-7, 2.5, 0.2, -5, 4.5, 8], "colour": [0.8, 1.0, 1.0], "size": 0.02, "fall": -0.7, "drift": 0.1, "opacity": 0.5},
            ],
            "shoals": [
                {"count": 160, "box": [-9, -8, 3.4, 13, -4.6, 6.2], "size": 0.2, "speed": 0.11, "spread": 0.9, "colour": [0.95, 0.42, 0.06], "belly": [1.1, 0.8, 0.3]},
                {"count": 190, "box": [-9, 7.4, 2.8, 9, 15, 6.4], "size": 0.17, "speed": 0.13, "spread": 1.0, "colour": [0.12, 0.45, 0.75], "belly": [0.8, 1.0, 1.0]},
                {"count": 70, "box": [-3.6, -0.6, 6.0, 7, 3, 7.4], "size": 0.26, "speed": 0.09, "spread": 0.8, "colour": [0.85, 0.75, 0.12], "belly": [1.0, 1.0, 0.7]},
            ],
            "jellies": [
                {"count": 9, "box": [-14, 6, 3.6, 14, 16, 8.5], "size": 0.34, "colour": [0.95, 0.4, 0.75]},
                {"count": 6, "box": [-15, -11, 4.2, 15, -7, 8.5], "size": 0.3, "colour": [0.4, 0.75, 1.0]},
            ],
        },
    }


def main():
    blendfile.clear_scene()
    scene = bpy.context.scene
    scene.name = "Sunken Ship"
    coll = geometry.ensure_collection(scene, "Ship")
    m = materials()
    seabed.build(coll, m)
    hull.build(coll, m)
    south.build(coll, m)
    aboard.build(coll, m)
    north.build(coll, m)
    lighting = geometry.ensure_collection(scene, "Shp_Lighting")
    blendfile.sun(lighting, "Shp_Sun", SUN, elevation=SUN_ELEVATION, azimuth=SUN_AZIMUTH, color=SUN_COLOUR, angle=5)
    blendfile.sky(scene, SKY, SKY_STRENGTH)
    bpy.context.view_layer.update()

    sun = blendfile.sun_vector(SUN_ELEVATION, SUN_AZIMUTH)
    light = Light(sun, [v * SUN for v in SUN_COLOUR], [v * SKY_STRENGTH for v in SKY], (0.06, 0.2, 0.18))
    solid = occluders([o for o in coll.all_objects if not o.get("loci_collider") and not o.get("loci_foliage")])
    seabed.kelp(coll, m, light, solid, RANGE)

    scene["loci_export"] = {"density": 58, "samples": 48}
    scene["loci_scene"] = json.dumps(web_scene(sun))
    blendfile.finish(scene, OUTPUT, SPAWN, yaw=math.pi / 2 + 0.25, location=(0, 1, 2), distance=44.0)


main()
