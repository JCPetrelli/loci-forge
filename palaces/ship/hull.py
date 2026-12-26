"""The galleon: planked hull with a breach, ribs, hold, decks, masts, stern."""
import math

from mathutils import Matrix, Vector

from common import BEAM, BOW, BREACH_X, DECK, GANG_X, KEEL_Y, PI, QUARTER, QUARTER_X, STERN, rng
from loci_build import Batch, collider, point_light
from loci_build.batch import smooth

KEEL_Z = -1.3
STAIR = (1.5, 5.6, -1.35, 0.15)  # the hole in the deck over the stairs: x0, x1, y0, y1
LENGTH = STERN - BOW


def rail(t):
    """Height of the hull's top edge, t = 0 at the bow, 1 at the stern."""
    x = BOW + LENGTH * t
    return DECK + 0.95 + 1.5 * max(0, 0.3 - t) ** 1.2 * 2.4 + 1.05 * smooth((x - QUARTER_X + 0.5) / 0.9)


def half(t, z):
    """Half the ship's width at height z."""
    s = min(1.25, max(0.0, (z - KEEL_Z) / (DECK + 0.95 - KEEL_Z)))
    fore = min(1.0, max(0.0, t) / 0.36)
    plan = math.sin(fore * PI / 2) ** 0.62 * (1 - 0.2 * max(0.0, (t - 0.62) / 0.38) ** 1.6)
    belly = min(1.0, s / 0.42) ** 0.5 if s < 0.42 else 1 - 0.13 * ((s - 0.42) / 0.58) ** 1.4
    sharp = 1 - 0.55 * (1 - fore) * (1 - s)
    return BEAM * plan * belly * sharp


def lean(t, z):
    """How far the bow rakes forward with height."""
    return -1.5 * max(0.0, 1 - t / 0.2) ** 1.5 * max(0.0, (z - KEEL_Z) / 5.5) ** 1.5


def point(t, z, side, inset=0.0):
    w = max(0.0, half(t, z) - inset)
    return Vector((BOW + LENGTH * t + lean(t, z) + (inset if t < 0.02 else 0), KEEL_Y + side * w, z))


def breach(z, side):
    """The x range torn out of the planking at height z, or None."""
    if side > 0 and z < 2.75:
        k = math.sqrt(max(0.0, 1 - (max(0, z - 0.6) / 2.2) ** 2))
        return BREACH_X - 1.55 * k, BREACH_X + 1.5 * k
    if side < 0 and 1.2 < z < 2.5:
        k = math.sqrt(max(0.0, 1 - ((z - 1.85) / 0.68) ** 2))
        return -0.6 - 0.95 * k, -0.6 + 0.85 * k
    if side < 0 and 0.7 < z < 1.6:
        k = math.sqrt(max(0.0, 1 - ((z - 1.15) / 0.48) ** 2))
        return -7.2 - 0.6 * k, -7.2 + 0.6 * k
    return None


def board(b, mat, inner, t0, t1, z0, z1, side, gap=0.0, thick=0.085):
    """One plank bent round the hull: outside, inside and the four edges."""
    n = max(1, int((t1 - t0) * LENGTH / 0.5))
    rows = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        a, c = point(t, z0, side, gap), point(t, z1, side, gap)
        rows.append((a, c, point(t, z1, side, thick), point(t, z0, side, thick)))
    pts = [p for row in rows for p in row]
    out, ins, ends, uo, ui = [], [], [], [], []
    ou, ov = b.rng.uniform(0, 7), b.rng.uniform(0, 7)
    for i in range(n):
        k = i * 4
        u0, u1 = ((t0 + (t1 - t0) * q / n) * LENGTH + ou for q in (i, i + 1))
        f = (k, k + 4, k + 5, k + 1)
        g = (k + 3, k + 2, k + 6, k + 7)
        uf, ug = [(u0, ov), (u1, ov), (u1, ov + z1 - z0), (u0, ov + z1 - z0)], [(u0, ov), (u0, ov + z1 - z0), (u1, ov + z1 - z0), (u1, ov)]
        top, low = (k + 1, k + 5, k + 6, k + 2), (k, k + 3, k + 7, k + 4)
        if side > 0:
            f, g, top, low = f[::-1], g[::-1], top[::-1], low[::-1]
            uf, ug = uf[::-1], ug[::-1]
        out.append(f)
        ins.append(g)
        ends += [top, low]
        uo.append(uf)
        ui.append(ug)
    e = n * 4
    caps = [(0, 1, 2, 3), (e + 3, e + 2, e + 1, e)]
    if side > 0:
        caps = [c[::-1] for c in caps]
    identity = Matrix.Identity(4)
    tone = b.rng.uniform(0.72, 1.18)
    b._add(pts, out, identity, mat, True, uo, (tone,) * 3)
    b._add(pts, ins, identity, inner, True, ui, (tone,) * 3)
    b._add(pts, ends + caps, identity, inner, False, None, (tone * 0.9,) * 3)


