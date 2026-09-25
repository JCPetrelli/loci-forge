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
"""
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Vector

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "scripts"))

from loci_build import Batch, blendfile, emissive, fabric, plain, point_light  # noqa: E402
from loci_build.batch import frame  # noqa: E402
from loci_walker import character, geometry  # noqa: E402

OUTPUT = os.path.join(REPO, "garden.blend")
COLLECTION = "Garden"
SPAWN = (0.0, -8.6, 0.0)  # just inside the entry gate, facing the pond
HALF_X, HALF_Y, WALL_H = 12.0, 10.0, 2.6
PI = math.pi
rng = random.Random(11)

# Sky colour, shared by the bake (world) and the web player (background).
SKY = (0.52, 0.68, 0.86)


def ring(n, radius, phase=0.0):
    return [(math.cos(phase + i * 2 * PI / n) * radius, math.sin(phase + i * 2 * PI / n) * radius)
            for i in range(n)]


# -- materials -------------------------------------------------------------------

def materials():
    m = {}
    m["moss"] = fabric("Gdn_Moss", (0.04, 0.1, 0.025), (0.12, 0.22, 0.05), scale=2.5, roughness=0.95)
    m["gravel"] = fabric("Gdn_Gravel", (0.42, 0.41, 0.38), (0.72, 0.71, 0.67), scale=45.0, roughness=0.9)
    m["raked"] = fabric("Gdn_Raked", (0.62, 0.61, 0.57), (0.82, 0.81, 0.77), scale=60.0, roughness=0.9)
    m["plaster"] = plain("Gdn_Plaster", (0.86, 0.83, 0.76), 0.85)
    m["tile"] = plain("Gdn_RoofTile", (0.1, 0.11, 0.12), 0.5)
    m["stone"] = fabric("Gdn_Stone", (0.3, 0.3, 0.28), (0.52, 0.51, 0.47), scale=6.0, roughness=0.85)
    m["rock"] = fabric("Gdn_Rock", (0.18, 0.18, 0.17), (0.38, 0.37, 0.34), scale=4.0, roughness=0.9)
    m["hinoki"] = plain("Gdn_Hinoki", (0.62, 0.46, 0.28), 0.6)
    m["dark_wood"] = plain("Gdn_DarkWood", (0.12, 0.07, 0.04), 0.55)
    m["vermilion"] = plain("Gdn_Vermilion", (0.78, 0.13, 0.05), 0.5)
    m["black"] = plain("Gdn_Black", (0.02, 0.02, 0.02), 0.4)
    m["water"] = plain("Gdn_Water", (0.02, 0.1, 0.1), 0.05)
    m["koi"] = plain("Gdn_Koi", (0.95, 0.38, 0.05), 0.4)
    m["koi_white"] = plain("Gdn_KoiWhite", (0.92, 0.9, 0.86), 0.4)
    m["bamboo"] = plain("Gdn_Bamboo", (0.36, 0.46, 0.13), 0.45)
    m["bamboo_leaf"] = plain("Gdn_BambooLeaf", (0.1, 0.25, 0.05), 0.7)
    m["bark"] = plain("Gdn_Bark", (0.1, 0.06, 0.05), 0.8)
    m["blossom"] = plain("Gdn_Blossom", (0.96, 0.62, 0.72), 0.7)
    m["blossom_pale"] = plain("Gdn_BlossomPale", (0.98, 0.8, 0.85), 0.7)
    m["pine"] = plain("Gdn_Pine", (0.05, 0.16, 0.06), 0.75)
    m["straw"] = plain("Gdn_Straw", (0.86, 0.8, 0.62), 0.9)
    m["rope"] = plain("Gdn_Rope", (0.55, 0.45, 0.3), 0.9)
    m["ink"] = plain("Gdn_Ink", (0.05, 0.05, 0.06), 0.6)
    m["drum_skin"] = plain("Gdn_DrumSkin", (0.85, 0.78, 0.6), 0.6)
    m["lacquer"] = plain("Gdn_Lacquer", (0.35, 0.05, 0.03), 0.3)
    m["tatami"] = fabric("Gdn_Tatami", (0.5, 0.45, 0.24), (0.62, 0.57, 0.33), scale=80.0, roughness=0.8)
    m["paper"] = plain("Gdn_Shoji", (0.93, 0.91, 0.84), 0.9)
    m["porcelain"] = plain("Gdn_Porcelain", (0.93, 0.94, 0.96), 0.2)
    m["cobalt"] = plain("Gdn_Cobalt", (0.05, 0.12, 0.5), 0.2)
    m["umbrella"] = plain("Gdn_Umbrella", (0.8, 0.06, 0.06), 0.6)
    m["felt"] = plain("Gdn_Felt", (0.75, 0.08, 0.08), 0.95)
    m["carp_red"] = plain("Gdn_CarpRed", (0.85, 0.08, 0.06), 0.6)
    m["carp_blue"] = plain("Gdn_CarpBlue", (0.08, 0.25, 0.75), 0.6)
    m["carp_black"] = plain("Gdn_CarpBlack", (0.04, 0.04, 0.05), 0.6)
    m["bronze"] = plain("Gdn_Bronze", (0.35, 0.22, 0.1), 0.4, 0.6)
    m["flame"] = emissive("Gdn_LanternGlow", (1.0, 0.7, 0.35), 3.0, base=(0.95, 0.85, 0.6))
    return m


# -- enclosure -----------------------------------------------------------------------

def enclosure(coll, m):
    b = Batch("Gdn_Ground")
    b.box((0, 0, -0.1), (2 * HALF_X + 12, 2 * HALF_Y + 12, 0.2), m["moss"])
    b.build(coll)

    # White plaster walls with a dark tiled coping
    t = 0.4
    b = Batch("Gdn_Walls")
    walls = (((0, HALF_Y + t / 2), (2 * HALF_X + 2 * t, t)),
             ((0, -HALF_Y - t / 2), (2 * HALF_X + 2 * t, t)),
             ((-HALF_X - t / 2, 0), (t, 2 * HALF_Y)),
             ((HALF_X + t / 2, 0), (t, 2 * HALF_Y)))
    for (cx, cy), (sx, sy) in walls:
        b.box((cx, cy, 0.15), (sx + 0.06, sy + 0.06, 0.3), m["stone"])  # stone footing
        b.box((cx, cy, WALL_H / 2), (sx, sy, WALL_H), m["plaster"])
        grow = (0.5 if sx < sy else 0.0, 0.5 if sy < sx else 0.0)
        b.box((cx, cy, WALL_H + 0.06), (sx + grow[0], sy + grow[1], 0.12), m["tile"])
        b.box((cx, cy, WALL_H + 0.16), (sx + grow[0] * 0.3, sy + grow[1] * 0.3, 0.1), m["tile"])
    b.build(coll, bevel=0.01)

    # Bamboo grove beyond the walls: the skyline, never a locus
    b = Batch("Gdn_BambooGrove")
    for _ in range(170):
        side = rng.random()
        if side < 0.3:
            x, y = rng.uniform(-HALF_X - 5, HALF_X + 5), HALF_Y + rng.uniform(1.0, 5.0)
        elif side < 0.5:
            x, y = rng.uniform(-HALF_X - 5, HALF_X + 5), -HALF_Y - rng.uniform(1.0, 5.0)
        elif side < 0.75:
            x, y = -HALF_X - rng.uniform(1.0, 5.0), rng.uniform(-HALF_Y, HALF_Y)
        else:
            x, y = HALF_X + rng.uniform(1.0, 5.0), rng.uniform(-HALF_Y, HALF_Y)
        h = rng.uniform(5.0, 8.5)
        lean = Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0))
        top = Vector((x, y, h)) + lean
        b.rod((x, y, 0), top, rng.uniform(0.035, 0.06), m["bamboo"], segments=6)
        for _ in range(6):
            c = top + Vector((rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), -rng.uniform(0.0, h * 0.4)))
            r = rng.uniform(0.18, 0.32)
            b.sphere(c, (r, r, rng.uniform(0.45, 0.8)), m["bamboo_leaf"], rot=(rng.uniform(-0.4, 0.4), 0, 0),
                     segments=7)
    b.build(coll, nocollide=True)


def paths(coll, m):
    """A gravel loop round the pond, a spur from the gate, stepping stones."""
    b = Batch("Gdn_Paths")
    w, x0, y0, y1 = 1.8, 8.0, -7.4, 6.4
    z = 0.012
    b.box((0, y0, z), (2 * x0 + w, w, 0.024), m["gravel"])
    b.box((0, y1, z), (2 * x0 + w, w, 0.024), m["gravel"])
    b.box((-x0, (y0 + y1) / 2, z), (w, y1 - y0, 0.024), m["gravel"])
    b.box((x0, (y0 + y1) / 2, z), (w, y1 - y0, 0.024), m["gravel"])
    b.box((0, (-HALF_Y + y0) / 2, z), (2.0, HALF_Y + y0 + 0.2, 0.024), m["gravel"])  # gate spur
    b.build(coll)

    b = Batch("Gdn_SteppingStones")
    for y in (-6.0, -5.2, -4.4):  # from the loop to the bridge
        b.cyl((rng.uniform(-0.15, 0.15), y, 0.04), 0.32, 0.3, 0.08, m["stone"], segments=10, smooth=False)
    for y in (4.4, 5.2):
        b.cyl((rng.uniform(-0.15, 0.15), y, 0.04), 0.32, 0.3, 0.08, m["stone"], segments=10, smooth=False)
    b.build(coll)


# -- 1 entry gate -----------------------------------------------------------------------

def entry_gate(coll, m):
    """A roofed wooden gate in the south wall, doors shut behind you."""
    y = -HALF_Y
    b = Batch("Gdn_EntryGate")
    for sx in (-1, 1):
        b.box((sx * 1.25, y, 1.6), (0.24, 0.24, 3.2), m["dark_wood"])
        b.box((sx * 0.6, y + 0.05, 1.3), (1.14, 0.08, 2.6), m["hinoki"])  # door leaves
        for dz in (0.5, 1.3, 2.1):
            b.box((sx * 0.6, y + 0.1, dz), (1.1, 0.02, 0.05), m["black"])
        b.sphere((sx * 0.12, y + 0.12, 1.3), (0.04, 0.04, 0.04), m["bronze"])
    b.box((0, y, 2.95), (2.9, 0.3, 0.22), m["dark_wood"])  # lintel
    # gabled roof along x
    for side in (-1, 1):
        b.box((0, y + side * 0.55, 3.45), (3.6, 1.25, 0.1), m["tile"], rot=(side * 0.45, 0, 0))
    b.box((0, y, 3.72), (3.7, 0.16, 0.14), m["tile"])  # ridge
    b.build(coll, bevel=0.01)


# -- 2 arched bridge over the koi pond -------------------------------------------------------

def pond_and_bridge(coll, m):
    rx, ry = 4.6, 3.3
    b = Batch("Gdn_Pond")
    b.cyl((0, 0, 0.02), 1.0, 1.0, 0.04, m["water"], rot=(0, 0, 0), segments=64, smooth=False)
    b.build(coll)
    pond = bpy.data.objects["Gdn_Pond"]
    pond.scale = (rx, ry, 1.0)
    bpy.context.view_layer.update()
    pond.data.transform(pond.matrix_basis)
    pond.matrix_basis.identity()

    b = Batch("Gdn_PondRim")
    n = 64
    for i in range(n):
        a = i * 2 * PI / n
        p = Vector((math.cos(a) * rx, math.sin(a) * ry, 0.08))
        s = rng.uniform(0.22, 0.34)
        b.sphere(p, (s, s * 0.9, rng.uniform(0.1, 0.16)), m["rock"], rot=(0, 0, a), segments=8)
    b.build(coll)

    b = Batch("Gdn_Koi")
    for i in range(9):
        a = rng.uniform(0, 2 * PI)
        r = rng.uniform(0.3, 0.8)
        p = Vector((math.cos(a) * rx * r, math.sin(a) * ry * r, 0.05))
        if abs(p.x) < 1.0:
            p.x += 1.4 if p.x >= 0 else -1.4  # keep clear of the bridge
        yaw = rng.uniform(0, 2 * PI)
        b.sphere(p, (0.18, 0.06, 0.03), m["koi"] if i % 3 else m["koi_white"], rot=(0, 0, yaw), segments=10)
    b.build(coll, nocollide=True)

    # The bridge crosses north-south: a stepped arch low enough for the walker
    half, top, width = 4.0, 0.85, 1.5
    steps = 16
    b = Batch("Gdn_Bridge")
    run = 2 * half / steps
    heights = []
    for i in range(steps):
        yc = -half + run * (i + 0.5)
        h = top * (1 - (yc / half) ** 2) + 0.06
        heights.append((yc, h))
        b.box((0, yc, h - 0.05), (width, run + 0.04, 0.1), m["hinoki"])
    for sx in (-1, 1):
        x = sx * (width / 2 + 0.02)
        beam = [Vector((x, -half - 0.1, 0.0))] + [Vector((x, yc, h - 0.12)) for yc, h in heights] + \
               [Vector((x, half + 0.1, 0.0))]
        for p0, p1 in zip(beam, beam[1:]):  # stringers under the deck edge, one per side
            b.rod(p0, p1, 0.1, m["dark_wood"], segments=8)
        pts = [Vector((x, yc, h + 0.85)) for yc, h in heights]
        for p0, p1 in zip(pts, pts[1:]):
            b.rod(p0, p1, 0.035, m["vermilion"], segments=8)
        for yc, h in heights[::3] + [heights[-1]]:
            b.box((x, yc, h + 0.4), (0.09, 0.09, 0.85), m["vermilion"])
            b.sphere((x, yc, h + 0.9), (0.06, 0.06, 0.08), m["bronze"])
        for yc in (-2.2, 0.0, 2.2):  # piers
            h = top * (1 - (yc / half) ** 2)
            b.box((x * 0.8, yc, h / 2), (0.14, 0.14, h), m["dark_wood"])
    b.build(coll, bevel=0.008)


# -- 3 sake barrels ---------------------------------------------------------------------

def sake_barrels(coll, m):
    x0, y = -4.5, -HALF_Y + 0.55
    b = Batch("Gdn_SakeBarrels")
    b.box((x0, y, 0.08), (2.5, 0.8, 0.16), m["dark_wood"])  # low rack
    for i, dx in enumerate((-0.8, 0.0, 0.8)):
        c = Vector((x0 + dx, y, 0.16 + 0.4))
        b.cyl(c, 0.36, 0.36, 0.8, m["straw"], segments=24)
        for dz in (-0.3, 0.0, 0.3):
            b.torus(c + Vector((0, 0, dz)), 0.365, 0.02, m["rope"], segments=24, ring=6)
        b.box(c + Vector((0, -0.36, 0.02)), (0.3, 0.01, 0.34), m["ink"] if i != 1 else m["vermilion"])
    for dx in (-0.4, 0.4):  # second row on top
        c = Vector((x0 + dx, y, 0.96 + 0.36))
        b.cyl(c, 0.34, 0.34, 0.72, m["straw"], segments=24)
        for dz in (-0.25, 0.25):
            b.torus(c + Vector((0, 0, dz)), 0.345, 0.02, m["rope"], segments=24, ring=6)
        b.box(c + Vector((0, -0.34, 0.02)), (0.28, 0.01, 0.3), m["ink"])
    b.build(coll)


# -- 4 stone lantern --------------------------------------------------------------------

def stone_lantern(coll, m):
    x, y = -9.4, -4.8
    b = Batch("Gdn_StoneLantern")
    b.cyl((x, y, 0.1), 0.45, 0.5, 0.2, m["stone"], segments=6, smooth=False)
    b.cyl((x, y, 0.75), 0.13, 0.16, 1.1, m["stone"], segments=12)
    b.cyl((x, y, 1.36), 0.42, 0.3, 0.12, m["stone"], segments=6, smooth=False)
    b.cyl((x, y, 1.62), 0.26, 0.26, 0.4, m["stone"], segments=6, smooth=False)  # fire box
    for i in range(3):
        a = PI / 6 + i * 2 * PI / 3
        b.box((x + math.cos(a) * 0.22, y + math.sin(a) * 0.22, 1.63), (0.12, 0.12, 0.2), m["flame"],
              rot=(0, 0, a))
    b.cyl((x, y, 1.92), 0.62, 0.12, 0.26, m["stone"], segments=6, smooth=False)  # roof
    b.sphere((x, y, 2.12), (0.1, 0.1, 0.14), m["stone"], segments=10)
    b.build(coll)
    point_light(coll, "Gdn_LanternLight", (x, y, 1.62), 15, (1.0, 0.7, 0.35), radius=0.1)


# -- 5 bamboo water spout ------------------------------------------------------------------

def water_spout(coll, m):
    x, y = -9.7, -0.6
    b = Batch("Gdn_WaterSpout")
    b.cyl((x, y, 0.3), 0.42, 0.38, 0.6, m["stone"], segments=20)  # basin
    b.cyl((x, y, 0.58), 0.3, 0.3, 0.06, m["water"], segments=20)
    b.rod((x - 0.1, y - 0.9, 0), (x - 0.1, y - 0.9, 1.0), 0.06, m["bamboo"])  # feed post
    b.rod((x - 0.1, y - 0.9, 0.95), (x, y - 0.25, 0.8), 0.04, m["bamboo"])  # spout
    # shishi-odoshi: a rocking bamboo arm on a frame beside the basin
    for dy in (0.62, 0.9):
        b.rod((x + 0.1, y + dy, 0), (x + 0.1, y + dy, 0.55), 0.035, m["bamboo"])
    b.rod((x + 0.1, y + 0.62, 0.5), (x + 0.1, y + 0.9, 0.5), 0.02, m["dark_wood"])
    b.rod((x - 0.35, y + 0.76, 0.35), (x + 0.6, y + 0.76, 0.68), 0.06, m["bamboo"])
    b.sphere((x + 0.6, y + 0.76, 0.1), (0.14, 0.14, 0.1), m["rock"], segments=10)
    # ladle across the basin, stones in front
    b.rod((x - 0.3, y - 0.05, 0.63), (x + 0.3, y + 0.05, 0.63), 0.012, m["bamboo"], segments=6)
    b.cyl((x + 0.3, y + 0.05, 0.66), 0.05, 0.05, 0.07, m["bamboo"], segments=10)
    for dx, dy, s in ((0.7, -0.3, 0.22), (0.75, 0.25, 0.16), (0.55, 0.5, 0.12)):
        b.sphere((x + dx, y + dy, 0.06), (s, s * 0.8, s * 0.5), m["rock"], segments=8)
    b.build(coll)


# -- 6 cherry tree -----------------------------------------------------------------------

def cherry_tree(coll, m):
    x, y = -9.3, 3.9
    b = Batch("Gdn_CherryTree")
    base = Vector((x, y, 0))
    fork = base + Vector((0.2, 0, 1.6))
    b.rod(base, fork, 0.2, m["bark"], segments=10)
    tips = []
    for i in range(5):
        a = i * 2 * PI / 5 + 0.3
        mid = fork + Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, 0.9))
        tip = mid + Vector((math.cos(a) * 0.8, math.sin(a) * 0.8, rng.uniform(0.3, 0.8)))
        tip.x = max(tip.x, -HALF_X + 0.8)  # stay inside the wall
        b.rod(fork, mid, 0.11, m["bark"], segments=8)
        b.rod(mid, tip, 0.06, m["bark"], segments=6)
        tips += [mid, tip]
    for p in tips:
        for _ in range(11):
            c = p + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(-0.3, 0.6)))
            c.x = max(c.x, -HALF_X + 0.7)
            s = rng.uniform(0.22, 0.42)
            b.sphere(c, (s, s, s * 0.8), m["blossom"] if rng.random() < 0.6 else m["blossom_pale"], segments=10)
    b.build(coll)

    b = Batch("Gdn_Petals")
    for _ in range(140):
        a, r = rng.uniform(0, 2 * PI), rng.uniform(0.3, 2.8)
        px, py = x + math.cos(a) * r, y + math.sin(a) * r
        if px < -HALF_X + 0.1:
            continue
        b.cyl((px, py, 0.01), 0.03, 0.03, 0.004, m["blossom_pale"], segments=5, smooth=False)
    b.build(coll, nocollide=True)


# -- 7 taiko drum -------------------------------------------------------------------------

def taiko_drum(coll, m):
    x, y = -9.2, 8.3
    c = Vector((x, y, 1.15))
    b = Batch("Gdn_TaikoDrum")
    # barrel lying on its side, skins facing east and west
    b.cyl(c, 0.62, 0.62, 0.9, m["lacquer"], rot=(0, PI / 2, 0), segments=32)
    b.cyl(c, 0.7, 0.7, 0.5, m["lacquer"], rot=(0, PI / 2, 0), segments=32)  # bulge
    for sx in (-1, 1):
        b.cyl(c + Vector((sx * 0.46, 0, 0)), 0.6, 0.6, 0.02, m["drum_skin"], rot=(0, PI / 2, 0), segments=32)
        b.torus(c + Vector((sx * 0.45, 0, 0)), 0.61, 0.025, m["black"], rot=(0, PI / 2, 0), segments=32)
        b.sphere(c + Vector((sx * 0.475, 0, 0)), (0.005, 0.22, 0.22), m["ink"], segments=12)  # mon
    # stand: two A-frames
    for dy in (-0.45, 0.45):
        for sx in (-1, 1):
            b.rod((x + sx * 0.55, y + dy, 0), (x + sx * 0.2, y + dy, 1.0), 0.05, m["dark_wood"])
        b.box((x, y + dy, 0.55), (1.0, 0.08, 0.08), m["dark_wood"])
    # two sticks resting on the stand
    b.rod((x + 0.55, y - 0.2, 0.62), (x + 0.2, y + 0.3, 0.6), 0.025, m["hinoki"], segments=6)
    b.rod((x + 0.6, y - 0.1, 0.6), (x + 0.3, y + 0.4, 0.62), 0.025, m["hinoki"], segments=6)
    b.build(coll, bevel=0.005)


# -- 8 tea house --------------------------------------------------------------------------

def tea_house(coll, m):
    cx, cy = -3.2, 8.4
    w, d, floor = 4.2, 2.6, 0.45
    b = Batch("Gdn_TeaHouse")
    b.box((cx, cy, floor / 2), (w, d, floor), m["stone"])  # plinth
    b.box((cx, cy, floor + 0.02), (w - 0.1, d - 0.1, 0.04), m["hinoki"])
    b.box((cx, cy + 0.2, floor + 0.05), (w - 0.6, d - 1.1, 0.03), m["tatami"])
    b.box((cx, cy - d / 2 - 0.25, 0.22), (1.2, 0.45, 0.2), m["stone"])  # step stone
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((cx + sx * (w / 2 - 0.1), cy + sy * (d / 2 - 0.1), floor + 1.25), (0.14, 0.14, 2.5),
                  m["dark_wood"])
    # shoji screens on the back and sides; the front is open onto the veranda
    b.box((cx, cy + d / 2 - 0.1, floor + 1.2), (w - 0.3, 0.05, 2.3), m["paper"])
    for sx in (-1, 1):
        b.box((cx + sx * (w / 2 - 0.1), cy + 0.25, floor + 1.2), (0.05, d - 0.8, 2.3), m["paper"])
    for i in range(7):  # lattice
        b.box((cx - w / 2 + 0.2 + i * (w - 0.4) / 6, cy + d / 2 - 0.13, floor + 1.2), (0.03, 0.02, 2.3),
              m["dark_wood"])
    for k in range(4):
        b.box((cx, cy + d / 2 - 0.13, floor + 0.3 + k * 0.6), (w - 0.3, 0.02, 0.03), m["dark_wood"])
    # hipped roof, deep eaves
    top = floor + 2.5
    b.box((cx, cy, top + 0.05), (w + 1.2, d + 1.2, 0.1), m["tile"])
    b.box((cx, cy, top + 0.35), (w + 0.4, d + 0.4, 0.5), m["tile"], rot=(0, 0, 0))
    b.box((cx, cy, top + 0.7), (w - 0.6, 0.3, 0.25), m["tile"])  # ridge
    # iron kettle on a brazier at the veranda
    k = Vector((cx + 0.9, cy - 0.5, floor + 0.05))
    b.cyl(k + Vector((0, 0, 0.12)), 0.18, 0.2, 0.24, m["bronze"], segments=16)
    b.sphere(k + Vector((0, 0, 0.36)), (0.16, 0.16, 0.13), m["black"], segments=14)
    b.rod(k + Vector((-0.12, 0, 0.45)), k + Vector((0.12, 0, 0.45)), 0.01, m["black"], segments=6)
    b.build(coll, bevel=0.008)
    point_light(coll, "Gdn_TeaHouseLamp", (cx, cy + 0.3, floor + 1.9), 40, (1.0, 0.78, 0.5), radius=0.2)


# -- 9 zen rock garden ------------------------------------------------------------------

def rock_garden(coll, m):
    cx, cy = 3.6, 8.2
    w, d = 4.6, 2.6
    b = Batch("Gdn_RockGarden")
    b.box((cx, cy, 0.03), (w, d, 0.06), m["raked"])
    for sx in (-1, 1):  # low stone kerb
        b.box((cx + sx * (w / 2 + 0.08), cy, 0.08), (0.16, d + 0.32, 0.16), m["stone"])
    for sy in (-1, 1):
        b.box((cx, cy + sy * (d / 2 + 0.08), 0.08), (w, 0.16, 0.16), m["stone"])
    for k in range(12):  # rake lines
        b.box((cx, cy - d / 2 + 0.12 + k * (d - 0.24) / 11, 0.062), (w - 0.1, 0.025, 0.006), m["gravel"])
    for dx, dy, s, h in ((-1.3, 0.2, 0.55, 0.7), (-0.8, -0.4, 0.3, 0.35), (0.9, 0.3, 0.42, 0.5)):
        b.sphere((cx + dx, cy + dy, h * 0.4), (s, s * 0.8, h), m["rock"], rot=(0.1, 0.2, rng.uniform(0, PI)),
                 segments=9)
        for r in (s + 0.2, s + 0.35):  # raked rings round each rock
            b.torus((cx + dx, cy + dy, 0.062), r, 0.012, m["gravel"], segments=32, ring=4)
    b.build(coll)


# -- 10 bonsai ---------------------------------------------------------------------------

def bonsai(coll, m):
    x, y = 9.3, 8.3
    b = Batch("Gdn_Bonsai")
    b.box((x, y, 0.45), (0.8, 0.8, 0.9), m["stone"])  # plinth
    b.box((x, y, 0.98), (0.7, 0.45, 0.16), m["cobalt"])  # glazed pot
    b.box((x, y, 1.07), (0.64, 0.4, 0.02), m["moss"])
    trunk = [Vector((x, y, 1.07)), Vector((x + 0.12, y, 1.3)), Vector((x - 0.08, y + 0.05, 1.5)),
             Vector((x + 0.1, y - 0.03, 1.68))]
    for p0, p1 in zip(trunk, trunk[1:]):
        b.rod(p0, p1, 0.045, m["bark"], segments=8)
    for p, s in ((Vector((x - 0.3, y, 1.45)), 0.22), (Vector((x + 0.3, y + 0.05, 1.6)), 0.2),
                 (Vector((x + 0.08, y - 0.03, 1.8)), 0.24)):
        b.rod(trunk[2], p, 0.02, m["bark"], segments=6)
        b.sphere(p, (s, s * 0.8, s * 0.45), m["pine"], segments=10)
    b.build(coll, bevel=0.005)


# -- 11 carp streamers -----------------------------------------------------------------------

def carp_streamers(coll, m):
    x, y = 9.7, 4.3
    top = 6.2
    b = Batch("Gdn_CarpStreamers")
    b.cyl((x, y, 0.2), 0.3, 0.3, 0.4, m["stone"], segments=12)
    b.rod((x, y, 0), (x, y, top), 0.06, m["dark_wood"])
    b.sphere((x, y, top + 0.1), (0.1, 0.1, 0.1), m["bronze"], segments=10)
    for i, (z, mat, length) in enumerate(((top - 0.6, m["carp_black"], 2.2), (top - 1.5, m["carp_red"], 1.8),
                                          (top - 2.3, m["carp_blue"], 1.5))):
        # the fish stream west, into the garden, dipping as they go
        head = Vector((x - 0.1, y, z))
        tail = head + Vector((-length, 0.15 * (i - 1), -0.35))
        mid = (head + tail) / 2
        rot = (tail - head).to_track_quat('Z', 'Y').to_matrix()
        b.cyl(mid, 0.26, 0.1, (tail - head).length, mat, rot=rot, segments=14)
        b.torus(head, 0.26, 0.025, m["black"], rot=rot, segments=16, ring=6)
        b.sphere(head + (tail - head).normalized() * 0.25 + Vector((0, 0.2, 0.08)), (0.07, 0.03, 0.07),
                 m["porcelain"], segments=8)  # eye
    b.build(coll, nocollide=False)


# -- 12 porcelain urn --------------------------------------------------------------------------

def porcelain_urn(coll, m):
    x, y = 9.6, 0.2
    b = Batch("Gdn_Urn")
    b.cyl((x, y, 0.08), 0.42, 0.42, 0.16, m["dark_wood"], segments=8, smooth=False)  # stand
    b.cyl((x, y, 0.25), 0.22, 0.3, 0.18, m["porcelain"], segments=28)
    b.sphere((x, y, 0.7), (0.48, 0.48, 0.52), m["porcelain"], segments=28)
    b.cyl((x, y, 1.22), 0.26, 0.22, 0.22, m["porcelain"], segments=28)
    b.torus((x, y, 1.33), 0.26, 0.03, m["cobalt"], segments=28, ring=6)
    for z, r in ((0.45, 0.43), (0.7, 0.485), (0.95, 0.42)):  # painted bands
        b.torus((x, y, z), r, 0.015, m["cobalt"], segments=40, ring=4)
    for i in range(6):  # motifs
        a = i * PI / 3
        b.sphere((x + math.cos(a) * 0.47, y + math.sin(a) * 0.47, 0.72), (0.03, 0.09, 0.09), m["cobalt"],
                 rot=(0, 0, a), segments=8)
    b.build(coll)


# -- 13 well -----------------------------------------------------------------------------

def well(coll, m):
    x, y = 9.3, -4.1
    b = Batch("Gdn_Well")
    b.cyl((x, y, 0.4), 0.7, 0.7, 0.8, m["stone"], segments=24)
    b.cyl((x, y, 0.79), 0.55, 0.55, 0.04, m["water"], segments=24)
    b.torus((x, y, 0.8), 0.66, 0.06, m["hinoki"], segments=24, ring=6)
    for dy in (-0.62, 0.62):
        b.box((x, y + dy, 1.35), (0.1, 0.1, 1.9), m["dark_wood"])
    b.box((x, y, 2.3), (0.12, 1.5, 0.1), m["dark_wood"])
    for side in (-1, 1):  # little gable
        b.box((x + side * 0.28, y, 2.5), (0.7, 1.7, 0.05), m["tile"], rot=(0, side * 0.6, 0))
    b.cyl((x, y, 2.18), 0.09, 0.09, 0.12, m["dark_wood"], rot=(PI / 2, 0, 0), segments=12)  # pulley
    b.rod((x, y - 0.06, 2.12), (x, y - 0.06, 1.0), 0.006, m["rope"], segments=4)
    b.cyl((x + 0.35, y + 0.5, 0.92), 0.13, 0.11, 0.22, m["hinoki"], segments=12)  # bucket on the rim
    b.build(coll, bevel=0.006)


# -- 14 red umbrella and bench -----------------------------------------------------------------

def umbrella_bench(coll, m):
    x, y = 5.0, -8.9
    b = Batch("Gdn_UmbrellaBench")
    b.box((x, y, 0.42), (1.9, 0.75, 0.08), m["dark_wood"])
    b.box((x, y, 0.47), (1.85, 0.7, 0.02), m["felt"])
    for sx in (-0.8, 0.8):
        b.box((x + sx, y, 0.2), (0.1, 0.6, 0.4), m["dark_wood"])
    pole_top = Vector((x + 0.9, y + 0.1, 2.7))
    b.rod((x + 0.9, y + 0.1, 0), pole_top, 0.03, m["bamboo"])
    b.cyl(pole_top + Vector((0, 0, -0.25)), 1.6, 0.05, 0.5, m["umbrella"], segments=24, smooth=False)
    for i in range(24):  # ribs
        a = i * 2 * PI / 24
        b.rod(pole_top + Vector((0, 0, -0.35)), pole_top + Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, -0.4)),
              0.006, m["bamboo"], segments=4)
    b.build(coll, bevel=0.005)


# -- 15 moon gate -------------------------------------------------------------------------

def moon_gate(coll, m):
    """The way on: a round, closed door in the south wall, framed in stone.
    Round where the entry gate is square and roofed."""
    x, y, r = 8.6, -HALF_Y, 1.15
    c = Vector((x, y + 0.02, r + 0.15))
    b = Batch("Gdn_MoonGate")
    b.torus(c + Vector((0, 0.2, 0)), r + 0.12, 0.14, m["stone"], rot=(PI / 2, 0, 0), segments=48, ring=10)
    b.cyl(c + Vector((0, 0.2, 0)), r, r, 0.06, m["vermilion"], rot=(PI / 2, 0, 0), segments=48)
    b.box(c + Vector((0, 0.24, 0)), (0.03, 0.02, 2 * r - 0.1), m["black"])  # seam between the leaves
    for sx in (-1, 1):
        b.torus(c + Vector((sx * 0.18, 0.26, 0)), 0.07, 0.012, m["bronze"], rot=(PI / 2, 0, 0), segments=16, ring=6)
    b.box((x, y + 0.35, 0.03), (2.0, 0.5, 0.06), m["stone"])  # threshold
    b.build(coll, bevel=0.005)


# -- palace --------------------------------------------------------------------------

def lighting(scene):
    coll = geometry.ensure_collection(scene, "Gdn_Lighting")
    blendfile.sun(coll, "Gdn_Sun", 5.0, elevation=32, azimuth=235, color=(1.0, 0.86, 0.68), angle=2.0)
    blendfile.sky(scene, SKY, 0.6)


def main():
    blendfile.clear_scene()
    scene = bpy.context.scene
    scene.name = "Garden"
    coll = geometry.ensure_collection(scene, COLLECTION)
    m = materials()
    enclosure(coll, m)
    paths(coll, m)
    for build in (entry_gate, pond_and_bridge, sake_barrels, stone_lantern, water_spout, cherry_tree,
                  taiko_drum, tea_house, rock_garden, bonsai, carp_streamers, porcelain_urn, well,
                  umbrella_bench, moon_gate):
        build(coll, m)
    lighting(scene)
    # Export settings: open air (no interior culling), a sky for the web player
    scene["loci_export"] = {"exposure": 0.0, "background": list(SKY), "fog": [30.0, 90.0]}
    root = character.ensure_player(bpy.context, location=SPAWN)
    root.rotation_euler = Euler((0, 0, 0))
    scene.cursor.location = SPAWN
    for obj in scene.objects:
        obj.select_set(False)
    bpy.context.view_layer.objects.active = root
    blendfile.embed_loader()
    blendfile.frame_views(location=(0, 0, 0), distance=38.0)
    bpy.ops.wm.save_as_mainfile(filepath=OUTPUT, compress=True)
    print(f"Saved {OUTPUT}")


main()
