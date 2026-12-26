"""Sizes, light and materials shared by the Sunken Ship's build scripts.

The seabed is at z = 0. The galleon lies along x with her bow to the west,
upright and sunk into the sand. Seen from above:

    y -11 .. -4   open sand south of the ship: loci 1 to 5, walked west
    bow           x -11 (figurehead), rounded on foot to the north side
    hold          z 0,   x -8 .. 6, entered through the breach at x -6
    deck          z 3.2, quarterdeck x 7.6 .. 11 at z 4.2
    y 5 .. 17     sand north of the ship: loci 13 to 15, walked west
"""
import math
import random

from loci_build import glass, pbr

PI = math.pi
BOW, STERN, KEEL_Y, BEAM = -11.0, 11.0, 1.0, 3.6
DECK, QUARTER, QUARTER_X = 3.2, 4.2, 7.6
BREACH_X = -6.0
GANG_X = 4.2
SUN_ELEVATION, SUN_AZIMUTH = 64, 205
SUN, SUN_COLOUR = 5.0, (0.72, 1.0, 0.9)
SKY, SKY_STRENGTH = [0.14, 0.42, 0.5], 0.8
rng = random.Random(77)


def grown(asset="coral_ground_02", tint=(0.6, 1.25, 1.0), amount=0.45, up=0.35, scale=1.4, noise=0.8):
    return {"asset": asset, "scale": scale, "tint": list(tint), "amount": amount, "up": up, "sharp": 0.13, "noise": noise, "rough": 0.95}


SANDED = {"asset": "coast_sand_01", "scale": 1.8, "tint": [2.0, 1.9, 1.6], "amount": 0.42, "up": 1.0, "sharp": 0.12, "noise": 0.8, "rough": 0.95}


