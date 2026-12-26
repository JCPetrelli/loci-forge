"""Builds archive.blend: a grand, half-ruined archive in late-afternoon sun,
the first palace.

    blender -b --factory-startup --python palaces/archive/build.py

The 15 loci keep the places they have always had (see loci.json): images
people already keep here stay where they are.

   1 entrance door         6 reading table      11 staircase
   2 armillary sphere      7 paintings          12 telescope
   3 bench                 8 tall bookcase      13 globe
   4 ivy-covered column    9 display cases      14 armchair by candlelight
   5 card catalogue       10 upright piano      15 arched door onward

room.py: the hall, windows, columns, roof, bookcase, rubble. ground.py and
gallery.py: the stations. parts.py: books, candles, lamps. greenery.py: ivy.
"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, "scripts"), HERE]

import gallery  # noqa: E402
import greenery  # noqa: E402
import ground  # noqa: E402
import room  # noqa: E402
from common import INTERIOR, SKY, SKY_STRENGTH, SUN, SUN_AZIMUTH, SUN_COLOUR, SUN_ELEVATION, materials  # noqa: E402
from loci_build import blendfile  # noqa: E402
from loci_walker import geometry  # noqa: E402

OUTPUT = os.path.join(REPO, "archive.blend")
SPAWN = (0.0, -6.3, 0.0)


def web_scene(live, sun):
    return {
        "exposure": 1.4,
        "background": [0.02, 0.016, 0.012],
        "fog": {"range": [18, 90], "colour": [0.2, 0.15, 0.1]},
        "foliageRange": greenery.RANGE,
        "sky": {"zenith": [0.55, 1.0, 1.9], "horizon": [2.1, 1.85, 1.55], "glow": [4.5, 2.6, 1.1], "sun": list(sun), "disk": [60, 42, 24],
                "clouds": 0.5, "cloudColour": [2.3, 1.9, 1.5], "hills": 0.2, "hillNear": [0.2, 0.27, 0.16], "hillFar": [0.7, 0.75, 0.8]},
        "probe": {"at": [0.5, -1.8, 2.4], "box": list(INTERIOR), "ref": 0.8, "strength": 1.0},
        "grade": {"bloom": 0.3, "threshold": 2.4, "radius": 0.75, "vignette": 0.34, "lift": [0.006, 0.004, 0.002], "gain": [1.03, 1.0, 0.96],
                  "sat": 1.12, "contrast": 1.12},
        "live": {
            "wind": 0.45,
            "flames": live["flames"],
            "shafts": live["shafts"],
            "particles": [{"count": 700, "box": [-8.8, -8.5, 0.2, 5, 5, 7], "colour": [1.0, 0.8, 0.55], "size": 0.013, "fall": 0.012, "drift": 0.16,
                           "opacity": 0.55, "twinkle": 1}],
        },
    }


def main():
    blendfile.clear_scene()
    scene = bpy.context.scene
    scene.name = "Archive"
    coll = geometry.ensure_collection(scene, "Archive")
    m = materials()
    sun = blendfile.sun_vector(SUN_ELEVATION, SUN_AZIMUTH)
    live = {"flames": [], "shafts": []}
    room.build(coll, m, live, sun)
    ground.build(coll, m, live)
    gallery.build(coll, m, live)
    blendfile.sun(geometry.ensure_collection(scene, "Arc_Lighting"), "Arc_Sun", SUN, elevation=SUN_ELEVATION, azimuth=SUN_AZIMUTH,
                  color=SUN_COLOUR, angle=0.8)
    blendfile.sky(scene, SKY, SKY_STRENGTH)
    bpy.context.view_layer.update()
    greenery.build(coll, m)

    scene["loci_export"] = {"interior": INTERIOR, "density": 95, "samples": 48}
    scene["loci_scene"] = json.dumps(web_scene(live, sun))
    blendfile.finish(scene, OUTPUT, SPAWN, location=(0, -1.5, 2), distance=22.0)


main()
