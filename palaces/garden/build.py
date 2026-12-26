"""Builds garden.blend: a walled Japanese garden in afternoon sun, the second
palace, reached through the arched door at the end of the Archive's gallery.

    blender -b --factory-startup --python palaces/garden/build.py

The garden is 24 x 20 m (x -12..12, y -10..10), one level, walled, open to
the sky, with a gravel loop round a koi pond. Its 15 loci, clockwise from the
entry gate (see loci.json):

   1 entry gate            6 cherry tree        11 carp streamers
   2 arched bridge         7 taiko drum         12 porcelain urn
   3 sake barrels          8 tea house          13 well
   4 stone lantern         9 zen rock garden    14 red umbrella and bench
   5 bamboo water spout   10 bonsai             15 moon gate onward

Every locus is a different kind of thing: no second gate-like torii, no
pagoda next to the tea house, no stone pagoda next to the lantern.
Structures live in structures.py, plants in plants.py.
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, "scripts"), HERE]

import plants  # noqa: E402
import structures  # noqa: E402
from common import POND, SKY, SKY_STRENGTH, SUN_AZIMUTH, SUN_ELEVATION, materials  # noqa: E402
from loci_build import blendfile  # noqa: E402
from loci_walker import geometry  # noqa: E402

OUTPUT = os.path.join(REPO, "garden.blend")
SPAWN = (0.0, -8.6, 0.0)  # just inside the entry gate, facing the pond


def web_scene(sun):
    """What only the browser needs: sky, reflections, water, things that move."""
    sun = list(sun)
    outline = [(math.cos(i * math.pi / 32) * POND[0] * 1.13, math.sin(i * math.pi / 32) * POND[1] * 1.13) for i in range(64)]
    return {
        "exposure": 0.98,
        "background": SKY,
        "fog": {"range": [26, 150], "colour": [0.62, 0.7, 0.78]},
        "foliageRange": plants.RANGE,
        "sky": {"zenith": [0.09, 0.27, 0.8], "horizon": [0.66, 0.8, 0.95], "glow": [1.5, 0.95, 0.5], "sun": sun,
                "disk": [30, 24, 16], "diskSize": 1.4, "clouds": 0.47, "cloudColour": [1.25, 1.17, 1.08],
                "hills": 0.16, "hillNear": [0.1, 0.17, 0.13], "hillFar": [0.28, 0.38, 0.46]},
        "probe": {"at": [0, -3.4, 2.0], "ref": 0.7, "strength": 0.9},
        "grade": {"bloom": 0.16, "threshold": 1.6, "radius": 0.7, "vignette": 0.24, "lift": [0.004, 0.004, 0.01],
                  "gain": [1.03, 1.0, 0.965], "sat": 1.16, "contrast": 1.14},
        "live": {
            "wind": 1.0,
            "water": [{"outline": outline, "z": -0.1, "colour": [0.018, 0.05, 0.042], "tint": 0.3, "ripple": 0.22,
                       "sky": [0.45, 0.6, 0.75], "sun": sun, "sunColour": [9, 7, 4.5]}],
            "koi": {"count": 11, "rx": POND[0] * 0.86, "ry": POND[1] * 0.86, "z": -0.24, "light": [0.75, 0.72, 0.62]},
            "petals": [{"count": 90, "box": [-11.6, -1, 0.02, -5, 8, 4.5], "colour": [1.35, 0.85, 0.98], "size": 0.021}],
            "particles": [{"count": 160, "box": [-11, -9, 0.3, 11, 9, 4], "colour": [1.0, 0.85, 0.5], "size": 0.018,
                           "fall": 0.02, "drift": 0.3, "opacity": 0.5, "twinkle": 1}],
        },
    }


def main():
    blendfile.clear_scene()
    scene = bpy.context.scene
    scene.name = "Garden"
    coll = geometry.ensure_collection(scene, "Garden")
    m = materials()
    structures.build(coll, m)
    blendfile.sun(geometry.ensure_collection(scene, "Gdn_Lighting"), "Gdn_Sun", 7.5, elevation=SUN_ELEVATION,
                  azimuth=SUN_AZIMUTH, color=(1.0, 0.84, 0.64), angle=1.2)
    blendfile.sky(scene, SKY, SKY_STRENGTH)
    bpy.context.view_layer.update()
    sun = blendfile.sun_vector(SUN_ELEVATION, SUN_AZIMUTH)
    plants.build(coll, m, sun)

    scene["loci_export"] = {"density": 76, "samples": 48}
    scene["loci_scene"] = json.dumps(web_scene(sun))
    blendfile.finish(scene, OUTPUT, SPAWN, yaw=0, location=(0, 0, 0), distance=38.0)


main()
