"""Export the open palace for the web player. Never saves the .blend.

    blender -b garden.blend --python scripts/export_web.py -- --palace garden

Writes web/assets/<palace>/: palace.glb (geometry, one mesh per material and
lightmap), light_<i>.webp (baked light), dir_<i>.webp (where that light comes
from), mannequin.glb, palace.json (materials, light range, spawn, walker
settings, live effects), plus copies of palaces/<palace>/loci.json and
tutorial.json. Tiled textures shared by all palaces go to web/assets/tex/.
A quick preview: --quick (about a minute).

Options (after --):
  --palace NAME     output folder name (default: the .blend's name)
  --size PX         lightmap resolution (default 4096)
  --density PX_M    lightmap texels per metre; lower = fewer maps (default 60)
  --samples N       Cycles samples per texel, before denoising (default 96)
  --interior X0,Y0,Z0,X1,Y1,Z1
                    the room's inner box; faces outside it that face away
                    are dropped (never seen from inside)
  --quick           small, noisy, no light direction: for checking shapes
  --cpu             bake on the CPU

Per-palace values live in the .blend as a scene custom property `loci_export`,
e.g. {"interior": [...], "density": 50}, and everything only the browser needs
(exposure, sky, reflection probe, water, particles) as JSON text in
`loci_scene`; the palace's build script sets both. Flags override them.
"""
import argparse
import json
import os
import shutil
import sys
import time

import bpy

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import numpy as np  # noqa: E402

from loci_build.pbr import WEB  # noqa: E402
from loci_export import atlas, bake, collect, gltf, webtex  # noqa: E402
from loci_export.denoise import denoise  # noqa: E402
from loci_walker.character import ROOT  # noqa: E402
from loci_walker.geometry import principled, socket  # noqa: E402
import loci_walker  # noqa: E402

# Walker settings the web player uses.
WEB_SETTINGS = ("walk_speed", "run_multiplier", "jump_speed", "gravity", "mouse_sensitivity",
                "eye_height", "third_person_distance", "third_person", "lens")
PALACE_DEFAULTS = {"interior": None, "size": 4096, "density": 60, "samples": 48}
FAR = 4  # how much coarser the lightmaps of loci_far scenery are


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--palace", default=os.path.splitext(os.path.basename(bpy.data.filepath))[0])
    p.add_argument("--size", type=int)
    p.add_argument("--density", type=float)
    p.add_argument("--samples", type=int)
    p.add_argument("--interior", type=lambda v: [float(x) for x in v.split(",")])
    p.add_argument("--quick", action="store_true")
    p.add_argument("--cpu", action="store_true")
    return p.parse_args(argv)


def palace_settings(scene, args):
    """Flags override the scene's `loci_export` property, which overrides defaults."""
    stored = scene.get("loci_export") or {}
    settings = {}
    for key, default in PALACE_DEFAULTS.items():
        flag = getattr(args, key)
        settings[key] = flag if flag is not None else stored.get(key, default)
    if settings["interior"] is not None:
        settings["interior"] = [float(v) for v in settings["interior"]]
    if args.quick:
        settings.update(size=2048, density=settings["density"] / 2, samples=24)
    return settings


def walker_settings(scene):
    """The scene's walker settings, as set in the Loci panel. Registering the
    add-on is the reliable way to read them: since Blender 5, bpy.props values
    are no longer reachable as plain custom properties (scene.get)."""
    if not hasattr(bpy.types.Scene, "loci_walker"):
        loci_walker.register()
    values = {key: getattr(scene.loci_walker, key) for key in WEB_SETTINGS}
    return {k: round(v, 5) if isinstance(v, float) else v for k, v in values.items()}  # drop float32 noise