def planking(coll, m):
    b = Batch("Shp_Planking")
    z = -0.35
    row = 0
    while z < 6.4:
        h = 0.27
        for side in (-1, 1):
            t = 0.004
            runs = [(0.004, 1.0)]
            cut = breach(z + h / 2, side)
            if cut:
                a, c = ((x - BOW) / LENGTH for x in cut)
                runs = [(0.004, a + rng.uniform(-0.016, 0.012)), (c + rng.uniform(-0.012, 0.016), 1.0)]
            if side > 0 and DECK - 0.02 < z + h / 2 < DECK + 1.3:  # the gangway through the rail
                runs = [(0.004, (GANG_X - 0.85 - BOW) / LENGTH), ((GANG_X + 0.85 - BOW) / LENGTH, 1.0)]
            for lo, hi in runs:
                t = lo
                while t < hi - 0.004:
                    step = min(rng.uniform(2.2, 4.0) / LENGTH, hi - t)
                    if hi - t - step < 0.03:
                        step = hi - t
                    t1 = t + step
                    mid = t + step / 2
                    top = rail(mid)
                    if z + h * 0.55 < top:
                        lost = z > 1.4 and rng.random() < (0.07 if z < DECK else 0.13)
                        if not lost:
                            mat = "hull"
                            if DECK - 0.45 < z < DECK - 0.15:
                                mat = "paint_red"
                            elif z > DECK + 0.6:
                                mat = "paint_blue"
                            board(b, m[mat], m["inner"], t + 0.0007, t1 - 0.0007, z + 0.006, min(z + h - 0.006, top + 0.02), side, gap=rng.uniform(-0.012, 0.012))
                    t = t1
        z += h
        row += 1
    b.build(coll, recalc=False)

    b = Batch("Shp_Wales")  # rubbing strakes and the rail
    for side in (-1, 1):
        for z0, th, mat in ((DECK - 0.55, 0.09, "frame"), (DECK + 0.42, 0.08, "frame")):
            for a, c in (((0.01, 0.985),) if side < 0 or z0 < DECK else ((0.01, (GANG_X - 0.9 - BOW) / LENGTH), ((GANG_X + 0.9 - BOW) / LENGTH, 0.985))):
                b.tube([point(a + (c - a) * i / 44, z0 + 1.0 * max(0, 0.3 - (a + (c - a) * i / 44)), side, -0.03) for i in range(45)], th, m[mat], segments=6)
        spans = ((0.01, 1.0),) if side < 0 else ((0.01, (GANG_X - 0.9 - BOW) / LENGTH), ((GANG_X + 0.9 - BOW) / LENGTH, 1.0))
        for a, c in spans:
            b.tube([point(a + (c - a) * i / 44, rail(a + (c - a) * i / 44) + 0.03, side, 0.03) for i in range(45)], 0.075, m["frame"], segments=7)
    stem = [point(0, z, 0) + Vector((-0.08, 0, 0)) for z in (-0.6, 0.3, 1.2, 2.2, 3.2, 4.2, 5.2, 5.7)]
    b.tube(stem, 0.19, m["frame"], segments=8)
    b.build(coll)

    b = Batch("Shp_Ribs")
    x = BOW + 1.6
    while x < STERN - 0.3:
        t = (x - BOW) / LENGTH
        for side in (-1, 1):
            cut = breach(1.4, side)
            z0 = 2.35 if cut and cut[0] - 0.25 < x < cut[1] + 0.25 and side > 0 else -0.2
            top = DECK - 0.1
            pts = [point(t, z0 + (top - z0) * k / 8, side, 0.17) for k in range(9)]
            b.tube(pts, 0.105, m["frame"], segments=6)
        x += 1.12
    b.build(coll)


