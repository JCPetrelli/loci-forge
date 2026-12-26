# loci-forge

Ready-made memory palaces (method of loci) to walk in 3D, built with Blender, the Blender MCP server and Claude.

The method of loci is an old memory technique. You walk through a place, in your head, and leave one vivid image at each station along the way. To recall the material you walk the route again. loci-forge builds the places: halls with a fixed route of well-chosen stations that you can walk in the browser or in Blender. The images are yours to make. Inventing them and binding each one to its place is the memory work itself, so loci-forge never generates them for you.

## How it works

1. **Build.** Through the Blender MCP server, Claude builds a palace: architecture, props, lighting and an ordered route of loci. The loci follow the classical rules. Each one is a different kind of object, they are evenly spaced, none stands directly above another, and the route never crosses itself.
2. **Walk.** Learn the empty route first, in the browser player or in Blender. The loci hints (`L`) show a number over each locus, with every fifth and tenth marked, until you can walk the route without them.
3. **Populate.** Take the notions you want to remember and place your own image on each locus, in your head. Make it vivid, make it do something, and make it touch the object.
4. **Learn the technique.** A tutorial inside the player (in progress) explains the method step by step: walking the route, making images, recalling forwards and backwards, and reviewing over the following days.

## Quick start: walk through a palace

`loci_base.blend` is the starting file. It holds a small sandbox (a room with a doorway, stairs, a terrace, a ramp and five numbered pedestals as sample loci), a simple mannequin, and the **Loci Walker** add-on, which loads itself from `scripts/` when the file opens.

1. Clone the repo and open `loci_base.blend` (or run `just run`). When Blender asks, click **Allow Execution**: the file's startup script loads the walker.
2. In the 3D viewport, open the sidebar (`N`), go to the **Loci** tab and press **Walk**.

| Key | Action |
|-----|--------|
| `W A S D` / arrows | move |
| mouse | look |
| `Shift` | run |
| `Space` | jump |
| `V` | switch between first and third person |
| mouse wheel | third-person camera distance |
| `Esc` | exit and restore the viewport |

The walker collides with every visible mesh in the scene, climbs steps up to 35 cm and handles ramps. To make an object walk-through (glass, fog, decorations), give it a custom property `loci_nocollide = 1`. To use the walker in another .blend, either install the add-on (`just package`, then *Preferences > Add-ons > Install from Disk*) or save the file in this repo's root and add `scripts/loci_boot.py` as a text block with *Register* ticked.

**Place Player at 3D Cursor** moves the mannequin to where you want to start. Movement and camera settings live in the same panel.

To rebuild the base file from code: `just build`.

## The five palaces

The palaces form a ring: the Archive's green door leads to the Garden, the Garden's moon gate to the Station, the Station's tunnel to the Harbour, the Harbour's diving bell to the Sunken Ship, and the ship's glowing cave back to the Archive. Each has 15 loci, numbered from 1, and each is unlike the others in place, light and season, so images placed in one don't leak into another. Every one is built from nothing by `palaces/<name>/build.py`.

**The Archive** (`archive.blend`): an abandoned reading hall, 18 × 15 m and 9 m high, with sun through tall windows and a hole in the roof. Entrance door, armillary sphere, bench, ivy-covered column, card catalogue, reading table, paintings, bookcase, display cases, piano, staircase, telescope, globe, armchair, green door.

**The Garden** (`garden.blend`): a walled Japanese garden in afternoon sun, 24 × 20 m. Entry gate, bridge over the koi pond, sake barrels, stone lantern, bamboo water spout, cherry tree, taiko drum, tea house, rock garden, bonsai, carp streamers, porcelain urn, well, red umbrella, moon gate.

**The Station** (`station.blend`): a mountain railway station in the snow at blue hour. The route is a U: along one platform, over the footbridge, back along the other. Iron gate, ticket window, station clock, luggage barrow, chestnut stove, telephone box, Christmas tree, footbridge, semaphore signal, water crane, snowman, station bell, sledge, steam locomotive, tunnel.

**The Harbour** (`harbour.blend`): a small Mediterranean fishing port in the evening sun. The route is an L: along the quay, then out along the mole. Sea gate, fish stall, café table, lobster pots, lemon tree, drying nets, treadwheel crane, rowing boat, sundial, stone steps, lateen boat, coin telescope, lifebuoy post, lighthouse, diving bell.

**The Sunken Ship** (`ship.blend`): a galleon asleep on the sea floor. The route goes along one side of the wreck, round the bow, in through the hull, up to the deck and down the far side. Giant anchor, giant clam, cannon, amphorae, crow's nest, golden seahorse, hole in the hull, hammock, treasure chest, ship's wheel, stern lantern, gangplank, octopus, diving suit, glowing cave.

To rebuild one:

```sh
just textures              # once: CC0 textures and models from Poly Haven, two paintings, drawn signs
just build-palace station  # writes station.blend
```

The build scripts use `scripts/loci_build/`, a small toolkit: `Batch` merges many primitives into one object, `pbr()` declares a material once for both Blender and the browser, `place()` puts in a downloaded model, and `Foliage` grows leaves with their light already in the vertex colours.

`loci_start.blend` and `palaces/archive/furnish.py` are the first version of the Archive, kept for reference; nothing uses them now.

## Play in the browser

