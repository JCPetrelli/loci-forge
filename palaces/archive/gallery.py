"""Up the stairs: the gallery with its shelves, telescope, globe, armchair,
and the arched door onward."""
import math

from mathutils import Euler, Vector

from common import GALLERY_Y, GALLERY_Z, NAVY, OXBLOOD, PI, WARM
from ground import globe_ball, ring
from loci_build import Batch, place, point_light
from parts import candle, closed_book, shelf_of_books


def baluster(b, m, p, h=0.88):
    b.lathe(p, [(0.022, 0), (0.022, 0.08), (0.014, 0.1), (0.027, 0.24), (0.026, 0.3), (0.012, 0.46), (0.018, 0.52), (0.012, 0.56), (0.02, h - 0.1), (0.022, h)],
            m["wood"], segments=10, cap=False)


def structure(coll, m):
    y0, y1 = GALLERY_Y
    ym, length = (y0 + y1) / 2, y1 - y0
    Z = GALLERY_Z
    b = Batch("Arc_Gallery")
    n = 18
    for i in range(n):  # floorboards along the gallery
        b.box((6.3 + 2.7 * (i + 0.5) / n, ym, Z - 0.02), (2.7 / n - 0.004, length, 0.04), m["wood"])
    b.box((7.65, ym, Z - 0.1), (2.7, length, 0.12), m["dark"])
    for x, w, z, h in ((6.35, 0.16, Z - 0.17, 0.3), (6.3, 0.1, Z - 0.05, 0.06), (6.32, 0.12, Z - 0.34, 0.05)):  # moulded fascia
        b.box((x, ym, z), (w, length, h), m["wood"])
    b.box((7.65, y0 + 0.04, Z - 0.17), (2.7, 0.12, 0.3), m["wood"])
    for y in (-2.1, 1.1, 4.3):  # turned posts with brackets
        b.lathe((6.45, y, 0), [(0.13, 0), (0.13, 0.3), (0.09, 0.36), (0.1, 0.5), (0.075, 1.6), (0.07, 2.7), (0.1, 2.76), (0.08, 2.82), (0.13, 2.95), (0.13, Z - 0.3)], m["wood"],
                segments=24)
        for s in (-1, 1):
            b.tube([(6.45, y + s * 0.08, 2.75), (6.45, y + s * 0.22, 3.0), (6.45, y + s * 0.5, Z - 0.34)], [0.035, 0.04, 0.035], m["wood"], segments=8)
    y = y0 + 0.5
    while y < y1:
        b.box((7.7, y, Z - 0.24), (2.5, 0.12, 0.18), m["dark"])
        y += 1.0
    # railing along the open edge, and beside the stairs
    top = Z + 1.0
    b.box((6.36, ym, top), (0.1, length, 0.05), m["cherry"])
    b.box((6.36, ym, top - 0.04), (0.06, length, 0.04), m["cherry"])
    b.box((6.36, ym, Z + 0.06), (0.07, length, 0.06), m["wood"])
    y = y0 + 0.17
    while y < y1:
        baluster(b, m, (6.36, y, Z + 0.09))
        y += 0.165
    b.box((6.78, y0 + 0.04, top), (0.94, 0.1, 0.05), m["cherry"])
    b.box((6.78, y0 + 0.04, Z + 0.06), (0.94, 0.07, 0.06), m["wood"])
    for i in range(5):
        baluster(b, m, (6.5 + i * 0.16, y0 + 0.04, Z + 0.09))
    for x, y in ((6.36, y0 + 0.04), (7.23, y0 + 0.04)):  # newel posts
        b.box((x, y, Z + 0.52), (0.12, 0.12, 1.1), m["cherry"])
        b.sphere((x, y, Z + 1.13), (0.07, 0.07, 0.07), m["cherry"], segments=18)
    b.build(coll, bevel=0.005)

    # stairs up from the front, along the right wall
    steps, rise, run = 20, Z / 20, 0.28
    s0 = y0 - steps * run
    b = Batch("Arc_Stairs")
    for i in range(steps):
        h, y = rise * (i + 1), s0 + run * (i + 0.5)
        b.box((8.1, y, h - 0.02), (1.8, run + 0.05, 0.045), m["cherry"])  # tread with nosing
        b.box((8.1, y - run / 2 + 0.03, h - rise / 2 - 0.02), (1.72, 0.03, rise - 0.03), m["dark"])
        b.box((8.13, y, (h - 0.04) / 2), (1.72, run - 0.002, h - 0.045), m["dark"])
        b.box((8.1, y - 0.01, h + 0.006), (0.9, run + 0.035, 0.012), m["rug"])  # runner
        b.box((8.1, y - run / 2 - 0.022, h - rise / 2 + 0.01), (0.9, 0.012, rise), m["rug"])
        b.rod((7.6, y + run / 2 - 0.02, h + 0.02), (8.6, y + run / 2 - 0.02, h + 0.02), 0.009, m["brass"], segments=8)
        if i:
            baluster(b, m, (7.25, y - 0.06, h), 0.9)
            baluster(b, m, (7.25, y + 0.08, h), 0.94 + 0.04)
    a, c = Vector((7.25, s0 + run * 0.6, rise + 0.98)), Vector((7.25, y0, Z + 1.0))
    b.tube([a - Vector((0, 0.15, 0.02)), a, c], [0.042, 0.042, 0.042], m["cherry"], segments=12)
    b.box((7.25, s0 + run * 0.3, 0.6), (0.15, 0.15, 1.2), m["cherry"])
    b.lathe((7.25, s0 + run * 0.3, 1.2), [(0.1, 0), (0.1, 0.03), (0.05, 0.05), (0.08, 0.13), (0.06, 0.2), (0.002, 0.23)], m["cherry"], segments=20)
    b.build(coll, bevel=0.005)