def decks(coll, m):
    b = Batch("Shp_Deck")
    x_stair0, x_stair1, y_stair0, y_stair1 = STAIR

    def width(x, z):
        return half((x - BOW) / LENGTH, z) - 0.12

    def plank_rows(x0, x1, z, holes):
        pitch = 0.27
        y = KEEL_Y - BEAM
        while y < KEEL_Y + BEAM:
            c = y + pitch / 2
            x = x0
            while x < x1 - 0.05:
                end = min(x + rng.uniform(1.8, 3.6), x1)
                if x1 - end < 0.5:
                    end = x1
                a, e = x, end
                x = end
                if a < x_stair1 and e > x_stair0 and y_stair0 < c < y_stair1 and z == DECK:
                    pieces = [(a, min(e, x_stair0)), (max(a, x_stair1), e)]
                else:
                    pieces = [(a, e)]
                for p, q in pieces:
                    # trim to the hull
                    while q - p > 0.1 and abs(c - KEEL_Y) + pitch / 2 > width(p, z):
                        p += 0.1
                    while q - p > 0.1 and abs(c - KEEL_Y) + pitch / 2 > width(q, z):
                        q -= 0.1
                    if q - p < 0.3:
                        continue
                    if any(h0 < (p + q) / 2 < h1 and abs(c - hy) < pitch / 2 for h0, h1, hy in holes):
                        continue
                    b.box(((p + q) / 2, c, z - 0.04 + rng.uniform(-0.006, 0.006)), (q - p - 0.012, pitch - 0.014, 0.08), m["deck"], rot=(rng.uniform(-0.01, 0.01), 0, 0))
            y += pitch
    plank_rows(BOW + 0.7, QUARTER_X - 0.02, DECK, [(-9, -5, 3.0), (-4.5, -1.2, -0.8), (-3.5, 0.8, 2.9), (-7.5, -5.5, -0.1), (0.2, 3, 3.75)])
    plank_rows(QUARTER_X, STERN - 0.05, QUARTER, [(8, 11, -1.4)])
    b.build(coll, bevel=0.006)

    b = Batch("Shp_Beams")
    x = BOW + 2.2
    while x < QUARTER_X:
        w = width(x, DECK - 0.2)
        cuts = x_stair0 - 0.2 < x < x_stair1 + 0.1
        if cuts:
            b.box((x, (KEEL_Y - w + y_stair0) / 2, DECK - 0.19), (0.18, y_stair0 - KEEL_Y + w, 0.2), m["frame"])
            b.box((x, (KEEL_Y + w + y_stair1) / 2, DECK - 0.19), (0.18, KEEL_Y + w - y_stair1, 0.2), m["frame"])
        else:
            b.box((x, KEEL_Y, DECK - 0.19), (0.18, 2 * w, 0.2), m["frame"])
        x += 1.12
    for y in (y_stair0 - 0.05, y_stair1 + 0.05):
        b.box(((x_stair0 + x_stair1) / 2, y, DECK - 0.15), (x_stair1 - x_stair0 + 0.2, 0.1, 0.3), m["frame"])
    b.box((x_stair0 - 0.05, (y_stair0 + y_stair1) / 2, DECK - 0.15), (0.1, y_stair1 - y_stair0 + 0.2, 0.3), m["frame"])
    for x in (-4.6, 5.9):  # pillars down the middle of the hold
        b.lathe((x, KEEL_Y + 0.55, -0.1), [(0.15, 0), (0.15, 0.3), (0.1, 0.4), (0.1, 2.6), (0.15, 2.75), (0.15, 3.1)], m["frame"], segments=14)
    # the end of the hold: a bulkhead with a shut door
    w = width(6.6, 1.5)
    for i in range(int(2 * w / 0.3)):
        b.box((6.6, KEEL_Y - w + (i + 0.5) * 0.3, 1.45), (0.09, 0.29, 3.3), m["inner"])
    # quarterdeck front with steps, and the balustrade
    w = width(QUARTER_X, QUARTER)
    b.box((QUARTER_X + 0.03, KEEL_Y, (DECK + QUARTER) / 2 - 0.02), (0.08, 2 * w, QUARTER - DECK - 0.06), m["paint_red"])
    n = 5
    for i in range(n):
        zt = DECK + (QUARTER - DECK) * (i + 1) / n
        b.box((QUARTER_X - (n - i) * 0.27 + 0.135, KEEL_Y, zt - 0.03), (0.3, 1.9, 0.06), m["deck"])
        b.box((QUARTER_X - (n - i) * 0.27 + 0.03, KEEL_Y, zt - 0.12), (0.03, 1.84, 0.16), m["inner"])
    for s in (-1, 1):
        y0, y1 = KEEL_Y + s * 1.02, KEEL_Y + s * (w - 0.05)
        k = int(abs(y1 - y0) / 0.24)
        for i in range(k + 1):
            y = y0 + (y1 - y0) * i / k
            b.lathe((QUARTER_X + 0.12, y, QUARTER), [(0.04, 0), (0.05, 0.08), (0.028, 0.16), (0.055, 0.36), (0.028, 0.56), (0.045, 0.66), (0.04, 0.74)], m["gilt" if i in (0, k) else "frame"], segments=10)
        b.box((QUARTER_X + 0.12, (y0 + y1) / 2, QUARTER + 0.78), (0.13, abs(y1 - y0) + 0.14, 0.08), m["frame"])
    b.build(coll)


