# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

loci-forge builds memory palaces (method of loci) in Blender and plays them in the browser. Claude's job is the palace: well-spaced, distinct loci on a fixed route, and a tutorial that teaches the technique. Claude never generates the mnemonic images or assigns the user's notions to loci; making and placing images is the human part of the method. The one exception is the tutorial's worked examples (`palaces/archive/tutorial.json`), practice lists whose example images fade out so the learner takes over. There are two runtimes: Python inside Blender (`scripts/`, `palaces/`) and a static three.js player (`web/`). There is no linter or build step; `node tests/smoke.mjs` runs headless browser checks (see Commands).

## Commands

All recipes live in the `justfile`; Blender is found via `$BLENDER` (default `/Applications/Blender.app/...`).

```sh
just run [file]        # open loci_base.blend with autoexec, so Loci Walker loads
just build             # regenerate loci_base.blend from scripts/build_base.py (headless)
just build-palace garden   # regenerate garden.blend from palaces/garden/build.py (headless)
just package           # zip scripts/loci_walker as an installable add-on
just textures          # fetch CC0 textures/models (scripts/loci_build/assets.json) and draw the decals (gitignored)
just export archive    # bake archive.blend into web/assets/archive/ (full quality, GPU)
just export station --quick   # preview bake, ~1.5 min: quarter-size lightmaps, no light direction
just run-web           # serve web/ with no-cache headers on http://localhost:8765/?palace=archive
node tests/shots.mjs <dir> <palace> [loci]   # GPU screenshot + frame time per locus; look at these after every visual change
node tests/walk.mjs [palace]    # walks all 15 loci with the real physics, then through every door
node tests/smoke.mjs [palace]   # headless Chromium: loads each palace, runs tests/checks/*.mjs, screenshots to tests/out/
```

Tests need `cd tests && npm install` once (Playwright + axe-core). Checks run in file-name order on one page per palace and share its state: `a-` runs first, `q-` after `play.mjs` (which expects the first-run explainer), `zz-` last. On a Mac they run on the GPU (~2-3 min per palace); `PORT=88xx` lets palaces run side by side, `SOFTWARE=1` uses software WebGL (slow, low quality mode).

## Architecture

**Package layering (Blender side).** `scripts/loci_walker/` is the only package shipped on its own (`just package`), so it owns the shared helpers in `geometry.py` (materials, sockets, collections). `loci_build/` (primitives for palace scripts) and `loci_export/` (web export) import from it; never the reverse. The .blend files load the walker from the repo through an embedded, registered text block (`scripts/loci_boot.py`), so `.blend` files must live in the repo root.

**A palace** is `<name>.blend` plus `palaces/<name>/`: `build.py` builds the .blend from nothing, headless (`common.py` holds sizes, light and materials; the other files one part of the place each), and `loci.json` lists the ordered loci in **Blender coordinates**, with optional `view` [x, y] and `aim` (height) for Play's camera, `via` (points a walker must pass on the way there, for `tests/walk.mjs`), and `portals` (`to`, `arrive` x y z yaw, `reach`). Two scene properties go to the exporter: `loci_export` (interior box, density, samples) and `loci_scene` (JSON for the player: exposure, fog, sky, probe, grade, live effects). `loci_start.blend` and `furnish.py` are the old Archive, unused.

**Materials are declared once.** `loci_build.pbr()` makes a Blender material and stores its web recipe (texture asset, metres per tile, tint, roughness, blend layer such as moss or snow) as JSON in `mat["loci_web"]`; the exporter copies recipes to `palace.json` and `web/src/materials.js` rebuilds them. Tints per part (`Batch(..., tint=)`) are stored halved. `Foliage` bakes its own light into vertex colours; use `shingle()` for leaves on a crown, never radial leaves (seen edge-on they vanish).

**Object contract via custom properties**, used by the walker's collision, the exporter and the player alike: `loci_nocollide` (walk-through; exported into separate "decor" meshes), `loci_foliage`, `loci_collider` (invisible walls), `loci_far` (scenery nobody gets near: its own lightmaps at a quarter of the resolution), glass materials (split off), and the player collection (never exported or collided).

**Export pipeline** (`scripts/export_web.py` driving `loci_export/`): collect visible renderables → realize → cull exterior and hidden or duplicate faces → split glass and foliage → group into atlases by texel density → unwrap (parts made by `Batch` keep their own flat layout, flagged per face as "Chart"; the rest is smart-projected; islands widened to at least ~2.6 px) → bake irradiance only, denoised with position and normal guides → bake light direction (skipped by `--quick`) → split by material → `palace.glb`, `foliage.glb`, `light_N.webp` (half-size copies in `s/` for phones), `dir_N.webp`, `palace.json`; files an earlier export left behind are removed. It never saves the .blend. `Batch.grid(..., keep=True)` keeps a card facing u × v; without it `build()` guesses, often wrongly for open sheets. Cloth is `Batch.sheet()` (two skins, turned outwards); masonry is `Batch(..., courses=True)` (level rows). Black patches in the browser mean: two boxes in the same place, a flipped card (`recalc=False` needs outward winding), or a sliver island.

