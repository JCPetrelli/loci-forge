"""Sizes and materials shared by the Archive's build scripts.

The hall is 18 x 15 m and 9 m high: x -9..9, y -9..6. Entrance in the front
wall (y = -9), three tall windows in the left wall, the great bookcase on the
back wall under a hole in the roof, a gallery along the right wall.
"""
import math
import random

from loci_build import decal, glass, pbr

PI = math.pi
X0, X1, Y0, Y1, TOP = -9.0, 9.0, -9.0, 6.0, 9.0
INTERIOR = (X0, Y0, 0.0, X1, Y1, TOP)
WINDOWS = [(-6.35, -3.75), (-1.75, 0.85), (2.75, 5.35)]  # y ranges
SILL, HEAD = 1.95, 6.7
HOLE = (-2.2, 0.5, 2.6, 4.2)  # x0, y0, x1, y1
BEAMS = (-6.0, -1.5, 3.0)
GALLERY_Z = 3.6
GALLERY_Y = (-2.3, 6.0)
SUN_ELEVATION, SUN_AZIMUTH = 29, 262
SUN, SUN_COLOUR = 21.0, (1.0, 0.76, 0.5)
SKY, SKY_STRENGTH = [0.5, 0.64, 0.86], 5.0
WARM = (1.0, 0.68, 0.38)
rng = random.Random(7)

# Bindings, as tints over a white leather
OXBLOOD, TAN, BROWN, FOREST, NAVY, OCHRE, BLACK, CREAM = (
    (0.42, 0.045, 0.035), (0.62, 0.32, 0.13), (0.24, 0.1, 0.045), (0.05, 0.16, 0.075), (0.04, 0.075, 0.2),
    (0.66, 0.42, 0.12), (0.05, 0.042, 0.04), (0.95, 0.8, 0.56))
BINDINGS = [OXBLOOD, OXBLOOD, TAN, BROWN, BROWN, BROWN, FOREST, TAN, NAVY, OCHRE, BLACK, CREAM]