def stairs(coll, m):
    """From the hold up to the deck."""
    b = Batch("Shp_Stairs")
    x0, x1, y0, y1 = STAIR
    n = 16
    run = (x1 - x0 - 0.1) / n
    y = (y0 + y1) / 2
    for i in range(n):
        z = DECK * (i + 1) / n
        b.box((x0 + 0.05 + (i + 0.5) * run, y, z - 0.03), (run + 0.05, y1 - y0 - 0.2, 0.055), m["deck"], rot=(0, 0, rng.uniform(-0.01, 0.01)))
        b.box((x0 + 0.05 + i * run + 0.03, y, z - 0.13), (0.03, y1 - y0 - 0.22, 0.17), m["inner"])
    d = Vector((x1 - x0, 0, DECK)).normalized()
    for s in (-1, 1):
        yy = y + s * (y1 - y0 - 0.12) / 2
        b.box(((x0 + x1) / 2 + 0.05, yy, DECK / 2 - 0.08), ((x1 - x0) / d.x * 1.0, 0.07, 0.3), m["frame"], rot=(0, -math.atan2(DECK, x1 - x0), 0))
    for p in ((x0 + 0.2, 0.0), (x0 + 2.0, DECK * 2.0 / (x1 - x0))):
        b.lathe((p[0], y0 + 0.06, p[1]), [(0.04, 0), (0.04, 0.8), (0.06, 0.86), (0.02, 0.95)], m["frame"], segments=10)
    b.rod((x0 + 0.2, y0 + 0.06, 0.88), (x0 + 3.0, y0 + 0.06, 0.88 + DECK * 2.8 / (x1 - x0)), 0.03, m["rope"], segments=8)
    # a rope rail round the hole on deck
    posts = [(x0 - 0.1, y1 + 0.1), (x0 - 0.1, y0 - 0.1), ((x0 + x1) / 2, y1 + 0.1), ((x0 + x1) / 2, y0 - 0.1), (x1, y1 + 0.1), (x1, y0 - 0.1)]
    for px, py in posts:
        b.lathe((px, py, DECK), [(0.05, 0), (0.035, 0.1), (0.035, 0.8), (0.06, 0.86), (0.01, 0.94)], m["frame"], segments=10)
    for h in (0.45, 0.8):
        for chain in ([posts[4], posts[2], posts[0], posts[1], posts[3], posts[5]],):
            pts = []
            for (ax, ay), (cx, cy) in zip(chain, chain[1:]):
                pts += [(ax + (cx - ax) * k / 6, ay + (cy - ay) * k / 6, DECK + h - 0.09 * math.sin(PI * k / 6)) for k in range(6)]
            pts.append((*chain[-1], DECK + h))
            b.tube(pts, 0.018, m["rope"], segments=6)
    b.build(coll)


