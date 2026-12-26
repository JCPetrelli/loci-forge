"""Sizes, light and materials shared by the Station's build scripts.

Platforms are at z = 0, tracks 0.95 m below. Seen from above:

    y  9 .. 3.0   platform B (snowman, bell, ...), fence and forest behind
    y  3.0 .. -2.2  two tracks (centres 1.7 and -0.9), tunnel at the west end
    y -2.2 .. -7.5  platform A, the station building behind it

A footbridge at the east end joins the platforms.
"""
import math
import random

from loci_build import decal, glass, pbr

PI = math.pi
RAIL_Z, BED_Z = -0.72, -0.95
TRACKS = (-0.9, 1.7)
A0, A1 = -7.5, -2.2  # platform A in y
B0, B1 = 3.0, 8.0
WEST, EAST = -16.6, 19.6
PORTAL_X = -17.2
MOON_ELEVATION, MOON_AZIMUTH = 27, 28
MOON, MOON_COLOUR = 1.15, (0.6, 0.74, 1.0)
SKY, SKY_STRENGTH = [0.15, 0.25, 0.52], 0.95
LAMP = (1.0, 0.62, 0.3)
rng = random.Random(23)

SNOW_ON = {"asset": "snow_02", "scale": 1.6, "tint": [2.05, 2.1, 2.2], "up": 1.0, "sharp": 0.1, "noise": 1.0, "rough": 0.75}


def snowy(amount, noise=1.0):
    return {**SNOW_ON, "amount": amount, "noise": noise}