**Web player** (`web/src/`, ES modules, three.js and three-mesh-bvh from a CDN import map): multiplies lightmaps with tiling textures (`materials.js`), adds box-projected probe reflections and live effects (`live.js`, `sky.js`, `water.js`, `creatures.js` for gulls, fish and jellyfish, `instances.js` for what those effects share), scales down through `quality.js`, collides with a BVH of the same meshes, and ports the Blender walker's physics one to one (`physics.js`, `player.js`). Blender Z-up maps to three as `(x, y, z) -> (x, z, -y)`. `palace.json` is fetched with `no-cache` and its `exported` time versions the `.glb` URLs; don't drop that, or re-exports hide behind the browser cache. `window.loci` exposes `player`, `scene`, `camera`, `renderer` and `hints` for console testing (set the camera and call `renderer.render` to screenshot without pointer lock).

**Portals** (`web/src/portals.js`, key `E`): near a portal locus the player shows a prompt, fades out and reloads as `?palace=<to>&from=<here>`; on load, the portal pointing back at `from` supplies the spawn.

**Loci hints** (`web/src/loci.js`, key `L`): sprite badges from `loci.json`, drawn twice (depth-tested, plus a faint copy through walls). Every 5th locus gets a gold badge with a manicule (☞) and every 10th a purple double-ring "Decimus" badge with a Roman X — a rule in code, not data, from the *Rhetorica ad Herennium*. Editing `loci.json` needs no re-bake: copy it to `web/assets/<palace>/` and reload.

**Tutorial** (`web/src/tutorial.js` engine and side panel, `web/src/lessons.js` steps, key `T`): only palaces with a `tutorial.json` (worked example lists, exported next to `loci.json`) have one, so today only the Archive. Steps are lists of phases (read, walk, recall, rest, examples menu); walks finish by reaching loci in order, where "reaching" is the nearest marker within 2.2 m across the floor. Wrong loci get a gentle note, never a restart. Progress and scores live in `localStorage`. `[` and `]` jump between steps, and `window.loci.tutorial` drives it from the console.

**The list of palaces** is `web/src/palaces.js` (name, blurb, sound); accents are in `style.css`. A new palace needs a line there, nothing else in the player. `cells.js` cuts the leaves into cells after loading so those behind the camera are skipped.

**Title screen and modes** (`menu.js`, `drift.js`): Learn / Play / Walk plus the palace picker; the title camera pushes in on one locus at a time (`drift.js`) behind a `#veil` fade that sits under the menu. `?nopost` turns post-processing off.

**Play** (`web/src/game/`, no pointer lock): `run.js` is the pure state of one run (encode → break → recall → results, recall order and typed mode); `play.js` the controller (keys, glide, sound, progress); `views.js` one function per screen; `decks.js` the practice word lists; `oddone.js` the break's odd-letter grid; `match.js` forgiving typed answers; `progress.js` the ladder, bests and run history in localStorage; `reviews.js` kept lists with 1 d / 1 w / 1 mo / 3 mo reviews; `stats.js` per-locus recall; `maptest.js` the bonus map round; `explainer.js` the three method cards. The game provides words only, never images.

**Glide camera** (`glide.js`): `computePoses` finds a viewing pose per locus (real floor, eye 1.6 m, clear line of sight, open view scored by a ray fan against a BVH of every drawn mesh, other markers avoided); `planPath` checks each glide against that BVH and detours through a clear waypoint, or fades through `#veil` when none exists. **Look**: `post.js` (own MSAA target, bloom, AgX tone mapping, per-palace grade; drops to 1× then off when slow), `sound.js` (WebAudio room tone and chimes), `loci.js` markers (Playfair numerals because canvas can't use lining figures; thread to the object; active halo). Loops are paced (`paced()` in `main.js`): full rate only while the camera moves.

## Designing loci

- Never make look-alike objects separate loci (the three display cases are one locus, the two paintings one). Each locus should be a different kind of thing, and no locus should stand directly above another across floors.
- The Archive route: entrance door (1), armillary sphere (2), then clockwise seen from above round the ground floor to the piano (10), up the stairs, along the gallery to the arched door onward (15), which leads to the Garden. The Garden restarts at 1 (its entry gate) and ends at the moon gate (15), which leads to the Station: a U along platform A, over the footbridge and back along platform B to the tunnel (15), which leads to the Harbour: an L, east along the quay and north along the mole to the diving bell (15), which leads to the Sunken Ship: along the wreck's south side, round the bow, through the hull and the deck and down to the cave on the north side (15), which leads to the Archive's entrance.
- Plan the 15 kinds of object on paper before modelling, and make each new palace unlike the others in style. `research/lessons/` logs what went wrong building each palace.
- `research/` (gitignored, local only) holds a method-of-loci report and notes meant for the upcoming tutorial; read `research/reports/Method of loci technique.md` before designing tutorial features.