The `web/` folder is a standalone player: open a palace in any browser, no Blender needed. It uses three.js from a CDN, has no build step, and works as a static site (GitHub Pages included).

```sh
just export archive          # bake archive.blend into web/assets/archive/ (minutes, on the GPU)
just export station --quick  # a preview bake
just run-web       # then open http://localhost:8765/?palace=archive
```

The title screen drifts slowly through the palace and offers three modes:

- **Learn**: the guided tutorial (the Archive only): the story of Simonides, walking the empty route, the image rules, worked examples and coming back. It needs a keyboard and mouse.
- **Play**: a memory game. The game gives you a list of words (everyday things, animals, a shopping list, the orchestra). The camera glides from locus to locus; at each one you make your own image of the word doing something to the place, and press Space. After a one-minute break (find the odd letter), the camera glides the route again and you recall each word: pick it from four, or type it in hard mode, in order, backwards or in any order. A perfect 5 unlocks 10, a perfect 10 unlocks 15. After a run you can try the map round (place each word on a top-down plan), see your recall per locus, and keep the list: kept lists come back on the title screen for review after a day, a week, a month and three months. Play works on phones by tapping.
- **Walk**: free walking with the mouse captured (Esc releases it), as in Blender.

The game never shows or suggests an image: it gives words and asks questions that push you to bind each word to its place. First-time players see three short cards on the method before choosing a list. Sound (generated, no files) starts on the first click; `M` or the speaker button mutes it. Scores, kept lists and settings stay in the browser's local storage.

Headless tests play every mode in all palaces and save screenshots to `tests/out/`:

```sh
cd tests && npm install && cd ..
node tests/smoke.mjs            # all palaces; or: node tests/smoke.mjs archive
node tests/walk.mjs             # walks every route on foot and goes through every door
node tests/shots.mjs /tmp/shots station   # a picture of every locus, with frame times
```

Doors connect palaces. Walk up to the Archive's arched door (locus 15) and press `E` to go through to the Garden; its entry gate (locus 1) brings you back to the gallery. The first and last locus of every palace are doors. Links live in each palace's `loci.json` under `portals`, with the spot where you arrive when you come back.

Press `L` to show the **loci hints**: floating numbers over the places worth hanging an image on, in walking order (entrance door, armillary sphere, clockwise round the ground floor to the piano, then up the stairs and along the gallery to the arched door onward). Look-alike objects count as one locus (the three display cases, the two paintings), since images placed on similar loci get mixed up; no two loci are the same kind of thing, and none sits directly above another. Every fifth locus has a gold badge with a pointing hand (☞) and every tenth a purple double ring with a Roman X, the checkpoints the *Rhetorica ad Herennium* (III.18) recommends for counting along the route. Numbers always face the camera; those hidden behind walls show faintly, so the whole route stays readable. They come from `palaces/<palace>/loci.json` (Blender coordinates), which `just export` copies next to the palace; edit it and copy it to `web/assets/<palace>/` to move them without re-baking.

How the export works (`scripts/export_web.py` and `scripts/loci_export/`):

1. Every visible object becomes a plain mesh with its modifiers applied. Faces nobody can see (outside a room, inside a wall, twice in the same place) are dropped.
2. Objects are grouped into lightmaps at an even density and unwrapped together. No island may be narrower than a pixel, or it would bake black.
3. Cycles bakes only the light (lamps, sun, sky, bounces) into HDR lightmaps, then bakes it again with the normals bent, to learn which way the light comes from.
4. Colour, bumps and gloss are not baked. They come from tiling textures in `web/assets/tex/`, so surfaces stay sharp up close.
5. The result is a Draco-compressed `palace.glb`, `foliage.glb`, the lightmaps, and `palace.json` (materials, sky, live effects, spawn, walker settings).

The player puts these together: baked light × texture, bump detail lit from the baked direction, and reflections from a cube map it renders on arrival. Water, koi, petals, snow, smoke, flames, dust and light shafts are drawn live (`live.js`, `sky.js`, `water.js`). Phones and slow machines get half-size textures and skip the costly extras (`quality.js`; force it with `?quality=low`). Collisions use the same geometry through [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh), with the Blender walker's physics ported one to one.

## Stack

- [Blender](https://www.blender.org/) 5.2 or later (the `.blend` files are saved in 5.2)
- [blender-mcp](https://github.com/ahujasid/blender-mcp) (`uvx blender-mcp`)
- [Claude Code](https://claude.com/claude-code) with Claude Opus 5.6

## Layout

```
palaces/   one folder per palace: build.py, its parts, loci.json
web/       standalone browser player (three.js); assets/<palace>/ holds exports
scripts/   reusable Blender Python helpers
  loci_walker/    the walker add-on (movement, collision, camera, mannequin)
  loci_build/     toolkit for building palace furniture from code
  loci_export/    bake + glTF export for the web player
  export_web.py   the export entry point
  loci_boot.py    loader embedded in the .blend files
  build_base.py   generates loci_base.blend
```

## Status

The walker, five palaces (the Archive, the Garden, the Station, the Harbour and the Sunken Ship, joined by doors), the browser player with loci hints, the tutorial and the Play game work. See `GAME.md` for the game's design notes and build log.

## Credits

Textures and some models: [Poly Haven](https://polyhaven.com/), CC0. The paintings in the Archive are Vermeer's *The Astronomer* and Friedrich's *Das Eismeer*, both in the public domain.

## License

MIT