def materials():
    m = {}
    m["floor"] = pbr("Arc_Floor", "old_wood_floor", 2.3, (2.5, 2.05, 1.6), macro=0.3, rough=0.75)
    m["plaster"] = pbr("Arc_Plaster", "white_plaster_02", 2.8, (2.5, 2.3, 2.05), macro=0.3,
                       blend={"asset": "damaged_plaster", "scale": 3.0, "tint": [1.7, 1.68, 1.6], "amount": 0.34, "up": 0,
                              "sharp": 0.05, "noise": 0.6, "rough": 0.95})
    m["trim"] = pbr("Arc_Trim", "white_plaster_02", 2.0, (2.0, 1.9, 1.75), macro=0.2)
    m["wood"] = pbr("Arc_Wood", "fine_grained_wood", 1.1, (2.9, 2.35, 2.0), macro=0.15, jitter=0.16, rough=0.8)
    m["dark"] = pbr("Arc_DarkWood", "fine_grained_wood", 1.1, (1.5, 1.15, 0.95), macro=0.15, jitter=0.16, rough=0.75)
    m["cherry"] = pbr("Arc_Cherry", "wood_table_worn", 1.3, (1.35, 1.5, 1.9), macro=0.1, jitter=0.12, rough=0.75)
    m["beam"] = pbr("Arc_Beam", "weathered_planks", 1.6, (1.5, 1.2, 0.95), macro=0.2, jitter=0.2)
    m["stone"] = pbr("Arc_Stone", "marble_01", 1.8, (1.45, 1.6, 2.3), macro=0.12, rough=0.9, normal=0.6)
    m["marble"] = pbr("Arc_Marble", tint=(0.82, 0.79, 0.73), rough=0.3)
    m["brass"] = pbr("Arc_Brass", tint=(0.78, 0.52, 0.2), rough=0.27, metal=1.0, macro=0.35)
    m["old_brass"] = pbr("Arc_OldBrass", tint=(0.42, 0.28, 0.13), rough=0.42, metal=1.0, macro=0.45)
    m["gilt"] = pbr("Arc_Gilt", tint=(0.8, 0.53, 0.2), rough=0.36, metal=0.9, macro=0.3)
    m["steel"] = pbr("Arc_Steel", "metal_plate_02", 0.7, (3.0, 3.6, 4.6), rough=0.7, metal=1.0, normal=0.5)
    m["iron"] = pbr("Arc_Iron", tint=(0.035, 0.034, 0.034), rough=0.5, metal=0.5, macro=0.3)
    m["leather"] = pbr("Arc_Leather", "leather_white", 0.45, (0.95, 0.95, 0.95), macro=0.25, jitter=0.2, normal=0.7, rough=0.55)
    m["seat"] = pbr("Arc_Seat", "leather_white", 0.8, (0.62, 0.07, 0.045), macro=0.2, normal=1.0, rough=0.5)
    m["paper"] = pbr("Arc_Paper", tint=(0.56, 0.45, 0.3), rough=0.9, macro=0.15, jitter=0.18)
    m["script"] = decal("Arc_Script", "manuscript", rough=0.9)
    m["score"] = decal("Arc_Score", "score", rough=0.9)
    m["dial"] = decal("Arc_Dial", "clock_archive", rough=0.6)
    m["astronomer"] = decal("Arc_Astronomer", "painting_astronomer", rough=0.35, tint=(1.25, 1.2, 1.15))
    m["ice"] = decal("Arc_SeaOfIce", "painting_ice", rough=0.35, tint=(1.25, 1.2, 1.15))
    m["globe"] = decal("Arc_GlobeMap", "globe", rough=0.35, tint=(1.05, 1.0, 0.95))
    m["globe"]["loci_big"] = True
    m["rug"] = pbr("Arc_Rug", "quatrefoil_jacquard_fabric", 1.1, (0.62, 0.8, 0.8), macro=0.25, rough=1.0)
    m["rug_border"] = pbr("Arc_RugBorder", "dirty_carpet", 1.0, (9.0, 7.5, 5.0), macro=0.2)
    m["rug_blue"] = pbr("Arc_RugBlue", "dirty_carpet", 1.0, (0.9, 1.9, 5.0), macro=0.2)
    m["curtain"] = pbr("Arc_Curtain", "velour_velvet", 0.9, (0.5, 0.9, 0.5), macro=0.25, normal=0.7)
    m["lacquer"] = pbr("Arc_Lacquer", tint=(0.012, 0.01, 0.009), rough=0.07, macro=0.25, jitter=0.0)
    m["ivory"] = pbr("Arc_Ivory", tint=(0.82, 0.77, 0.64), rough=0.25, jitter=0.05)
    m["wax"] = pbr("Arc_Wax", tint=(0.86, 0.78, 0.6), rough=0.5, emission=(1.0, 0.6, 0.3), strength=0.25)
    m["banker"] = pbr("Arc_BankerGreen", tint=(0.02, 0.3, 0.1), rough=0.08, emission=(0.08, 0.75, 0.25), strength=0.9)
    m["bulb"] = pbr("Arc_Bulb", tint=(1, 0.9, 0.7), rough=0.4, emission=(1.0, 0.72, 0.42), strength=14)
    m["shade"] = pbr("Arc_Shade", tint=(0.8, 0.66, 0.46), rough=0.9, emission=(1.0, 0.66, 0.34), strength=1.7, macro=0.1)
    m["crystal"] = pbr("Arc_Crystal", tint=(0.4, 0.75, 0.95), rough=0.08, emission=(0.1, 0.55, 1.0), strength=1.1, jitter=0.4)
    m["door_green"] = pbr("Arc_DoorGreen", "fine_grained_wood", 0.9, (0.75, 3.6, 4.4), rough=0.7, jitter=0.2)
    m["door_glow"] = pbr("Arc_DoorGlow", tint=(1, 0.9, 0.7), emission=(1.0, 0.78, 0.45), strength=9)
    m["rubble"] = pbr("Arc_Rubble", "damaged_plaster", 1.0, (1.6, 1.55, 1.45), macro=0.3)
    m["rock"] = pbr("Arc_Rock", "rock_wall_10", 0.6, (1.6, 2.0, 3.2), macro=0.3)
    m["tile"] = pbr("Arc_RoofTile", "medieval_red_brick", 0.9, (1.1, 0.9, 0.8), macro=0.3)
    m["soil"] = pbr("Arc_Soil", "gravel_stones", 0.7, (0.75, 0.55, 0.35))
    m["vine"] = pbr("Arc_Vine", "sakura_bark", 0.5, (0.5, 0.4, 0.35))
    m["blotter"] = pbr("Arc_Blotter", "leather_white", 0.5, (0.09, 0.26, 0.13), macro=0.2, rough=0.7)
    m["velvet"] = pbr("Arc_CaseVelvet", "velour_velvet", 0.4, (0.35, 0.7, 0.6), macro=0.1)
    m["sand"] = pbr("Arc_Sand", tint=(0.72, 0.5, 0.24), rough=0.95)
    m["seat_dark"] = pbr("Arc_BarrelLeather", "leather_white", 0.3, (0.13, 0.06, 0.035), rough=0.6)
    m["lens"] = pbr("Arc_Lens", tint=(0.03, 0.05, 0.09), rough=0.03)
    m["green_enamel"] = pbr("Arc_GreenEnamel", tint=(0.025, 0.09, 0.055), rough=0.2)
    m["pane"] = glass("Arc_Pane", (0.8, 0.88, 0.85), 0.1, 0.12)
    m["case"] = glass("Arc_CaseGlass", (0.9, 0.95, 0.97), 0.04, 0.02)
    return m
