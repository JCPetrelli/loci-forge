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
just textures          # download the Poly Haven textures loci_start.blend needs (gitignored)
just export            # bake loci_start.blend into web/assets/archive/ (~6 min, Cycles GPU)
just export garden.blend garden   # bake the Garden into web/assets/garden/ (~5 min)
just export loci_start.blend archive --size 2048 --density 45 --samples 32   # ~1 min preview bake
just run-web           # serve web/ with no-cache headers on http://localhost:8765/?palace=archive
node tests/smoke.mjs [palace]   # headless Chromium: loads each palace, runs tests/checks/*.mjs, screenshots to tests/out/
```

Tests need `cd tests && npm install` once (Playwright + axe-core). Checks run in file-name order on one page per palace and share its state: `a-` runs first, `q-` after `play.mjs` (which expects the first-run explainer), `zz-` last. Software WebGL is slow; a loaded machine can push the full run past 10 minutes, so test one palace while iterating.

Rebuild the Archive's furniture inside a running Blender (e.g. through the Blender MCP server), then save the .blend before exporting — `just export` reads the file from disk:

```python
exec(open(bpy.path.abspath("//palaces/archive/furnish.py")).read())
bpy.ops.wm.save_mainfile()
```

## Architecture

**Package layering (Blender side).** `scripts/loci_walker/` is the only package shipped on its own (`just package`), so it owns the shared helpers in `geometry.py` (materials, sockets, collections). `loci_build/` (primitives for palace scripts) and `loci_export/` (web export) import from it; never the reverse. The .blend files load the walker from the repo through an embedded, registered text block (`scripts/loci_boot.py`), so `.blend` files must live in the repo root.

**A palace** is a `.blend` plus `palaces/<name>/`. There are two kinds of build: the Archive's `furnish.py` runs inside an existing, hand-made `loci_start.blend`; the Garden's `build.py` builds `garden.blend` from nothing, headless, using `loci_build.blendfile` (empty scene, sky, sun, embedded loader) — prefer this for new palaces. In both: an idempotent build script (`furnish.py` empties and refills one collection, `Archive_Furnishing`, and sets the scene custom property `loci_export` with per-palace export settings such as the interior box) and `loci.json`, the ordered loci in **Blender coordinates**, plus optional `portals` (a locus that leads to another palace, and the `arrive` spot x, y, z, yaw used when coming back). `loci_export` may also carry `background` and `fog` for open-air palaces; they reach the player via `palace.json`'s `sky`. `loci_build.Batch` merges many primitives, each with its own material, into one object per piece of furniture.

**Object contract via custom properties**, used by the walker's collision, the exporter and the player alike: `loci_nocollide` (walk-through; exported into separate "decor" meshes), glass materials (split off and tagged `loci_glass` in glTF extras), and the player collection (never exported or collided).

**Export pipeline** (`scripts/export_web.py` driving `loci_export/`): collect visible renderables → realize to plain meshes → cull exterior faces outside the interior box → split glass → group objects into atlases by texel density → store Object/Generated coords per vertex (`coords.py`, so procedural textures don't slide when joined) → unwrap → join per atlas and collision flag → bake Cycles lighting for *all* atlases before swapping any material → Draco `palace.glb`. It also writes `mannequin.glb`, `palace.json` (spawn, walker settings, export time) and copies `palaces/<name>/loci.json` and `tutorial.json`. It never saves the .blend. Walker settings are read by registering the add-on, because Blender 5 hides `bpy.props` values from `scene.get`.

**Web player** (`web/src/`, ES modules, three.js and three-mesh-bvh from a CDN import map): draws the baked atlases unlit, collides with a BVH of the same meshes, and ports the Blender walker's physics one to one (`physics.js`, `player.js`). Blender Z-up maps to three as `(x, y, z) -> (x, z, -y)`. `palace.json` is fetched with `no-cache` and its `exported` time versions the `.glb` URLs; don't drop that, or re-exports hide behind the browser cache. `window.loci` exposes `player`, `scene`, `camera`, `renderer` and `hints` for console testing (set the camera and call `renderer.render` to screenshot without pointer lock).

**Portals** (`web/src/portals.js`, key `E`): near a portal locus the player shows a prompt, fades out and reloads as `?palace=<to>&from=<here>`; on load, the portal pointing back at `from` supplies the spawn.

**Loci hints** (`web/src/loci.js`, key `L`): sprite badges from `loci.json`, drawn twice (depth-tested, plus a faint copy through walls). Every 5th locus gets a gold badge with a manicule (☞) and every 10th a purple double-ring "Decimus" badge with a Roman X — a rule in code, not data, from the *Rhetorica ad Herennium*. Editing `loci.json` needs no re-bake: copy it to `web/assets/<palace>/` and reload.

**Tutorial** (`web/src/tutorial.js` engine and side panel, `web/src/lessons.js` steps, key `T`): only palaces with a `tutorial.json` (worked example lists, exported next to `loci.json`) have one, so today only the Archive. Steps are lists of phases (read, walk, recall, rest, examples menu); walks finish by reaching loci in order, where "reaching" is the nearest marker within 2.2 m across the floor. Wrong loci get a gentle note, never a restart. Progress and scores live in `localStorage`. `[` and `]` jump between steps, and `window.loci.tutorial` drives it from the console.

**Title screen and modes** (`menu.js`, `drift.js`): Learn / Play / Walk plus the palace picker; the title camera pushes in on one locus at a time (`drift.js`) behind a `#veil` fade that sits under the menu. `?nopost` turns post-processing off.

**Play** (`web/src/game/`, no pointer lock): `run.js` is the pure state of one run (encode → break → recall → results, recall order and typed mode); `play.js` the controller (keys, glide, sound, progress); `views.js` one function per screen; `decks.js` the practice word lists; `oddone.js` the break's odd-letter grid; `match.js` forgiving typed answers; `progress.js` the ladder, bests and run history in localStorage; `reviews.js` kept lists with 1 d / 1 w / 1 mo / 3 mo reviews; `stats.js` per-locus recall; `maptest.js` the bonus map round; `explainer.js` the three method cards. The game provides words only, never images.

**Glide camera** (`glide.js`): `computePoses` finds a viewing pose per locus (real floor, eye 1.6 m, clear line of sight, open view scored by a ray fan against a BVH of every drawn mesh, other markers avoided); `planPath` checks each glide against that BVH and detours through a clear waypoint, or fades through `#veil` when none exists. **Look**: `post.js` (bloom, vignette, grain, per-palace grade; drops to 1× then off when slow), `sound.js` (WebAudio room tone and chimes), `loci.js` markers (Playfair numerals because canvas can't use lining figures; thread to the object; active halo). Loops are paced (`paced()` in `main.js`): full rate only while the camera moves.

## Designing loci

- Never make look-alike objects separate loci (the three display cases are one locus, the two paintings one). Each locus should be a different kind of thing, and no locus should stand directly above another across floors.
- The Archive route: entrance door (1), armillary sphere (2), then clockwise seen from above round the ground floor to the piano (10), up the stairs, along the gallery to the arched door onward (15), which leads to the Garden. The Garden restarts at 1 (its entry gate) and ends at the moon gate (15), the way on to a third palace.
- Plan the 15 kinds of object on paper before modelling, and make each new palace unlike the others in style. `research/lessons/` logs what went wrong building each palace.
- `research/` (gitignored, local only) holds a method-of-loci report and notes meant for the upcoming tutorial; read `research/reports/Method of loci technique.md` before designing tutorial features.