def jagged(b, m, base, radius, seed):
    """Splinters where a spar has snapped."""
    for i in range(11):
        a = i * 2.4 + seed
        r = radius * (0.25 + 0.6 * ((i * 7) % 5) / 5)
        p = base + Vector((math.cos(a) * r, math.sin(a) * r, -0.15))
        b.rod(p, p + Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, 0.4 + 0.45 * ((i * 3) % 7) / 7)), radius * 0.26, m["inner"], segments=5, top=0.008)


def rag(b, m, corner, along, down, mat, seed, nu=26, nv=20):
    """Torn sailcloth, both faces."""
    along, down = Vector(along), Vector(down)
    out = along.cross(down).normalized()

    def cloth(u, v):
        tear = 0.72 + 0.28 * math.sin(u * 23 + seed) * math.sin(u * 9 + seed * 2)
        v = v * tear
        p = Vector(corner) + along * u + down * v
        return p + out * (0.38 * math.sin(PI * u) * math.sin(PI * min(1, v * 0.9)) + 0.09 * math.sin(u * 14 + v * 7 + seed)) + along * 0.05 * math.sin(v * 9 + seed)
    b.sheet(cloth, nu, nv, m[mat])


def rigging(coll, m):
    b = Batch("Shp_Masts")
    r = Batch("Shp_Rigging")
    # mainmast: a stump. foremast: whole, with a yard and rags of sail
    base = Vector((-1.6, KEEL_Y, -0.2))
    b.rod(base, base + Vector((0.1, 0, 6.6)), 0.29, m["spar"], segments=16, top=0.25)
    jagged(b, m, base + Vector((0.1, 0, 6.6)), 0.25, 1.0)
    fore = Vector((-7.9, KEEL_Y, -0.2))
    head = fore + Vector((-0.9, 0.25, 12.6))
    b.rod(fore, head, 0.24, m["spar"], segments=16, top=0.13)
    for z, half_span, tilt in ((8.4, 3.4, 0.16), (11.2, 2.1, -0.22)):
        c = fore.lerp(head, (z + 0.2) / 12.8) + Vector((-0.24, 0, 0))
        d = Vector((0, math.cos(tilt), math.sin(tilt)))
        b.tube([c - d * half_span, c, c + d * half_span], [0.06, 0.11, 0.06], m["spar"], segments=10)
        b.torus(c + Vector((0.18, 0, 0)), 0.2, 0.04, m["rope"], rot=(0, 0.1, 0), segments=20, ring=6)
        rag(b, m, c - d * half_span * 0.92 + Vector((-0.05, 0, -0.08)), d * half_span * 0.84, (0, 0, -2.6 if z < 9 else -1.8), "cloth", z)
        rag(b, m, c + d * half_span * 0.18 + Vector((-0.05, 0, -0.08)), d * half_span * 0.72, (0, 0, -1.5 if z < 9 else -1.1), "cloth", z + 2)
    b.lathe(fore.lerp(head, 0.8), [(0.2, 0), (0.75, 0.1), (0.78, 0.16), (0.2, 0.16)], m["frame"], segments=20)
    b.tube([(BOW - 0.3, KEEL_Y, 4.6), (BOW - 2.4, KEEL_Y, 5.7), (BOW - 4.6, KEEL_Y, 6.9)], [0.2, 0.16, 0.08], m["spar"], segments=12)  # bowsprit
    top = fore.lerp(head, 0.8)
    for side in (-1, 1):  # shrouds and ratlines
        feet = [point((x - BOW) / LENGTH, rail((x - BOW) / LENGTH), side, -0.06) for x in (-8.8, -7.9, -7.0, -6.1)]
        for p in feet:
            r.rod(p, top + Vector((0, side * 0.2, 0)), 0.018, m["rope"], segments=5)
            b.sphere(p + Vector((0, 0, 0.12)), (0.07, 0.07, 0.07), m["frame"], segments=10)
        for k in range(1, 15):
            f = k / 17
            pts = [p.lerp(top, f) for p in feet]
            if (k * 5 + side) % 7:
                r.tube(pts, 0.011, m["rope"], segments=4)
    r.tube([head, head.lerp(Vector((BOW - 4.4, KEEL_Y, 6.85)), 0.5) + Vector((0, 0.3, -0.9)), Vector((BOW - 4.4, KEEL_Y, 6.85))], 0.02, m["rope"], segments=5)
    r.tube([top, (-4.2, KEEL_Y + 0.4, 6.8), base + Vector((0.1, 0, 5.8))], 0.02, m["rope"], segments=5)
    for x, y, z in ((-4.6, 0.2, 5.8), (-1.5, 1.3, 5.6), (-8.2, 3.9, 7.5)):  # loose ends
        r.tube([(x, y, z), (x + 0.12, y, z - 0.8), (x - 0.06, y + 0.05, z - 1.5), (x + 0.05, y, z - 2.1)], 0.015, m["rope"], segments=5)
    b.build(coll)
    r.build(coll, nocollide=True)