def materials():
    m = {}
    m["sand"] = pbr("Shp_Sand", "coast_sand_01", 2.4, (2.3, 2.1, 1.75), macro=0.2, normal=1.5)
    m["rock"] = pbr("Shp_Rock", "coral_fort_wall_01", 2.6, (0.9, 0.95, 0.9), macro=0.3, normal=1.3, jitter=0.18, blend=grown(amount=0.5, up=0.4))
    m["reef"] = pbr("Shp_Reef", "coral_fort_wall_01", 1.6, (1.0, 0.8, 0.8), macro=0.35, normal=1.4, jitter=0.2, blend=grown(tint=(1.5, 0.75, 0.9), amount=0.5, up=0.2, scale=1.0))
    m["hull"] = pbr("Shp_Hull", "dark_wood", 1.6, (1.2, 2.7, 4.2), macro=0.3, jitter=0.24, blend=grown(amount=0.4, up=0.15))
    m["inner"] = pbr("Shp_Inner", "dark_wood", 1.6, (1.35, 2.7, 3.9), macro=0.3, jitter=0.22, blend=grown(amount=0.25, up=0.3))
    m["frame"] = pbr("Shp_Frame", "dark_wood", 1.4, (1.3, 2.5, 3.4), macro=0.3, jitter=0.2, blend=grown(amount=0.36, up=0.3))
    m["deck"] = pbr("Shp_Deck", "dark_wood", 1.5, (1.8, 4.0, 6.2), macro=0.25, jitter=0.24, blend=SANDED)
    m["spar"] = pbr("Shp_Spar", "dark_wood", 1.2, (1.7, 3.5, 5.0), macro=0.3, jitter=0.12, blend=grown(amount=0.38, up=0.4))
    m["paint_red"] = pbr("Shp_PaintRed", "dark_wood", 1.6, (2.9, 0.9, 1.1), macro=0.25, jitter=0.15, blend=grown(amount=0.35, up=0.2))
    m["paint_blue"] = pbr("Shp_PaintBlue", "dark_wood", 1.6, (0.45, 3.6, 17.0), macro=0.25, jitter=0.15, blend=grown(amount=0.35, up=0.2))
    m["gilt"] = pbr("Shp_Gilt", tint=(0.95, 0.55, 0.13), rough=0.3, metal=0.4, macro=0.45)
    m["gold"] = pbr("Shp_Gold", tint=(1.0, 0.58, 0.1), rough=0.22, metal=0.3, macro=0.2, jitter=0.2)
    m["silver"] = pbr("Shp_Silver", tint=(0.75, 0.77, 0.78), rough=0.25, metal=0.5, macro=0.3)
    m["brass"] = pbr("Shp_Brass", tint=(0.85, 0.5, 0.16), rough=0.28, metal=0.45, macro=0.4)
    m["copper"] = pbr("Shp_Copper", tint=(0.75, 0.3, 0.13), rough=0.28, metal=0.5, macro=0.4)
    m["rust"] = pbr("Shp_Rust", "rusty_metal_04", 1.1, (1.5, 1.1, 0.95), rough=0.95, metal=0.15, macro=0.35, blend=grown(tint=(0.95, 1.1, 0.9), amount=0.36, up=0.35, scale=0.9))
    m["black"] = pbr("Shp_Black", tint=(0.02, 0.025, 0.028), rough=0.45, metal=0.3, macro=0.3)
    m["rope"] = pbr("Shp_Rope", tint=(0.34, 0.33, 0.22), rough=0.95, jitter=0.18, macro=0.4)
    m["cloth"] = pbr("Shp_Cloth", "dirty_carpet", 0.8, (11, 14, 15), jitter=0.05, normal=0.6)
    m["cloth_red"] = pbr("Shp_ClothRed", "dirty_carpet", 0.8, (11, 2.0, 2.0), jitter=0.05, normal=0.6)
    m["canvas"] = pbr("Shp_Canvas", "dirty_carpet", 0.6, (13, 12, 10), jitter=0.05, normal=0.8)
    m["rubber"] = pbr("Shp_Rubber", tint=(0.16, 0.05, 0.035), rough=0.6)
    m["lead"] = pbr("Shp_Lead", tint=(0.2, 0.22, 0.24), rough=0.5, metal=0.6, macro=0.3)
    m["clay"] = pbr("Shp_Clay", tint=(0.5, 0.17, 0.075), rough=0.85, macro=0.35, jitter=0.2, blend=grown(tint=(1.0, 1.2, 1.0), amount=0.38, up=0.35, scale=0.8, noise=1.6))
    m["shell"] = pbr("Shp_Shell", "coral_fort_wall_01", 0.9, (1.5, 1.35, 1.2), macro=0.25, rough=0.8, normal=0.7, blend=grown(tint=(0.75, 1.1, 0.9), amount=0.3, up=0.4))
    m["nacre"] = pbr("Shp_Nacre", tint=(0.88, 0.84, 0.86), rough=0.16, macro=0.12)
    m["mantle"] = pbr("Shp_Mantle", tint=(0.16, 0.1, 0.62), rough=0.35, macro=0.8, emission=(0.05, 0.08, 0.6), strength=0.35)
    m["pearl"] = pbr("Shp_Pearl", tint=(0.95, 0.93, 0.92), rough=0.08, macro=0.03, emission=(1.0, 0.9, 0.85), strength=0.55)
    m["octopus"] = pbr("Shp_Octopus", tint=(0.66, 0.085, 0.03), rough=0.35, macro=0.55, jitter=0.05)
    m["sucker"] = pbr("Shp_Sucker", tint=(0.95, 0.6, 0.45), rough=0.4)
    m["eye"] = pbr("Shp_Eye", tint=(0.95, 0.72, 0.2), rough=0.08)
    m["pink"] = pbr("Shp_CoralPink", tint=(0.85, 0.16, 0.3), rough=0.75, macro=0.3, jitter=0.2)
    m["orange"] = pbr("Shp_CoralOrange", tint=(0.95, 0.33, 0.06), rough=0.75, macro=0.3, jitter=0.2)
    m["purple"] = pbr("Shp_CoralPurple", tint=(0.4, 0.13, 0.62), rough=0.75, macro=0.3, jitter=0.2)
    m["yellow"] = pbr("Shp_CoralYellow", tint=(0.92, 0.66, 0.1), rough=0.75, macro=0.3, jitter=0.2)
    m["white"] = pbr("Shp_CoralWhite", tint=(0.8, 0.78, 0.7), rough=0.75, macro=0.25, jitter=0.15)
    m["teal"] = pbr("Shp_SpongeTeal", tint=(0.07, 0.5, 0.5), rough=0.8, macro=0.3, jitter=0.2)
    m["bone"] = pbr("Shp_Bone", tint=(0.72, 0.68, 0.54), rough=0.7, macro=0.3)
    m["bottle"] = pbr("Shp_Bottle", tint=(0.02, 0.12, 0.05), rough=0.08)
    m["dark"] = pbr("Shp_Dark", tint=(0.006, 0.01, 0.012), rough=1.0)
    m["lamp"] = pbr("Shp_Lamp", tint=(1, 0.8, 0.5), rough=0.3, emission=(1.0, 0.58, 0.22), strength=11)
    m["window"] = pbr("Shp_Window", tint=(0.9, 0.6, 0.3), rough=0.3, macro=0.4, emission=(1.0, 0.55, 0.2), strength=1.7)
    m["cave_glow"] = pbr("Shp_CaveGlow", tint=(1.0, 0.75, 0.4), rough=0.9, macro=0.3, emission=(1.0, 0.62, 0.28), strength=3.2)
    m["glow_blue"] = pbr("Shp_GlowBlue", tint=(0.1, 0.6, 0.8), rough=0.4, emission=(0.08, 0.75, 1.0), strength=5)
    m["kelp"] = pbr("Shp_KelpStalk", tint=(0.16, 0.17, 0.04), rough=0.6, jitter=0.15)
    m["glass"] = glass("Shp_Glass", (1.0, 0.86, 0.6), 0.2, 0.05)
    return m

