"""Sizes, colours and materials shared by the garden's build scripts."""
import math
import random

from loci_build import decal, pbr

HALF_X, HALF_Y, WALL_H = 12.0, 10.0, 2.45
POND = (4.6, 3.3)  # half axes
PI = math.pi
SKY, SKY_STRENGTH = [0.46, 0.58, 0.74], 1.7
SUN_ELEVATION, SUN_AZIMUTH = 34, 228
rng = random.Random(11)

# Gravel loop: half width, west/east x, south/north y
PATH_W, PATH_X, PATH_S, PATH_N = 0.9, 8.0, -7.4, 6.4


def path_distance(x, y):
    """Distance outside the gravel (negative on it)."""
    ring = max(abs(x) - PATH_X, -(y - PATH_S) if y < PATH_S else y - PATH_N)
    inner = min(PATH_X - abs(x), y - PATH_S, PATH_N - y)
    if ring > 0:
        d = math.hypot(max(0, abs(x) - PATH_X), max(0, PATH_S - y, y - PATH_N))
    else:
        d = max(0, inner)
    spur = max(abs(x) - 1.0 + PATH_W, PATH_S - y if y > PATH_S else 0)
    if y < PATH_S:
        d = min(d, max(0, abs(x) - 1.0 + PATH_W))
    del spur
    return d - PATH_W


def materials():
    m = {}
    m["moss"] = pbr("Gdn_Moss", "leafy_grass", 1.7, (0.62, 0.86, 0.42), macro=0.5, normal=1.3)
    m["gravel"] = pbr("Gdn_Gravel", "gravel_floor_02", 1.3, (1.25, 1.2, 1.1), macro=0.12, normal=1.3)
    m["bed"] = pbr("Gdn_PondBed", "gravel_stones", 1.6, (0.7, 0.95, 0.75), macro=0.4)
    m["raked"] = decal("Gdn_Raked", "raked", rough=0.95, normal=1.0, tint=(1.05, 1.02, 0.98))
    m["plaster"] = pbr("Gdn_Plaster", "white_plaster_02", 2.4, (2.0, 1.93, 1.75), macro=0.1, normal=0.7)
    m["tile"] = pbr("Gdn_RoofTile", "metal_plate_02", 1.4, (0.95, 1.05, 1.2), rough=0.95, metal=0.0, normal=0.35, macro=0.3,
                    jitter=0.22)
    m["stone"] = pbr("Gdn_Stone", "rock_face_03", 1.5, (1.0, 1.28, 1.55), macro=0.2, normal=0.9,
                     blend={"asset": "mossy_rock", "scale": 1.0, "tint": [0.95, 1.15, 0.65], "amount": 0.52, "up": 0.8,
                            "sharp": 0.16, "noise": 1.6})
    m["step"] = pbr("Gdn_Step", "stone_tiles_02", 2.1, (1.2, 1.2, 1.14), macro=0.25)
    m["rock"] = pbr("Gdn_Rock", "rock_face_03", 1.6, (0.78, 0.96, 1.16), macro=0.3, normal=1.3,
                    blend={"asset": "mossy_rock", "scale": 1.1, "tint": [0.9, 1.15, 0.6], "amount": 0.6, "up": 0.9,
                           "sharp": 0.16, "noise": 1.2})
    m["footing"] = pbr("Gdn_Footing", "japanese_stone_wall", 1.5, (1.1, 1.1, 1.05), macro=0.2)
    m["hinoki"] = pbr("Gdn_Hinoki", "hinoki_planks", 1.6, (1.0, 0.92, 0.8), macro=0.12, jitter=0.16)
    m["dark_wood"] = pbr("Gdn_DarkWood", "wood_table_worn", 1.3, (0.8, 0.72, 0.66), macro=0.15, jitter=0.2)
    m["old_wood"] = pbr("Gdn_OldWood", "weathered_planks", 1.6, (1.5, 1.4, 1.25), macro=0.2, jitter=0.2)
    m["vermilion"] = pbr("Gdn_Vermilion", tint=(0.6, 0.075, 0.02), rough=0.34, macro=0.22, jitter=0.12)
    m["black"] = pbr("Gdn_Black", tint=(0.018, 0.018, 0.02), rough=0.35, macro=0.2)
    m["iron"] = pbr("Gdn_Iron", "metal_plate_02", 0.8, (0.6, 0.6, 0.62), rough=0.9, metal=0.6, normal=0.6)
    m["bamboo"] = pbr("Gdn_Bamboo", tint=(0.3, 0.36, 0.09), rough=0.35, macro=0.4, jitter=0.3)
    m["dry_bamboo"] = pbr("Gdn_DryBamboo", tint=(0.52, 0.4, 0.17), rough=0.42, macro=0.35, jitter=0.15)
    m["bark"] = pbr("Gdn_Bark", "sakura_bark", 0.9, (0.75, 0.62, 0.58), normal=1.6, macro=0.25)
    m["pine_bark"] = pbr("Gdn_PineBark", "pine_bark", 0.35, (1.0, 0.95, 0.9), normal=1.4)
    m["straw"] = pbr("Gdn_Straw", "reed_roof_03", 1.1, (1.85, 1.7, 1.4), normal=1.1, macro=0.1)
    m["rope"] = pbr("Gdn_Rope", "reed_roof_03", 0.5, (1.35, 1.15, 0.8), normal=1.6)
    m["skin"] = decal("Gdn_DrumSkin", "tomoe", rough=0.55)
    m["lacquer"] = pbr("Gdn_Lacquer", "dark_wood", 1.2, (1.15, 0.42, 0.34), rough=0.45, normal=0.5)
    m["tatami"] = pbr("Gdn_Tatami", "reed_roof_03", 0.45, (1.35, 1.5, 0.95), normal=0.5, macro=0.08)
    m["paper"] = pbr("Gdn_Shoji", tint=(0.86, 0.82, 0.72), rough=0.95, macro=0.06, emission=(1.0, 0.8, 0.52), strength=0.32)
    m["cloth_dark"] = pbr("Gdn_ClothDark", tint=(0.03, 0.05, 0.1), rough=0.9)
    m["cobalt"] = pbr("Gdn_Cobalt", tint=(0.02, 0.055, 0.2), rough=0.12, macro=0.3)
    m["still_water"] = pbr("Gdn_StillWater", tint=(0.02, 0.035, 0.04), rough=0.04)
    m["umbrella"] = pbr("Gdn_Umbrella", tint=(0.62, 0.035, 0.03), rough=0.5, macro=0.12, jitter=0.12)
    m["felt"] = pbr("Gdn_Felt", "velour_velvet", 0.6, (0.95, 0.22, 0.25), normal=0.7)
    m["bronze"] = pbr("Gdn_Bronze", tint=(0.5, 0.33, 0.14), rough=0.38, metal=0.9, macro=0.35)
    m["gold"] = pbr("Gdn_Gold", tint=(0.85, 0.58, 0.2), rough=0.25, metal=1.0)
    m["flame"] = pbr("Gdn_LanternGlow", tint=(0.95, 0.85, 0.6), rough=0.9, emission=(1.0, 0.62, 0.26), strength=5.0)
    m["scroll"] = decal("Gdn_Scroll", "scroll", rough=0.9)
    for i in range(5):
        m[f"label{i}"] = decal(f"Gdn_Sake{i}", f"sake_{i}", rough=0.8)
    return m