def shelves(coll, m):
    z0 = GALLERY_Z
    b = Batch("Arc_GalleryShelves")
    books = Batch("Arc_GalleryBooks")
    for ya, yb in ((-1.6, 0.7), (0.9, 3.2)):  # the third bay is the onward door
        ym, w = (ya + yb) / 2, yb - ya
        b.box((8.98, ym, z0 + 1.35), (0.03, w, 2.7), m["dark"])
        for side in (ya, yb):
            b.box((8.78, side, z0 + 1.35), (0.42, 0.06, 2.7), m["wood"])
            b.box((8.565, side, z0 + 1.35), (0.03, 0.11, 2.6), m["wood"])
        for k in range(6):
            b.box((8.78, ym, z0 + 0.09 + k * 0.5), (0.42, w, 0.035), m["wood"])
        b.box((8.76, ym, z0 + 2.78), (0.52, w + 0.2, 0.08), m["wood"])
        b.box((8.77, ym, z0 + 2.71), (0.48, w + 0.12, 0.08), m["wood"])
        b.box((8.78, ym, z0 + 0.04), (0.44, w, 0.08), m["dark"])
        for k in range(5):
            shelf_of_books(books, m, ya + 0.05, yb - 0.05, z0 + 0.11 + k * 0.5, 0.45, 8.72, 'y', -PI / 2, detail=True)
    b.build(coll, bevel=0.005)
    books.build(coll)


