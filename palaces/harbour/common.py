"""Sizes, light and materials shared by the Harbour's build scripts.

The quay is at z = 0, the sea 1.1 m below. Seen from above:

    town houses along y = -6.7, the hill behind them
    quay      x -17 .. 9, y -6.5 .. 0      (north of it: the basin)
    mole      x 9 .. 15, y -6.5 .. 16, up six steps at y = 6 to z = 1
    head      a round end, centre (12, 20): lighthouse and diving bell
"""
import math
import random

from loci_build import decal, glass, pbr

PI = math.pi
SEA = -1.1
QUAY_X0, QUAY_X1, QUAY_Y0 = -17.0, 9.0, -6.5
MOLE_X0, MOLE_X1, MOLE_Y1 = 9.0, 15.0, 16.5
WALK_X0, WALK_X1 = MOLE_X0 + 0.42, MOLE_X1 - 0.55  # its paving, between coping and wall
STEP_Y, STEPS, STEP_RUN, UPPER = 5.6, 6, 0.32, 1.0
HEAD, HEAD_R = (12.0, 20.0), 5.5
FACADE = -6.7
SUN_ELEVATION, SUN_AZIMUTH = 27, 306
SUN, SUN_COLOUR = 7.6, (1.0, 0.77, 0.5)
SKY, SKY_STRENGTH = [0.36, 0.56, 0.92], 0.72
rng = random.Random(41)


