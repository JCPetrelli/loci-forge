"""Builds station.blend: a mountain railway station in the snow at blue hour,
the third palace, reached through the Garden's moon gate.

    blender -b --factory-startup --python palaces/station/build.py

The route is a U: out along platform A, over the footbridge, back along
platform B to the tunnel. Its 15 loci (see loci.json):

   1 iron gate            6 telephone box      11 snowman
   2 ticket window        7 Christmas tree     12 station bell
   3 station clock        8 footbridge         13 sledge
   4 luggage barrow       9 semaphore signal   14 steam locomotive
   5 chestnut stove      10 water crane        15 tunnel onward

Cold and dark where the Garden is warm and green: palaces must not blur.
landscape.py: snow, tracks, tunnel, forest. building.py: the station house.
platform_a.py, platform_b.py, train.py: the loci. fittings.py: lamps.
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, "scripts"), HERE]

import building  # noqa: E402
import landscape  # noqa: E402
import platform_a  # noqa: E402
import platform_b  # noqa: E402
import train  # noqa: E402
from common import MOON, MOON_AZIMUTH, MOON_COLOUR, MOON_ELEVATION, SKY, SKY_STRENGTH, materials  # noqa: E402
from loci_build import blendfile, glass, pbr  # noqa: E402
from loci_walker import geometry  # noqa: E402

OUTPUT = os.path.join(REPO, "station.blend")
SPAWN = (-13.9, -4.4, 0.0)  # just inside the gate, looking east along the platform


def more_materials(m):
    m["curtain"] = pbr("Stn_Curtain", tint=(0.5, 0.2, 0.08), rough=0.95, emission=(1.0, 0.4, 0.13), strength=0.5)
    m["planks_dry"] = pbr("Stn_PlanksDry", "weathered_planks", 1.6, (1.7, 1.5, 1.25), macro=0.2, jitter=0.2)
    m["ice"] = glass("Stn_Ice", (0.75, 0.88, 1.0), 0.35, 0.08)
    m["case_green"] = pbr("Stn_CaseGreen", "leather_white", 0.5, (0.1, 0.25, 0.16), macro=0.2, rough=0.6)
    m["case_tan"] = pbr("Stn_CaseTan", "leather_white", 0.5, (0.85, 0.45, 0.2), macro=0.2, rough=0.6)
    m["case_red"] = pbr("Stn_CaseRed", "leather_white", 0.5, (0.6, 0.09, 0.07), macro=0.2, rough=0.6)
    m["case_dark"] = pbr("Stn_CaseDark", "leather_white", 0.5, (0.2, 0.11, 0.07), macro=0.2, rough=0.6)
    m["drum"] = pbr("Stn_Drum", "rusty_metal_04", 0.7, (1.2, 1.0, 0.9), rough=0.9, metal=0.3)
    m["straw"] = pbr("Stn_Straw", tint=(0.55, 0.4, 0.18), rough=0.9, jitter=0.3)
    m["cap_blue"] = pbr("Stn_CapBlue", tint=(0.02, 0.045, 0.15), rough=0.8)
    return m


def web_scene(live, moon):
    return {
        "exposure": 1.75,
        "background": [0.02, 0.035, 0.08],
        "fog": {"range": [16, 120], "colour": [0.075, 0.115, 0.23]},
        "foliageRange": landscape.RANGE,
        "sky": {"zenith": [0.018, 0.045, 0.15], "horizon": [0.2, 0.25, 0.42], "glow": [0.1, 0.13, 0.2], "sun": list(moon), "disk": [3.2, 3.3, 3.1], "diskSize": 1.9,
                "clouds": 0.32, "cloudColour": [0.16, 0.2, 0.32], "stars": 1.6, "hills": 0.5, "hillNear": [0.1, 0.14, 0.25], "hillFar": [0.3, 0.38, 0.58], "snowLine": 0.6},
        "probe": {"at": [-1.0, -3.0, 2.2], "ref": 0.5, "strength": 1.0},
        "grade": {"bloom": 0.42, "threshold": 1.2, "radius": 0.8, "vignette": 0.36, "lift": [0.0, 0.004, 0.014], "gain": [1.0, 1.0, 1.03], "sat": 1.2, "contrast": 1.12},
        "live": {
            "wind": 0.5,
            "flames": live["flames"],
            "bulbs": live["bulbs"],
            "smoke": live["smoke"],
            "particles": [{"count": 2600, "box": [-13, -13, -1, 13, 13, 9], "colour": [0.62, 0.68, 0.85], "size": 0.03, "fall": 0.75, "drift": 0.32, "follow": True, "opacity": 0.85,
                           "dry": [[-40, -2.9, -2, -17.2, 3.7, 5], [-13.6, -12.2, -1, 3.8, -4.5, 3.6], [5.2, -6.2, 0, 6.2, -5.2, 2.6]]}],
        },
    }


def main():
    blendfile.clear_scene()
    scene = bpy.context.scene
    scene.name = "Station"
    coll = geometry.ensure_collection(scene, "Station")
    m = more_materials(materials())
    live = {"flames": [], "bulbs": [], "smoke": []}
    landscape.build(coll, m)
    building.build(coll, m)
    platform_a.build(coll, m, live)
    platform_b.build(coll, m)
    train.locomotive(coll, m, live)
    live["smoke"].append({"at": [-11.4, -10.8, 6.9], "count": 20, "rise": 0.55, "spread": 0.4, "size": 0.7, "colour": [0.24, 0.28, 0.4], "opacity": 0.35, "drift": [0.25, 0.05, 0], "life": 7})
    lighting = geometry.ensure_collection(scene, "Stn_Lighting")
    blendfile.sun(lighting, "Stn_Moon", MOON, elevation=MOON_ELEVATION, azimuth=MOON_AZIMUTH, color=MOON_COLOUR, angle=1.0)
    blendfile.sky(scene, SKY, SKY_STRENGTH)
    bpy.context.view_layer.update()
    light, solid = landscape.plant(coll, m)
    platform_a.christmas_tree(coll, m, light, solid, live)

    moon = blendfile.sun_vector(MOON_ELEVATION, MOON_AZIMUTH)
    scene["loci_export"] = {"density": 62, "samples": 48}
    scene["loci_scene"] = json.dumps(web_scene(live, moon))
    blendfile.finish(scene, OUTPUT, SPAWN, yaw=-math.pi / 2, location=(0, 0, 1), distance=34.0)


main()
