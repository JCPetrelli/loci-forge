"""Materials for the web player's PBR look.

`pbr()` makes a plain Blender material in the texture's mean colour (all the
lighting bake needs for bounce light) and stores the recipe the browser draws
it with in the custom property `loci_web`: a tiled Poly Haven texture, how many
metres one tile covers, a tint, and optionally a second texture blended in by
noise or on upward faces (moss, snow).
"""
import json
import os

from loci_walker.geometry import material, principled, socket

from .blendfile import REPO

WEB = "loci_web"
_means = None


def mean_colour(asset):
    global _means
    if _means is None:
        with open(os.path.join(REPO, "textures", "means.json")) as fh:
            _means = json.load(fh)
    return _means[asset]


def pbr(name, asset=None, scale=1.0, tint=(1, 1, 1), rough=1.0, metal=0.0, normal=1.0, blend=None,
        macro=0.18, jitter=0.1, emission=None, strength=0.0):
    """asset: Poly Haven texture, or None for a flat colour (then `tint` is the
    colour itself). scale: metres per tile. rough: multiplies the texture's
    roughness, or is the roughness of a flat colour. blend: {asset, scale,
    tint, amount 0..1, up 0..1, sharp, noise}. macro: strength of the slow
    light and dark variation that hides tiling. jitter: brightness variation
    from one part to the next. emission/strength: glow, seen by the bake too."""
    base = [m * t for m, t in zip(mean_colour(asset), tint)] if asset else list(tint)
    if blend:
        other = [m * t for m, t in zip(mean_colour(blend["asset"]), blend.get("tint", (1, 1, 1)))]
        k = blend.get("amount", 0.5) * (0.4 if blend.get("up") else 0.6)
        base = [a * (1 - k) + b * k for a, b in zip(base, other)]
    base = [min(v, 0.92) for v in base]
    mat = material(name, base, 0.7)
    if emission:
        bsdf = principled(mat)
        socket(bsdf, "Emission Color").default_value = (*emission, 1.0)
        socket(bsdf, "Emission Strength").default_value = strength
    mat[WEB] = json.dumps({
        "asset": asset, "scale": scale, "tint": list(tint), "rough": rough, "metal": metal, "normal": normal,
        "blend": blend, "macro": macro, "emission": list(emission) if emission else None, "strength": strength,
    })
    mat["loci_jitter"] = jitter
    return mat


def glass(name, colour=(0.85, 0.92, 0.95), opacity=0.12, rough=0.05):
    """Unbaked, drawn see-through with reflections."""
    mat = material(name, colour, rough)
    socket(principled(mat), "Alpha").default_value = opacity
    mat.surface_render_method = 'BLENDED'
    mat[WEB] = json.dumps({"glass": True, "tint": list(colour), "opacity": opacity, "rough": rough})
    return mat


def decal(name, stem, rough=0.7, normal=1.0, tint=(1, 1, 1), emission=None, strength=0.0, metal=0.0):
    """An image from textures/decals (scripts/make_decals.py), used once across
    a 0..1 quad: see Batch.decal."""
    files = {}
    for key in ("diff", "nor"):
        path = os.path.join("textures", "decals", f"{stem}_{key}.png")
        if os.path.exists(os.path.join(REPO, path)):
            files[key] = path
    if "diff" not in files:
        raise FileNotFoundError(f"textures/decals/{stem}_diff.png is missing: run `just textures` first")
    mat = pbr(name, tint=[0.55 * t for t in tint], emission=emission, strength=strength)
    mat[WEB] = json.dumps({"files": files, "scale": 1.0, "tint": list(tint), "rough": rough, "metal": metal,
                           "normal": normal, "macro": 0.08, "clamp": True,
                           "emission": list(emission) if emission else None, "strength": strength})
    mat["loci_jitter"] = 0.0
    return mat