def telescope(coll, m):
    """A brass refractor on a wooden tripod, aimed at the hole in the roof."""
    base = Vector((7.0, 0.3, GALLERY_Z))
    head = base + Vector((0, 0, 1.28))
    aim = (Vector((0.2, 2.35, 9.2)) - head).normalized()
    b = Batch("Arc_Telescope")
    for dx, dy in ring(3, 1.0, 0.3):
        foot, knee = base + Vector((dx * 0.52, dy * 0.52, 0)), base + Vector((dx * 0.07, dy * 0.07, 1.12))
        side = Vector((-dy, dx, 0)) * 0.025
        for s in (-1, 1):  # split legs with brass fittings
            b.rod(foot.lerp(knee, 0.4) + side * s, knee + side * s, 0.013, m["cherry"], segments=8)
        b.rod(foot, foot.lerp(knee, 0.55), 0.016, m["cherry"], segments=10, top=0.018)
        for t in (0.42, 0.54):
            b.sphere(foot.lerp(knee, t), (0.034, 0.034, 0.02), m["brass"], segments=12)
        b.rod(foot, foot + (knee - foot) * 0.05, 0.007, m["brass"], segments=8, top=0.019)
        b.rod(base + Vector((dx * 0.06, dy * 0.06, 0.55)), foot.lerp(knee, 0.5), 0.006, m["brass"], segments=6)
    b.lathe(base + Vector((0, 0, 1.08)), [(0.1, 0), (0.11, 0.02), (0.1, 0.05), (0.045, 0.07), (0.04, 0.13), (0.055, 0.15), (0.03, 0.2)], m["brass"], segments=24)
    look = aim.to_track_quat('Z', 'Y').to_matrix()

    def tube(z0, z1, r, mat, **o):
        b.lathe(head, [(r, z0), (r, z1)], mat, rot=look, segments=32, **o)
    tube(-0.42, 0.55, 0.062, m["seat_dark"])  # leather-wrapped barrel
    tube(0.55, 0.95, 0.058, m["brass"])
    tube(0.95, 1.12, 0.075, m["brass"])
    tube(-0.6, -0.42, 0.045, m["brass"])
    tube(-0.76, -0.58, 0.03, m["brass"])
    tube(-0.82, -0.76, 0.038, m["iron"])
    for z, r in ((-0.42, 0.066), (0.0, 0.067), (0.55, 0.066), (0.95, 0.077), (1.12, 0.079), (-0.6, 0.047)):
        b.torus(head + aim * z, r, 0.007, m["brass"], rot=look, segments=32, ring=8)
    b.cyl(head + aim * 1.1, 0.07, 0.07, 0.004, m["lens"], rot=look, segments=28)
    up = look @ Vector((0, 1, 0))
    if up.z < 0:
        up = -up
    b.rod(head + up * 0.1 - aim * 0.4, head + up * 0.1 + aim * 0.05, 0.016, m["brass"], segments=14)  # finder
    for z in (-0.32, -0.05):
        b.rod(head + aim * z, head + up * 0.1 + aim * z, 0.007, m["brass"], segments=6)
    side = aim.cross(up)
    b.rod(head - side * 0.09 - aim * 0.5, head + side * 0.09 - aim * 0.5, 0.007, m["brass"], segments=8)
    for s in (-1, 1):
        b.cyl(head + side * 0.09 * s - aim * 0.5, 0.022, 0.022, 0.014, m["brass"], rot=side.to_track_quat('Z', 'Y').to_matrix(), segments=20)
    b.build(coll)


def globe(coll, m):
    """A large terrestrial globe on a floor stand. No rings except its
    meridian: it must not read as a second armillary sphere."""
    x, y, z = 7.9, 2.8, GALLERY_Z
    c = Vector((x, y, z + 1.0))
    b = Batch("Arc_Globe")
    b.lathe((x, y, z), [(0.1, 0.12), (0.13, 0.16), (0.06, 0.22), (0.045, 0.3), (0.075, 0.38), (0.04, 0.46), (0.05, 0.5), (0.03, 0.54)], m["cherry"], segments=24)
    for dx, dy in ring(3, 1.0, 0.4):
        b.tube([(x + dx * 0.05, y + dy * 0.05, z + 0.2), (x + dx * 0.2, y + dy * 0.2, z + 0.19), (x + dx * 0.33, y + dy * 0.33, z + 0.08), (x + dx * 0.4, y + dy * 0.4, z + 0.03)],
               [0.045, 0.035, 0.028, 0.034], m["cherry"], segments=10)
        b.sphere((x + dx * 0.41, y + dy * 0.41, z + 0.028), (0.034, 0.034, 0.028), m["brass"], segments=12)
    rot = Euler((0, math.radians(23.4), 0.6)).to_matrix()
    globe_ball(b, m, c, 0.42, rot)
    q = rot @ Euler((PI / 2, 0, 0)).to_matrix()
    b.lathe(c, [(0.445, -0.012), (0.475, -0.012), (0.475, 0.012), (0.445, 0.012), (0.445, -0.012)], m["brass"], rot=q, segments=72, cap=False)
    b.rod(c - Vector((0, 0, 0.5)), c - Vector((0, 0, 0.45)), 0.05, m["brass"], segments=16)
    axis = rot @ Vector((0, 0, 1))
    for s in (-1, 1):
        b.sphere(c + axis * 0.475 * s, (0.024, 0.024, 0.024), m["brass"], segments=12)
    b.build(coll)