def materials():
    m = {}
    m["snow"] = pbr("Stn_Snow", "snow_02", 2.2, (2.1, 2.15, 2.25), macro=0.08, rough=0.85, normal=1.2, jitter=0.02)
    m["paving"] = pbr("Stn_Paving", "stone_tiles_02", 2.4, (0.95, 0.98, 1.05), macro=0.25, blend=snowy(0.5, 0.55))
    m["edge"] = pbr("Stn_Edge", "stone_tiles_02", 1.6, (1.4, 1.4, 1.4), macro=0.2, blend=snowy(0.42, 1.3))
    m["brick"] = pbr("Stn_Brick", "medieval_red_brick", 1.5, (1.0, 0.72, 0.66), macro=0.2, blend=snowy(0.35))
    m["plaster"] = pbr("Stn_Plaster", "white_plaster_02", 2.4, (2.2, 1.75, 1.15), macro=0.15)
    m["ashlar"] = pbr("Stn_Ashlar", "japanese_stone_wall", 2.4, (1.25, 1.2, 1.15), macro=0.25, blend=snowy(0.45))
    m["timber"] = pbr("Stn_Timber", "fine_grained_wood", 1.2, (1.6, 1.4, 1.2), macro=0.15, jitter=0.2)
    m["green"] = pbr("Stn_Green", "fine_grained_wood", 1.2, (0.55, 2.5, 2.9), macro=0.15, jitter=0.1, rough=0.65)
    m["planks"] = pbr("Stn_Planks", "weathered_planks", 1.6, (1.5, 1.3, 1.1), macro=0.2, jitter=0.2, blend=snowy(0.34, 1.6))
    m["sleeper"] = pbr("Stn_Sleeper", "weathered_planks", 1.4, (0.8, 0.65, 0.5), macro=0.2, jitter=0.25, blend=snowy(0.42, 1.4))
    m["ballast"] = pbr("Stn_Ballast", "gravel_stones", 1.4, (1.3, 1.3, 1.35), macro=0.3, blend=snowy(0.52, 0.8))
    m["slate"] = pbr("Stn_Slate", "roof_slates_02", 2.0, (0.3, 0.38, 0.55), macro=0.2)
    m["iron"] = pbr("Stn_CastIron", tint=(0.02, 0.045, 0.035), rough=0.38, metal=0.4, macro=0.3)
    m["black"] = pbr("Stn_BlackIron", tint=(0.018, 0.018, 0.02), rough=0.32, metal=0.55, macro=0.35)
    m["steel"] = pbr("Stn_Steel", tint=(0.55, 0.56, 0.58), rough=0.3, metal=1.0, macro=0.35)
    m["girder"] = pbr("Stn_Girder", "green_metal_rust", 1.2, (1.5, 1.7, 2.0), rough=0.85, metal=0.25, macro=0.2)
    m["red"] = pbr("Stn_Red", tint=(0.42, 0.018, 0.014), rough=0.24, macro=0.15)
    m["white"] = pbr("Stn_White", tint=(0.8, 0.79, 0.75), rough=0.35, macro=0.1)
    m["yellow"] = pbr("Stn_Yellow", tint=(0.78, 0.46, 0.05), rough=0.35)
    m["brass"] = pbr("Stn_Brass", tint=(0.8, 0.54, 0.2), rough=0.24, metal=1.0, macro=0.3)
    m["copper"] = pbr("Stn_Copper", tint=(0.72, 0.32, 0.18), rough=0.3, metal=1.0, macro=0.3)
    m["loco"] = pbr("Stn_LocoGreen", tint=(0.012, 0.075, 0.045), rough=0.18, metal=0.0, macro=0.2, jitter=0.03)
    m["coal"] = pbr("Stn_Coal", "gravel_stones", 0.6, (0.3, 0.3, 0.32), rough=0.8, blend=snowy(0.3, 2.0))
    m["bark"] = pbr("Stn_Bark", "pine_bark", 0.5, (0.8, 0.75, 0.7))
    m["wood"] = pbr("Stn_SledgeWood", "hinoki_planks", 1.0, (0.95, 0.75, 0.5), jitter=0.12)
    m["wool_red"] = pbr("Stn_WoolRed", "dirty_carpet", 0.35, (9.5, 0.9, 1.0), jitter=0.1)
    m["wool_white"] = pbr("Stn_WoolWhite", "dirty_carpet", 0.35, (14, 17, 24), jitter=0.05)
    m["carrot"] = pbr("Stn_Carrot", tint=(0.85, 0.22, 0.02), rough=0.6)
    m["felt"] = pbr("Stn_Felt", tint=(0.03, 0.028, 0.03), rough=0.95)
    m["chestnut"] = pbr("Stn_Chestnut", tint=(0.2, 0.065, 0.025), rough=0.35, jitter=0.3)
    m["dark"] = pbr("Stn_Dark", tint=(0.006, 0.006, 0.007), rough=1.0)
    m["window"] = pbr("Stn_WindowGlow", tint=(0.9, 0.6, 0.3), rough=0.5, macro=0.35, emission=(1.0, 0.56, 0.22), strength=1.05)
    m["bulb"] = pbr("Stn_Bulb", tint=(1, 0.9, 0.7), rough=0.4, emission=(1.0, 0.66, 0.32), strength=14)
    m["ember"] = pbr("Stn_Ember", tint=(0.4, 0.08, 0.02), rough=0.9, emission=(1.0, 0.24, 0.03), strength=7, jitter=0.5, macro=0.6)
    m["star"] = pbr("Stn_Star", tint=(1, 0.8, 0.4), rough=0.3, emission=(1.0, 0.72, 0.3), strength=7)
    m["signal_red"] = pbr("Stn_SignalRed", tint=(0.6, 0.02, 0.02), rough=0.2, emission=(1.0, 0.05, 0.03), strength=9)
    m["signal_green"] = pbr("Stn_SignalGreen", tint=(0.02, 0.3, 0.1), rough=0.2, emission=(0.05, 1.0, 0.35), strength=1.5)
    for i, c in enumerate(((0.55, 0.03, 0.03), (0.75, 0.5, 0.14), (0.05, 0.13, 0.4), (0.6, 0.62, 0.66))):
        m[f"bauble{i}"] = pbr(f"Stn_Bauble{i}", tint=c, rough=0.1, metal=0.85, jitter=0.1)
    m["gift0"] = pbr("Stn_GiftRed", tint=(0.5, 0.03, 0.04), rough=0.4)
    m["gift1"] = pbr("Stn_GiftGreen", tint=(0.03, 0.2, 0.09), rough=0.4)
    m["gift2"] = pbr("Stn_GiftCream", tint=(0.75, 0.66, 0.48), rough=0.5)
    m["pane"] = glass("Stn_Pane", (0.85, 0.9, 0.95), 0.08, 0.04)
    m["lamp_glass"] = glass("Stn_LampGlass", (1.0, 0.85, 0.6), 0.16, 0.1)
    m["dial"] = decal("Stn_Dial", "clock_station", rough=0.4, emission=(1.0, 0.86, 0.6), strength=0.3)
    m["name"] = decal("Stn_NameSign", "sign_station", rough=0.25)
    m["tickets"] = decal("Stn_TicketSign", "sign_tickets", rough=0.25)
    m["telephone"] = decal("Stn_PhoneSign", "sign_telephone", rough=0.4, emission=(1.0, 0.85, 0.6), strength=0.12)
    m["number"] = decal("Stn_NumberPlate", "sign_number", rough=0.25)
    m["platform2"] = decal("Stn_PlatformSign", "sign_platform", rough=0.25)
    m["nuts_sign"] = decal("Stn_ChestnutSign", "sign_chestnuts", rough=0.7)
    m["timetable"] = decal("Stn_Timetable", "timetable", rough=0.8)
    m["alps"] = decal("Stn_PosterAlps", "poster_alps", rough=0.6)
    m["sea"] = decal("Stn_PosterSea", "poster_sea", rough=0.6)
    return m
