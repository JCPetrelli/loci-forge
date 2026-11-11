# Loci: the game

A small, elegant browser game that teaches the method of loci in the palaces loci-forge already bakes. It runs in the existing three.js player (`web/`), not Unreal: the palaces are baked for the web, it needs no install, and it can be tested headlessly (`node tests/smoke.mjs`).

## The idea in one screen

The title screen opens on a slow camera drift through the palace. Three choices:

- **Learn**: the guided tutorial (Simonides, the route, the image rules, worked examples, review).
- **Play**: memory runs. The game gives you a list (words from a practice deck); you glide from locus to locus and make your *own* image for each item on each place; a short break; then you recall the list as the camera glides the route again. Score per locus, a ladder of 5 → 10 → 15 items, best scores and review reminders.
- **Walk**: free walking, as today.

The game provides practice items only. It never shows or suggests a mnemonic image: making the image is the player's work (see CLAUDE.md).

## Design rules

- Calm, museum-like look: a serif display face (Cormorant Garamond), a quiet sans for UI (Inter), warm gold accent on near-black glass panels, generous spacing, soft fades. No bright game-UI chrome.
- Low motion by default: the camera glides between loci on a smooth path (no pointer lock needed in Play); free walking stays available. Respect `prefers-reduced-motion`.
- Every step explains itself in one short sentence; nothing needs the manual.
- Keyboard and mouse both work for everything; touch works for Play.
- Rewards come from recall success, never time spent.
- Modules stay small: one file per concern in `web/src/` (`game/` for play-mode modules).

## Task queue (the overnight loop takes the first unchecked task)

- [x] 1. Design system: fonts, colour tokens, glass panels; restyle the loading overlay into a title screen with Learn / Play / Walk and a palace picker.
- [x] 2. Glide camera (`web/src/glide.js`): a viewing pose per locus (stand back from the marker along the approach, look at it) and a smooth eased path between poses.
- [x] 3. Play state machine (`web/src/game/run.js`) and practice decks (`web/src/game/decks.js`): choose deck and length, phases encode → break → recall → results.
- [x] 4. Encode phase: glide to each locus, show the item card with the locus name and the image prompts, Space/click when the image is made.
- [x] 5. Break phase: a 60 s distractor (count back in sevens, or tap the odd shape), skippable.
- [x] 6. Recall phase: glide the route again; at each locus pick the item from four choices; instant gentle feedback.
- [x] 7. Results: per-locus row (right / wrong / missed), score, best, next rung of the ladder unlocked after a perfect run; saved in localStorage.
- [x] 8. Post-processing: subtle bloom, vignette, film grain, colour grade per palace; off when reduced motion or low FPS.
- [x] 9. Locus markers: replace sprite badges with an elegant floor ring + number; the active locus glows; 5th gold hand, 10th Decimus kept.
- [x] 10. Title-screen camera drift through the palace behind the menu.
- [x] 11. Recall variants: backwards, random order ("what was at 7?"), and typed answers for the hard mode.
- [x] 12. Sound: soft generated ambience and chimes (WebAudio, no files), mute toggle, off by default until first click.
- [x] 13. Restyle the tutorial panel to the new design; launch it from Learn without pressing T.
- [x] 14. Method explainer: three illustrated cards (the order of places, image rules, coming back) shown before the first run.
- [x] 15. Review schedule: list memories marked "keep", remind at 1 day / 1 week / 1 month on the title screen.
- [x] 16. Stats: weakest loci across runs, streaks; a small profile panel.
- [x] 17. Touch and small screens: tap to advance, bottom-sheet cards, safe areas.
- [x] 18. Accessibility pass: focus rings, ARIA live region for recall feedback, reduced motion, colour-independent markers.
- [x] 19. Garden in Play (and glide quality): glide paths may cut through floors between levels (Archive 10→11→12); add waypoints where the straight arc is blocked. Archive 13 (globe, narrow gallery) gets a far pose. check the glide poses and loci work outdoors; per-palace accent colour.
- [x] 20. Mini map: a top-down route map in recall (the van der Kamp map test as an optional bonus round).
- [x] 21. Polish pass: transitions between phases, empty states, copy edit (plain, short sentences).
- [x] 22. Performance: measure frame time headless, lazy-load the post-processing, cap pixel ratio on weak GPUs.
- [x] 23. Docs: README "Play" section, CLAUDE.md architecture for game modules, screenshots.
- [x] 24. Full run of both palaces once the machine is quieter; fix anything the Garden shows.
- [x] 25. Route first (research stage 2: learn the loci before encoding): an optional "Learn the route" in Play setup that glides the empty route with labels, then quizzes "what stands at 4?" from the loci names.
- [x] 26. Fading hints as difficulty (research: number → faint glow → nothing): a Markers setting in Play (numbers / faint / none) for encode and recall.
- [x] 27. Settings: field of view, volume, reduced motion override, reset progress (with confirm).
- [x] 28. Final full run of both palaces and a morning summary.