def nook(coll, m, live):
    z = GALLERY_Z
    place(coll, "Arc_Armchair", "ArmChair_01", (7.5, 5.2, z), yaw=-0.35, height=1.12, tris=12000, tint=(1.5, 0.42, 0.34))
    x, y = 6.8, 5.45
    b = Batch("Arc_SideTable")
    b.lathe((x, y, z), [(0.06, 0.1), (0.05, 0.2), (0.025, 0.28), (0.04, 0.4), (0.022, 0.52), (0.06, 0.57), (0.28, 0.585), (0.295, 0.6), (0.285, 0.615), (0.002, 0.616)],
            m["cherry"], segments=36)
    for dx, dy in ring(3, 1.0, 0.2):
        b.tube([(x + dx * 0.03, y + dy * 0.03, z + 0.17), (x + dx * 0.14, y + dy * 0.14, z + 0.13), (x + dx * 0.23, y + dy * 0.23, z + 0.02)], [0.024, 0.02, 0.022], m["cherry"], segments=8)
    closed_book(b, m, (x + 0.09, y + 0.09, z + 0.637), (0.17, 0.24, 0.04), 0.4, NAVY)
    closed_book(b, m, (x + 0.08, y + 0.1, z + 0.675), (0.15, 0.22, 0.035), 0.75, OXBLOOD)
    candle(b, m, live, coll, (x - 0.1, y - 0.08, z + 0.616), height=0.17, power=22, name="Arc_NookCandle")
    b.build(coll)
    b = Batch("Arc_NookRug")
    b.box((7.45, 5.05, z + 0.006), (1.7, 1.5, 0.01), m["rug_border"])
    b.box((7.45, 5.05, z + 0.01), (1.54, 1.34, 0.01), m["rug"])
    b.build(coll)


def onward_door(coll, m):
    """The way on: painted, narrow and round-topped, with light leaking under
    it, so it never reads as a second entrance door."""
    x, y, z = 9.0, 4.3, GALLERY_Z
    half, spring = 0.55, 2.0
    b = Batch("Arc_OnwardDoor")
    n = 7
    for i in range(n):  # planks cut to the arch
        a, c = -half + 2 * half * i / n + 0.003, -half + 2 * half * (i + 1) / n - 0.003
        za, zc = (spring + math.sqrt(max(0, half * half - q * q)) for q in (a, c))
        b.prism([(a, 0.02), (c, 0.02), (c, zc), (a, za)], 0.05, m["door_green"], center=(x - 0.05, y, z), rot=(PI / 2, 0, PI / 2))
    for dz in (0.4, 1.75):  # strap hinges with split ends
        b.box((x - 0.085, y + 0.05, z + dz), (0.014, 0.9, 0.055), m["iron"])
        for s in (-1, 1):
            b.torus((x - 0.085, y - 0.42, z + dz + s * 0.045), 0.042, 0.011, m["iron"], rot=(0, PI / 2, 0), segments=18, ring=6)
        for k in range(6):
            b.sphere((x - 0.095, y - 0.32 + k * 0.15, z + dz), (0.012, 0.015, 0.015), m["iron"], segments=8)
    b.torus((x - 0.11, y - 0.38, z + 1.02), 0.05, 0.01, m["brass"], rot=(0, PI / 2 - 0.15, 0), segments=24, ring=8)
    b.box((x - 0.082, y - 0.38, z + 1.03), (0.01, 0.07, 0.2), m["brass"])
    for side in (-1, 1):
        for k in range(5):
            b.box((x - 0.1, y + side * (half + 0.12), z + spring * (k + 0.5) / 5), (0.2, 0.24 if k % 2 else 0.3, spring / 5 - 0.008), m["stone"])
    n = 11
    for i in range(n):  # voussoirs
        a = PI * (i + 0.5) / n
        key = i == n // 2
        r = half + 0.13 + 0.03 * key
        b.box((x - 0.1 - 0.03 * key, y + math.cos(a) * r, z + spring + math.sin(a) * r), (0.2 + 0.06 * key, PI * (half + 0.12) / n - 0.006, 0.26 + 0.06 * key), m["stone"],
              rot=(a - PI / 2, 0, 0))
    b.box((x - 0.12, y, z + 0.008), (0.3, half * 2 + 0.5, 0.016), m["stone"])
    b.build(coll, bevel=0.008)
    b = Batch("Arc_DoorGlow")
    b.box((x - 0.075, y, z + 0.022), (0.02, half * 2 - 0.04, 0.012), m["door_glow"])
    b.build(coll, nocollide=True)
    point_light(coll, "Arc_DoorGlow", (x - 0.3, y, z + 0.1), 16, (1.0, 0.78, 0.5), radius=0.3)