def stern(coll, m):
    """The transom: gallery windows, gilding, the ship's name long gone."""
    b = Batch("Shp_Stern")
    x = STERN
    low, high = -0.3, 6.3
    rows = 26
    for k in range(rows):  # planks across
        z0, z1 = low + (high - low) * k / rows, low + (high - low) * (k + 1) / rows
        zc = (z0 + z1) / 2
        w = half(1.0, zc) if zc < rail(1.0) else half(1.0, rail(1.0)) * math.sqrt(max(0.05, 1 - ((zc - rail(1.0)) / 1.25) ** 2))
        b.box((x + 0.02 + 0.05 * k / rows, KEEL_Y, zc), (0.11, 2 * w, z1 - z0 - 0.012), m["paint_blue" if zc > DECK + 1.0 else ("paint_red" if 2.4 < zc < 2.75 or DECK + 0.55 < zc < DECK + 0.9 else "hull")], tint=(rng.uniform(0.75, 1.15),) * 3)
    for i in range(5):  # great cabin windows, lit from inside
        y = KEEL_Y + (i - 2) * 1.02
        z = 1.75
        b.box((x + 0.11, y, z), (0.05, 0.74, 1.1), m["window"])
        b.cyl((x + 0.11, y, z + 0.55), 0.37, 0.37, 0.05, m["window"], rot=(0, PI / 2, 0), segments=24)
        for dy in (-0.37, -0.12, 0.12, 0.37):
            b.box((x + 0.15, y + dy, z + 0.02), (0.05, 0.035, 1.12), m["gilt"])
        for dz in (-0.55, -0.18, 0.18, 0.55):
            b.box((x + 0.15, y, z + dz), (0.05, 0.76, 0.035), m["gilt"])
        b.torus((x + 0.14, y, z + 0.55), 0.38, 0.045, m["gilt"], rot=(PI / 2, 0, PI / 2), segments=28, ring=7, arc=0.5)
    for i in range(6):
        y = KEEL_Y + (i - 2.5) * 1.02
        b.lathe((x + 0.17, y, 1.05), [(0.07, 0), (0.1, 0.06), (0.055, 0.16), (0.075, 0.6), (0.05, 1.0), (0.1, 1.12), (0.11, 1.2)], m["gilt"], segments=14)
    for z in (0.98, 2.95, 4.0):
        b.box((x + 0.14, KEEL_Y, z), (0.16, 2 * half(1.0, z) + 0.12, 0.1), m["gilt"])
    b.torus((x + 0.14, KEEL_Y, 4.75), 0.5, 0.07, m["gilt"], rot=(0, PI / 2, 0), segments=40, ring=9)  # a sun on the taffrail
    b.sphere((x + 0.14, KEEL_Y, 4.75), (0.1, 0.36, 0.36), m["gilt"], segments=24)
    for i in range(16):
        a = i * PI / 8
        b.rod((x + 0.15, KEEL_Y + math.cos(a) * 0.55, 4.75 + math.sin(a) * 0.55), (x + 0.15, KEEL_Y + math.cos(a) * (0.95 if i % 2 else 0.78), 4.75 + math.sin(a) * (0.95 if i % 2 else 0.78)), 0.05, m["gilt"], segments=6, top=0.01)
    for s in (-1, 1):  # scrolls
        pts = [(x + 0.14, KEEL_Y + s * (1.35 + 0.42 * math.cos(q) * (1 - q / 9)), 4.72 + 0.42 * math.sin(q) * (1 - q / 9)) for q in [k * 0.45 for k in range(18)]]
        b.tube(pts, 0.045, m["gilt"], segments=7)
    b.box((x + 0.12, KEEL_Y, 2.1 - 2.1), (0.2, 0.3, 2.6), m["frame"])  # rudder post
    b.build(coll)
    for i in (-1, 1):
        point_light(coll, f"Shp_SternGlow_{i}", (x + 0.9, KEEL_Y + i * 1.4, 1.9), 26, (1.0, 0.55, 0.22), radius=0.4)