def recipe(mat):
    """The material's `loci_web` recipe; a plain material becomes a flat colour."""
    if mat.get(WEB):
        return json.loads(mat[WEB])
    bsdf = principled(mat)
    colour = [round(v, 4) for v in (socket(bsdf, "Base Color").default_value[:3] if bsdf else mat.diffuse_color[:3])]
    if collect.is_glass(mat):
        alpha = socket(bsdf, "Alpha").default_value if bsdf else 1.0
        return {"glass": True, "tint": colour, "opacity": alpha if alpha < 0.99 else 0.35, "rough": 0.1}
    if bsdf is None:
        return {"asset": None, "tint": colour, "rough": 0.7, "metal": 0.0, "macro": 0.1}
    if socket(bsdf, "Base Color").is_linked:
        print(f"[export] WARNING {mat.name}: its colour comes from nodes, which the browser can't draw; "
              f"exported as the flat colour {colour}. Declare it with loci_build.pbr() instead.")
    out = {"asset": None, "tint": colour, "rough": socket(bsdf, "Roughness").default_value,
           "metal": socket(bsdf, "Metallic").default_value, "macro": 0.1}
    strength = socket(bsdf, "Emission Strength").default_value
    if strength > 0:
        out.update(emission=[round(v, 4) for v in socket(bsdf, "Emission Color").default_value[:3]], strength=strength)
    return out


def web_material(spec):
    """Write the textures a recipe names; point it at the web files."""
    tex_dir = os.path.join(REPO, "web", "assets", "tex")
    spec = {k: v for k, v in spec.items() if v is not None}
    if spec.get("asset"):
        folder = os.path.join(REPO, "textures", spec["asset"])
        spec["maps"], spec["v"] = webtex.tile_set(spec["asset"], {k: os.path.join(folder, f"{k}.jpg") for k in ("diff", "nor", "arm")},
                                       tex_dir)
    elif spec.get("files"):
        files = {k: os.path.join(REPO, v) for k, v in spec.pop("files").items()}
        stem = os.path.basename(next(iter(files.values())))
        for part in ("_diff", "_nor", "_arm", "_rough", "_1k", "_2k"):
            stem = stem.split(part)[0]
        spec["asset"] = f"m_{stem}"
        if "rough" in files:
            spec["roughOnly"] = True
        spec["maps"], spec["v"] = webtex.tile_set(spec["asset"], files, tex_dir, max_size=spec.get("max", 1024))
    if spec.get("blend"):
        spec["blend"] = web_material(spec["blend"])
    return spec


def export_mannequin(out_dir):
    root = bpy.data.objects.get(ROOT)
    if root is None:
        return None
    parts = [root, *root.children_recursive]
    for obj in parts:
        obj.hide_render = False
        obj.hide_set(False)
        if obj is not root:
            obj.rotation_euler = (0, 0, 0)
    saved = root.matrix_world.copy()
    root.matrix_world.identity()
    gltf.export(parts, os.path.join(out_dir, "mannequin.glb"), export_materials='PLACEHOLDER', export_vertex_color='NONE')
    root.matrix_world = saved
    return {"location": list(saved.translation), "yaw": saved.to_euler().z}