def lights(coll, m, live):
    b = Batch("Arc_Sconces")
    for i, (y, z) in enumerate(((-6.6, 2.6), (-3.9, 4.1))):
        b.lathe((8.98, y, z), [(0.09, 0), (0.08, 0.015), (0.03, 0.03), (0.002, 0.04)], m["brass"], rot=(0, -PI / 2, 0), segments=24)
        b.tube([(8.96, y, z), (8.84, y, z - 0.05), (8.72, y, z - 0.03), (8.7, y, z + 0.05)], 0.011, m["brass"], segments=10)
        b.lathe((8.7, y, z + 0.05), [(0.03, 0), (0.07, 0.03), (0.09, 0.09), (0.085, 0.15), (0.11, 0.2)], m["shade"], segments=28, cap=False)
        point_light(coll, f"Arc_Sconce_{i}", (8.68, y, z + 0.17), 70, WARM, radius=0.1)
    b.build(coll, nocollide=True)
    top = GALLERY_Z + 1.025
    for i, y in enumerate((-1.2, 1.9, 4.9)):
        b = Batch(f"Arc_Lantern_{i}")
        p = Vector((6.36, y, top))
        b.lathe(p, [(0.085, 0), (0.085, 0.02), (0.07, 0.03)], m["old_brass"], segments=4, smooth=False, rot=(0, 0, PI / 4))
        for dx, dy in ring(4, 0.075, PI / 4):
            b.rod(p + Vector((dx, dy, 0.02)), p + Vector((dx, dy, 0.24)), 0.005, m["old_brass"], segments=6)
        b.lathe(p + Vector((0, 0, 0.24)), [(0.105, 0), (0.1, 0.012), (0.04, 0.075), (0.03, 0.1), (0.035, 0.11), (0.002, 0.13)], m["old_brass"], segments=4, smooth=False,
                rot=(0, 0, PI / 4))
        b.torus(p + Vector((0, 0, 0.4)), 0.035, 0.005, m["old_brass"], rot=(PI / 2, 0, 0), segments=20, ring=6)
        candle(b, m, live, coll, p + Vector((0, 0, 0.02)), height=0.09, power=46, name=f"Arc_Lantern_{i}")
        b.build(coll, nocollide=True)
    # Broad, soft fills with no fixture: they lift the steps and the gallery
    # floor out of the dark without adding hard shadows.
    point_light(coll, "Arc_StairFill", (7.0, -5.2, 5.6), 150, WARM, radius=1.2)
    point_light(coll, "Arc_GalleryFill", (6.6, 1.4, 7.0), 190, WARM, radius=1.5)


def build(coll, m, live):
    structure(coll, m)
    shelves(coll, m)
    telescope(coll, m)
    globe(coll, m)
    nook(coll, m, live)
    onward_door(coll, m)
    lights(coll, m, live)
