"""Japanese tiled roofs: a curved slope with rows of round tiles, a stacked
ridge and end caps. Shared by walls, gates and the tea house."""
import math

from mathutils import Matrix, Vector

from .batch import frame


def slope(b, m, length, run, rise, tile, wood=None, pitch=0.24, sag=0.12, thick=0.05, radius=0.055, seg=5):
    """One side of a roof in the local frame `m`: ridge along x at the origin,
    falling towards -y by `rise` over `run`. sag: how much the slope curves."""
    def at(t, lift=0.0):  # t 0 at the ridge .. 1 at the eave
        z = -rise * t - sag * rise * math.sin(math.pi * t) * 1.0
        return Vector((0, -run * t, z + lift))
    half = length / 2
    b.grid(lambda u, v: (-half + length * u, *at(v)[1:]), 1, seg, tile, frame=m)
    b.grid(lambda u, v: (half - length * u, *at(v, -thick)[1:]), 1, seg, wood or tile, frame=m)
    e = at(1)
    b.box((0, e.y, e.z - thick / 2), (length, 0.03, thick + 0.03), wood or tile, frame=m)
    n = max(2, round(length / pitch))
    for i in range(n + 1):
        x = -half + length * i / n
        pts = [Vector((x, 0, 0)) + at(k / seg, 0.02) for k in range(seg + 1)]
        b.tube(pts, radius, tile, frame=m, segments=6, cap=False)
        # round end tile with a rim
        b.cyl(pts[-1] + Vector((0, -0.012, 0.0)), radius * 1.18, radius * 1.18, 0.03, tile, rot=(math.pi / 2, 0, 0),
              frame=m, segments=10)


def gable(b, center, length, run, rise, tile, wood=None, yaw=0.0, ridge=0.16, **options):
    """A two-sided roof with its ridge along local x at `center`."""
    base = frame(center, yaw)
    for turn in (0, math.pi):
        slope(b, base @ Matrix.Rotation(turn, 4, 'Z'), length, run, rise, tile, wood, **options)
    for k, w in enumerate((ridge * 1.25, ridge, ridge * 0.8)):
        b.box((0, 0, 0.02 + ridge * 0.3 * (k + 0.5)), (length + 0.06, w, ridge * 0.28), tile, frame=base)
    b.tube([(-length / 2 - 0.05, 0, ridge * 0.98), (length / 2 + 0.05, 0, ridge * 0.98)], ridge * 0.34, tile, frame=base,
           segments=8)
    for sx in (-1, 1):  # demon tile at each end of the ridge
        x = sx * (length / 2 + 0.05)
        b.cyl((x, 0, ridge * 0.8), ridge * 0.85, ridge * 0.72, 0.07, tile, rot=(0, math.pi / 2, 0), frame=base, segments=12)
        b.sphere((x + sx * 0.04, 0, ridge * 0.8), (0.03, ridge * 0.4, ridge * 0.4), tile, frame=base, segments=10)