def materials():
    m = {}
    m["paving"] = pbr("Hbr_Paving", "seaworn_stone_tiles", 2.6, (2.0, 1.85, 1.65), macro=0.22, normal=1.1)
    m["edge"] = pbr("Hbr_Edge", "marble_01", 2.2, (1.0, 0.95, 0.86), macro=0.25, rough=1.3, jitter=0.14)
    m["wall"] = pbr("Hbr_Wall", "seaworn_sandstone_brick", 2.4, (1.55, 1.45, 1.28), macro=0.28)
    m["wet"] = pbr("Hbr_Wet", "seaworn_sandstone_brick", 2.4, (0.5, 0.58, 0.42), macro=0.3, rough=0.5)
    m["rock"] = pbr("Hbr_Rock", "rock_face_03", 2.6, (1.35, 1.2, 1.05), macro=0.25, jitter=0.2)
    m["hill"] = pbr("Hbr_Hill", "rock_face_03", 5.0, (1.0, 1.0, 0.72), macro=0.3,
                    blend={"asset": "leafy_grass", "scale": 3.0, "tint": [1.0, 1.0, 0.7], "amount": 0.62, "up": 0.3, "sharp": 0.15, "noise": 0.5, "rough": 0.95})
    m["seabed"] = pbr("Hbr_Seabed", "coast_sand_01", 3.0, (0.35, 0.95, 1.1), macro=0.4)
    m["roof"] = pbr("Hbr_Roof", "clay_roof_tiles_02", 2.4, (1.45, 1.25, 1.1), macro=0.25)
    m["tile"] = pbr("Hbr_Tile", tint=(0.52, 0.2, 0.1), rough=0.8, jitter=0.3, macro=0.3)
    peel = {"asset": "damaged_plaster", "scale": 2.6, "tint": [1.4, 1.2, 1.0], "amount": 0.27, "sharp": 0.12, "noise": 0.55, "rough": 0.95}
    for name, tint in (("white", (2.5, 2.45, 2.35)), ("ochre", (2.1, 1.35, 0.6)), ("rose", (1.95, 0.98, 0.76)), ("blue", (0.72, 1.2, 1.65)), ("lemon", (2.1, 1.75, 0.95)),
                       ("terra", (1.7, 0.72, 0.42))):
        m[f"plaster_{name}"] = pbr(f"Hbr_Plaster_{name}", "white_plaster_02", 2.6, tint, macro=0.16, blend=peel)
    m["door_blue"] = pbr("Hbr_DoorBlue", "distressed_painted_planks", 1.4, (0.28, 0.85, 1.6), jitter=0.08)
    m["door_green"] = pbr("Hbr_DoorGreen", "distressed_painted_planks", 1.4, (0.35, 0.9, 0.62), jitter=0.08)
    m["shutter_green"] = pbr("Hbr_ShutterGreen", tint=(0.045, 0.16, 0.1), rough=0.55, jitter=0.12)
    m["shutter_blue"] = pbr("Hbr_ShutterBlue", tint=(0.05, 0.2, 0.36), rough=0.55, jitter=0.12)
    m["shutter_brown"] = pbr("Hbr_ShutterBrown", tint=(0.2, 0.09, 0.045), rough=0.6, jitter=0.12)
    m["pane"] = pbr("Hbr_Pane", tint=(0.02, 0.03, 0.04), rough=0.06, metal=0.0, macro=0.1)
    m["wood"] = pbr("Hbr_Wood", "weathered_planks", 1.4, (1.9, 1.65, 1.3), macro=0.2, jitter=0.18)
    m["timber"] = pbr("Hbr_Timber", "old_wood_floor", 1.4, (1.5, 1.25, 1.0), macro=0.2, jitter=0.18)
    m["oak"] = pbr("Hbr_Oak", "hinoki_planks", 1.0, (1.0, 0.72, 0.44), jitter=0.12)
    m["wicker"] = pbr("Hbr_Wicker", tint=(0.5, 0.31, 0.13), rough=0.85, jitter=0.28)
    m["rope"] = pbr("Hbr_Rope", tint=(0.55, 0.42, 0.25), rough=0.95, jitter=0.15, macro=0.3)
    m["net"] = pbr("Hbr_Net", tint=(0.08, 0.32, 0.36), rough=0.9, jitter=0.15)
    m["net_red"] = pbr("Hbr_NetRed", tint=(0.52, 0.12, 0.06), rough=0.9, jitter=0.15)
    m["cork"] = pbr("Hbr_Cork", tint=(0.78, 0.38, 0.1), rough=0.8, jitter=0.2)
    m["iron"] = pbr("Hbr_Iron", "rusty_metal_04", 1.0, (0.7, 0.6, 0.55), rough=0.8, metal=0.4)
    m["black"] = pbr("Hbr_Black", tint=(0.02, 0.022, 0.025), rough=0.4, metal=0.4, macro=0.3)
    m["steel"] = pbr("Hbr_Steel", tint=(0.6, 0.62, 0.64), rough=0.28, metal=1.0, macro=0.3)
    m["brass"] = pbr("Hbr_Brass", tint=(0.82, 0.56, 0.22), rough=0.24, metal=1.0, macro=0.3)
    m["copper"] = pbr("Hbr_Copper", tint=(0.72, 0.34, 0.19), rough=0.34, metal=1.0, macro=0.45)
    m["verdigris"] = pbr("Hbr_Verdigris", "green_metal_rust", 1.0, (1.3, 4.0, 3.6), rough=0.9, metal=0.2)
    m["red"] = pbr("Hbr_Red", tint=(0.6, 0.045, 0.03), rough=0.38, macro=0.16)
    m["white"] = pbr("Hbr_White", tint=(0.84, 0.82, 0.77), rough=0.4, macro=0.12)
    m["blue"] = pbr("Hbr_Blue", tint=(0.025, 0.17, 0.42), rough=0.36, macro=0.16)
    m["turquoise"] = pbr("Hbr_Turquoise", tint=(0.04, 0.4, 0.44), rough=0.36, macro=0.16)
    m["yellow"] = pbr("Hbr_Yellow", tint=(0.86, 0.5, 0.06), rough=0.4, macro=0.14)
    m["tar"] = pbr("Hbr_Tar", tint=(0.035, 0.03, 0.028), rough=0.6, macro=0.3)
    m["cream_cloth"] = pbr("Hbr_CreamCloth", "dirty_carpet", 0.32, (15, 19, 25), jitter=0.04, normal=0.25)
    m["red_cloth"] = pbr("Hbr_RedCloth", "dirty_carpet", 0.32, (11, 2.0, 1.7), jitter=0.04, normal=0.25)
    m["blue_cloth"] = pbr("Hbr_BlueCloth", "dirty_carpet", 0.32, (1.6, 7.5, 17), jitter=0.04, normal=0.25)
    m["sail"] = pbr("Hbr_Sail", "dirty_carpet", 0.4, (14.5, 7.5, 4.6), jitter=0.03, normal=0.25)
    m["gingham"] = pbr("Hbr_Gingham", "fabric_pattern_07", 0.5, (1.5, 1.4, 1.4), jitter=0)
    m["ice"] = pbr("Hbr_Ice", "snow_02", 0.7, (2.2, 2.5, 2.7), rough=0.3, normal=1.6, jitter=0.05)
    m["silver_fish"] = pbr("Hbr_SilverFish", tint=(0.5, 0.58, 0.64), rough=0.18, metal=0.75, jitter=0.25, macro=0.4)
    m["blue_fish"] = pbr("Hbr_BlueFish", tint=(0.06, 0.18, 0.3), rough=0.18, metal=0.6, jitter=0.25, macro=0.4)
    m["red_fish"] = pbr("Hbr_RedFish", tint=(0.75, 0.16, 0.1), rough=0.22, metal=0.25, jitter=0.25, macro=0.35)
    m["lobster"] = pbr("Hbr_Lobster", tint=(0.62, 0.07, 0.03), rough=0.3, jitter=0.2)
    m["bark"] = pbr("Hbr_Bark", "sakura_bark", 0.6, (0.9, 0.85, 0.75))
    m["earth"] = pbr("Hbr_Earth", "gravel_floor_02", 0.8, (0.35, 0.25, 0.18))
    m["terracotta"] = pbr("Hbr_Terracotta", tint=(0.55, 0.22, 0.12), rough=0.8, macro=0.3, jitter=0.15)
    m["lamp"] = pbr("Hbr_Lamp", tint=(1, 0.85, 0.6), rough=0.3, emission=(1.0, 0.68, 0.34), strength=7)
    m["beacon"] = pbr("Hbr_Beacon", tint=(1, 0.9, 0.7), rough=0.2, emission=(1.0, 0.82, 0.5), strength=10)
    m["dark"] = pbr("Hbr_Dark", tint=(0.012, 0.012, 0.014), rough=1.0)
    m["glass"] = glass("Hbr_Glass", (0.8, 0.92, 0.95), 0.14, 0.04)
    m["lens"] = glass("Hbr_Lens", (0.95, 0.95, 0.8), 0.3, 0.03)
    m["sundial"] = decal("Hbr_SundialFace", "sundial", rough=0.6)
    m["fish_sign"] = decal("Hbr_FishSign", "sign_fish", rough=0.6)
    m["cafe_sign"] = decal("Hbr_CafeSign", "sign_cafe", rough=0.6)
    m["bell_sign"] = decal("Hbr_BellSign", "sign_nautilus", rough=0.3, metal=0.5)
    return m