def gangplank(coll, m):
    """12: the gangplank down to the sand on the north side."""
    b = Batch("Shp_Gangplank")
    y0 = KEEL_Y + half((GANG_X - BOW) / LENGTH, DECK) - 0.25
    y1 = y0 + 7.0
    d = Vector((0, y1 - y0, -DECK + 0.03))
    pitch = math.atan2(-d.z, d.y)
    length = d.length
    f = Matrix.Translation((GANG_X, (y0 + y1) / 2, DECK / 2)) @ Matrix.Rotation(-pitch, 4, 'X')
    for i in range(5):
        b.box(((i - 2) * 0.28, rng.uniform(-0.06, 0.06), 0), (0.268, length + 0.1, 0.07), m["deck"], frame=f)
    for i in range(17):
        b.box((0, -length / 2 + 0.35 + i * (length - 0.6) / 16, 0.05), (1.34, 0.055, 0.035), m["frame"], frame=f)
    for s in (-1, 1):
        b.box((s * 0.6, 0, -0.11), (0.1, length, 0.16), m["frame"], frame=f)
        top = []
        for k in range(5):
            p = f @ Vector((s * 0.7, -length / 2 + 0.15 + k * (length - 0.3) / 4, 0))
            b.lathe(p, [(0.045, -0.1), (0.035, 0.1), (0.035, 0.82), (0.065, 0.88), (0.065, 0.93), (0.01, 1.0)], m["frame"], segments=10)
            top.append(p + Vector((0, 0, 0.84)))
        for h in (0, -0.38):
            pts = []
            for a, c in zip(top, top[1:]):
                pts += [a.lerp(c, q / 6) + Vector((0, 0, h - 0.13 * math.sin(PI * q / 6))) for q in range(6)]
            b.tube(pts + [top[-1] + Vector((0, 0, h))], 0.022, m["rope"], segments=6)
    for s in (-1, 1):  # a trestle halfway
        p = f @ Vector((s * 0.55, 0.4, -0.15))
        b.rod((p.x + s * 0.2, p.y, -0.1), p, 0.06, m["frame"], segments=8)
    p = f @ Vector((0, 0.4, -0.2))
    b.box((GANG_X, p.y, p.z), (1.4, 0.12, 0.12), m["frame"])
    b.build(coll)


def walls(coll):
    """Invisible help: keep walkers inside the rails and out of the planking's gaps."""
    n = 30
    for side in (-1, 1):
        for i in range(n):
            t = 0.05 + 0.95 * (i + 0.5) / n
            p = point(t, DECK + 0.6, side, 0.0)
            if side > 0 and abs(p.x - GANG_X) < 1.05:
                continue
            collider(coll, "Shp_RailWall", (p.x, p.y, DECK + 1.6), (LENGTH / n + 0.1, 0.12, 3.4))
            q = point(t, 1.2, side, 0.0)
            if side > 0 and abs(q.x - BREACH_X) < 1.75:
                continue
            collider(coll, "Shp_HullWall", (q.x, q.y, 1.3), (LENGTH / n + 0.1, 0.12, 2.9))
    collider(coll, "Shp_TaffrailWall", (STERN - 0.05, KEEL_Y, QUARTER + 1.3), (0.12, 7, 2.6))


def build(coll, m):
    planking(coll, m)
    decks(coll, m)
    stairs(coll, m)
    rigging(coll, m)
    stern(coll, m)
    gangplank(coll, m)
    walls(coll)