def bake_light(obj, index, size, samples, out_dir, quick):
    """Bake one joined atlas; returns its entry for palace.json."""
    scene = bpy.context.scene
    scratch = os.path.join(out_dir, "_scratch.exr")
    t = time.time()
    guides = bake.guides([obj], size)
    light = denoise(bake.irradiance([obj], size), scratch, guides)
    # what gets clipped is right beside a bulb and white anyway
    peak = float(min(18.0, max(0.5, np.percentile(light[light.max(axis=-1) > 0], 99.7) * 1.15)))
    webtex.write_array(webtex.srgb(light / peak), os.path.join(out_dir, f"light_{index}.webp"), 88)
    half = size // 2
    small = light.reshape(half, 2, half, 2, 3).mean(axis=(1, 3))
    entry = {"range": round(peak, 4), "mean": round(float(np.median(light[light.max(axis=-1) > 0.001])), 4)}
    print(f"[export] light {index}: {time.time() - t:.0f}s, range {peak:.2f}, median {entry['mean']:.3f}")
    if not quick:
        t = time.time()
        # half-size copy for phones: a third of the download, a quarter of the memory
        webtex.write_array(webtex.srgb(small / peak), os.path.join(out_dir, "s", f"light_{index}.webp"), 88)
        entry["small"] = True
        scene.cycles.samples = max(24, samples // 3)
        few = [g[::2, ::2] for g in guides]
        d = bake.direction([obj], small, half, lambda a: denoise(a, scratch, few))
        # Blender Z-up -> glTF Y-up
        d = np.stack([d[..., 0], d[..., 2], -d[..., 1]], axis=-1)
        webtex.write_array(d * 0.5 + 0.5, os.path.join(out_dir, f"dir_{index}.webp"), 86)
        scene.cycles.samples = samples
        entry["dir"] = True
        print(f"[export] direction {index}: {time.time() - t:.0f}s")
    if os.path.exists(scratch):
        os.remove(scratch)
    return entry


def drop_stale(out_dir, info):
    """Remove what an earlier export left here and this one no longer names."""
    keep = {"palace.glb", "palace.json", "mannequin.glb", "loci.json"}
    if info["foliage"]:
        keep.add("foliage.glb")
    if os.path.exists(os.path.join(REPO, "palaces", info["palace"], "tutorial.json")):
        keep.add("tutorial.json")
    for i, light in enumerate(info["lights"]):
        keep |= {f"light_{i}.webp"} | ({f"dir_{i}.webp"} if light.get("dir") else set())
        keep |= {os.path.join("s", f"light_{i}.webp")} if light.get("small") else set()
    for folder, _, files in os.walk(out_dir):
        for name in files:
            path = os.path.join(folder, name)
            if os.path.relpath(path, out_dir) not in keep:
                os.remove(path)
                print(f"[export] removed stale {os.path.relpath(path, REPO)}")


def main():
    args = parse_args()
    scene = bpy.context.scene
    palace = palace_settings(scene, args)
    out_dir = os.path.join(REPO, "web", "assets", args.palace)
    os.makedirs(os.path.join(out_dir, "s"), exist_ok=True)
    t0 = time.time()

    keep, hide = collect.collect(scene)
    for obj in hide:
        obj.hide_render = True
    meshes = collect.realize(keep)
    colliders = [o for o in meshes if o.get("loci_collider")]
    leaves = [o for o in meshes if o.get("loci_foliage")]
    for obj in colliders:
        obj.hide_render = True  # invisible: no shadow, no bounce light
    meshes = [o for o in meshes if o not in colliders and o not in leaves]
    if palace["interior"]:
        meshes = [o for o in meshes if collect.cull_exterior(o, palace["interior"])]
    solids, glasses = [], []
    for obj in meshes:
        solid, glass = collect.split_glass(obj)
        if solid:
            solids.append(solid)
        if glass:
            glasses.append(glass)
            glass.hide_render = True  # light passes; panes would only add noise

    materials = {}
    for mat in collect.materials_of(solids) | collect.materials_of(glasses):
        materials[mat.name] = web_material(recipe(mat))
    for obj in solids:
        atlas.prepare(obj)
        if obj.get("loci_nocollide"):
            gltf.mark_nocollide(obj)
    gone = collect.cull_hidden(solids)
    print(f"[export] dropped {gone} hidden faces in {time.time() - t0:.0f}s")
    solids = [o for o in solids if o.data.polygons]
    areas = {o: collect.world_area(o) for o in solids}
    # (objects, size): scenery flagged loci_far gets lightmaps of its own, a quarter as fine
    atlases = [(objs, palace["size"] // k) for k, far in ((1, False), (FAR, True))
               for objs in atlas.group({o: a for o, a in areas.items() if bool(o.get("loci_far")) == far}, palace["size"] // k, palace["density"] / k)]
    tris = sum(len(p.vertices) - 2 for o in solids for p in o.data.polygons)
    print(f"[export] {len(solids)} objects, {tris} triangles, {sum(areas.values()):.0f} m2, {len(glasses)} glass, "
          f"{len(materials)} materials, {len(atlases)} lightmaps of up to {palace['size']}px at {palace['density']:g} px/m")
    for objs, size in atlases:
        total, wide = atlas.unwrap(objs, size)
        print(f"[export] atlas: {total} islands, {wide} widened")
    joined = [gltf.join(objs, f"light{i}") for i, (objs, _) in enumerate(atlases)]
    for obj in joined:
        select = [obj]
        collect.select_only(select)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    print(f"[export] unwrapped in {time.time() - t0:.0f}s")

    bpy.context.preferences.edit.use_global_undo = False  # undo steps would keep every bake in memory
    bake.setup_cycles(scene, palace["samples"], use_gpu=not args.cpu)
    bake.prepare_materials(collect.materials_of(joined))
    lights = [bake_light(obj, i, size, palace["samples"], out_dir, args.quick) for i, (obj, (_, size)) in enumerate(zip(joined, atlases))]

    exported = []
    for i, obj in enumerate(joined):
        for part in gltf.split_by_material(obj):
            name = part.material_slots[part.data.polygons[0].material_index].material.name
            base = name.removesuffix(gltf.NOCOLLIDE)
            for key in list(part.keys()):
                if key.startswith("loci"):
                    del part[key]
            part["loci_mat"] = base
            part["loci_light"] = i
            if name != base:
                part["loci_nocollide"] = True
            part.name = f"{base}_{i}"
            exported.append(part)
    by_material = {}
    for obj in glasses:
        obj.hide_render = False
        name = next(s.material.name for s in obj.material_slots if collect.is_glass(s.material))
        by_material.setdefault((name, bool(obj.get("loci_nocollide"))), []).append(obj)
    for (name, loose), objs in by_material.items():
        glass = gltf.join(objs, f"glass_{name}")
        glass["loci_mat"] = name
        if loose:
            glass["loci_nocollide"] = True
        exported.append(glass)
    if leaves:
        foliage = gltf.join(leaves, "foliage")
        foliage["loci_foliage"] = foliage["loci_nocollide"] = True
        # Its light is in the vertex colours: no normals, no UVs, coarser positions.
        for layer in list(foliage.data.uv_layers):
            foliage.data.uv_layers.remove(layer)
        gltf.export([foliage], os.path.join(out_dir, "foliage.glb"), export_normals=False, export_texcoords=False,
                    export_draco_position_quantization=14, export_draco_color_quantization=8, export_draco_mesh_compression_level=10)
    if colliders:
        wall = gltf.join(colliders, "colliders")
        wall["loci_collider"] = True
        exported.append(wall)

    gltf.export(exported, os.path.join(out_dir, "palace.glb"))
    spawn = export_mannequin(out_dir)

    info = {
        "palace": args.palace,
        "source": os.path.basename(bpy.data.filepath),
        "up": "z",
        "spawn": spawn,
        "walker": walker_settings(scene),
        "scene": json.loads(scene.get("loci_scene") or "{}"),
        "lights": lights,
        "foliage": bool(leaves),
        "materials": materials,
        "exported": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(os.path.join(out_dir, "palace.json"), "w") as fh:
        json.dump(info, fh, indent=1)
    for name in ("loci.json", "tutorial.json"):
        path = os.path.join(REPO, "palaces", args.palace, name)
        if os.path.exists(path):
            shutil.copy(path, out_dir)
    drop_stale(out_dir, info)
    size_mb = sum(os.path.getsize(os.path.join(d, f)) for d, _, files in os.walk(out_dir) for f in files) / 1e6
    print(f"[export] done in {(time.time() - t0) / 60:.1f} min -> {out_dir} ({size_mb:.1f} MB)")


main()