## Log

Each round adds one line: time, task, result.

- 00:52 · 1 · Title screen (menu.js): Cormorant/Inter, gold-on-glass tokens, Learn/Play/Walk, palace picker, pause shows Resume. Headless smoke test added (tests/smoke.mjs). Play disabled until task 3. Mannequin blocks the menu view: task 10.
- 01:08 · 2 · glide.js: per-locus viewing poses searched round each marker (real floor, eye 1.6 m, clear line of sight, open view scored with a ray fan against all drawn meshes, other markers avoided) + eased bezier glide, cut under reduced motion. Check tests/checks/glide.mjs renders poses 1/5/8/11/13 for both palaces; no fallbacks.
- 01:23 · 3+4 · Play is playable end to end: game/run.js (pure state), game/decks.js (4 decks × 30 concrete words), game/play.js (controller, glide, keys 1–4/Space/Esc), game/views.js (setup, travel, encode, rest, recall, results). Basic break, recall and results already work, so tasks 5–7 are polish. Check tests/checks/play.mjs plays a 5-item run (one wrong on purpose) in both palaces.
- 01:27 · 5 · Break: game/oddone.js odd-letter grid (b/d, p/q, E/F…; 4×4 growing to 6×6), wrong taps shake, count-back-in-sevens offered as the alternative, scene dimmed and blurred behind. play.mjs now finds two letters and misses one.
- 01:42 · 6 · Recall: "I don't remember" (0/D) scored honestly as not recalled, current locus number stays lit (LociHints.focus), streak line from 3 in a row, gold pulse on right answers, response times stored per locus for stats. Results scrim stronger for the bright Garden.
- 01:56 · 7 · game/progress.js: per-palace ladder (perfect 5 unlocks 10, perfect 10 unlocks 15), best per length, last 200 runs with per-locus right/ms. Setup shows locked chips + best badges; results show "N places unlocked" (with a Try N button), "New best" or the current best. Check tests/checks/progress.mjs.
- 02:12 · 8 · post.js: EffectComposer with soft UnrealBloom, vignette, film grain, lift/gain/saturation grade per palace (warm Archive, clean Garden). Turns itself off after 2 s under ~30 fps; still grain under reduced motion; `?nopost` disables it. Tests force it on.
- 02:27 · 9 · Markers redrawn at 256 px in Cormorant: thin gold ring on dark glass; every 5th gold with the manuscript manicule ☞; every 10th purple double ring with a Roman X (shape differs, not just colour). Fine gold thread from each number to the surface below; active locus enlarges, bobs and gets a pulsing additive halo; other numbers stay still. Kept the floating badge instead of a floor ring: rings would hide inside furniture.
- 02:42 · 10 · drift.js: title screen pushes slowly in on one locus at a time (11 s, shuffled), object framed right of the menu, fades through a #veil that sits under the menu; mannequin hidden on the title; still shot under reduced motion; leaving Play returns to the drift. Learn in the Garden now says "in the Archive" instead of "soon". Check tests/checks/a-drift.mjs.
- 02:58 · 11 · Setup gets Recall (in order / backwards / any order) and Answer (choose / type it). game/match.js forgives case, articles, plurals and one typo on words of 5+ letters. Recall eyebrow shows question k of N + place for non-forward orders; results show the mode; history stores it. Check tests/checks/typed.mjs (matcher + a typed backwards run).
- 03:13 · 12 · sound.js (WebAudio, no files): breathing brown-noise room tone per palace, a near-subliminal A/E drone in the Archive, sparse pentatonic wind chimes in the Garden; bell chimes (sine + inharmonic partials through a generated reverb) on arrive, right, wrong, odd-letter found, perfect/unlock. Starts on first gesture, toggle button top right + M key, remembered. Grain lowered to 0.02. Check tests/checks/sound.mjs. Not listened to: tuned by numbers only — needs a real listen.
- 03:26 · 13 · Tutorial panel restyled: glass card, gold "Step n of 10" with step dots, serif step title, key hints rendered as chips (tutorial.js chips()), strip cells drawn like the markers (5 gold, 10 purple double ring), notes in italic serif. Learn already opens it (since task 1). The sound button moves left while the panel is open. Check tests/checks/tutorial.mjs.
- 03:45 · 14 · game/explainer.js: three cards (Places keep the order / Make the image do something / Come back to it) with abstract gold line drawings that draw themselves in (route with a gold 5th stop, a place touched with motion and sound marks, a review timeline now→3 months). Shown before the first Play run (progress.seenIntro), again from "How it works" on setup; Space/Back/Skip. play.mjs screenshots all three.
- 04:02 · 15 · game/reviews.js: "Keep this list" on results schedules reviews at 1 d / 1 w / 1 mo / 3 mo. Due reviews appear at the top of the title menu (gold card) with an upcoming-review line otherwise; a review is recall only on the same items/order, with its own intro (walk it in your head first) and results ("next review in N days"). Check tests/checks/reviews.mjs (schedule maths + a full review from the title).
- 04:15 · 16 · game/stats.js + stats view ("Your progress" from setup and results): tiles for runs / % recalled / best streak / days in a row, a thin gold bar per locus (one hue, rounded tops, title tooltips, 5th numbers gold), weakest three places listed with advice. Lining figures for all numbers (Cormorant's 1 looked like I); scrim added behind stats and review intro. Check tests/checks/stats.mjs.
- 04:39 · 17 · Phone: full-cover scrims and full-width panels under 640 px, bottom cards with safe-area insets (viewport-fit=cover), 2×2 stat tiles, wrong answers wrap under the right one, key hints and the Controls list hidden on touch; Learn and Walk say "needs a keyboard" on touch-only devices, Play works by taps. Marker numerals now Playfair Display (canvas can't do lining figures; the 1 read as I). Check tests/checks/phone.mjs plays a full run at 390×844 by taps and fails on sideways scroll.
- 04:48 · 18 · axe-core check (tests/checks/zz-a11y.mjs) on title, setup, encode, break, recall: no serious/critical violations left. Fixed key-chip contrast in gold buttons; persistent #sr-live announcer (place, item, question, feedback, score); right/wrong also marked ✓/✗; odd-letter cells announce their letter; one gold focus ring for every control; all CSS motion off under reduced motion (glide and drift already cut/hold).
- 05:04 · 19 · glide.js planPath(): the arc is sampled against the drawn-mesh BVH (segments + 0.3 m clearance); if blocked, a centripetal Catmull-Rom through the cheapest clear detour point (sideways ±4.5 m, up to +2.4 m); if none, a fade cut through #veil. Archive: 9 of 26 tested paths needed a detour (7>8, 10>11>12 among them), Garden 5, no cuts. Garden gets a lacquer-red accent (body[data-palace]). Archive 13's far pose left as is. Check tests/checks/paths.mjs.
- 05:20 · 20 · Map round (game/maptest.js + map view): "Bonus: the map" on results opens a top-down plate of the run's loci (unlabelled dots, double ring = upstairs, ▲ entrance from the spawn), pick a word then its place, Check shows green/red with the right word. Check tests/checks/q-map.mjs (runs after play.mjs so the first-run explainer stays first).
- 05:30 · 21 · Phase title cards ("5 places / Make one image at each", "The break", "Bring them back / <order>") fade in and out between phases; Esc mid-run asks "Leave this run?" (Keep going / Leave, Esc twice leaves), outside a run it still leaves at once; endBreak guarded against double calls; copy edits on prompts and results advice. Check tests/checks/q-polish.mjs.
- 06:26 · 22 · Render loops paced (main.js paced()): full rate only while the glide moves, 24 fps on still Play screens, 30 fps for the title drift; dt clamp raised to 0.25 s so glides keep their speed on slow machines instead of crawling. Post-processing at ≤1.5× pixel ratio; slow frames (counted only when full rate is expected) drop it to 1×, then off. Startup timings in window.loci.timings (Archive: view BVH ~70 ms, poses ~40 ms on an idle machine). Check tests/checks/perf.mjs. Tested under load average 25–30 from a separate Blender render, so phone.mjs timeouts went up to 60 s; Garden not re-run this round.
- 06:26 · 23 · README: the three modes, what Play does, the no-images rule, sound, tests; Status updated. CLAUDE.md: test commands and check ordering, title/drift, game/ modules, glide planning, look modules, pacing; marker description updated. Screenshots stay in tests/out (gitignored).
- 06:44 · 24 · Both palaces pass every check (Archive 06:25 under load, Garden 06:43 on a quiet machine); nothing to fix.
- 07:05 · 25 · game/route.js + views: "Learn the route first" on setup glides the empty loci for the chosen length (name, 5th/10th marks explained, "nothing goes here yet"), then "Without looking": 5 questions "What stands at place n?" from the loci names on a blurred scene; a perfect quiz is remembered per length (link turns into "Walk the route again"). Also fixed: answered recall cards replayed their fade-in on re-render. Check tests/checks/q-route.mjs.
- 07:17 · 26 · Markers setting in Play (Numbers / Glow / None): LociHints.style; with Glow only the current place's halo shows (no number, no thread), with None nothing does, and the whole numbered route shows during encode only with Numbers. Reset to Numbers when Play closes. Check tests/checks/q-markers.mjs.
- 07:35 · 27 · settings.js + gear button: View (lens 14–35 mm, live), Volume, Motion (System / Reduced / Full; glide, drift, grain, phase timing and CSS now ask reducedMotion()), Reset progress for this palace behind an inline confirm (reloads). Esc closes the panel. Known gap: "Full" can't undo the CSS @media reduce rules when the OS asks for reduced motion. Check tests/checks/q-settings.mjs.
- 07:54 · 28 · Final full run: Archive and Garden pass all 17 checks (axe clean, phone run, glide paths 9 + 5 detours, no cuts).
