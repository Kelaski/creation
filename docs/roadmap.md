# Roadmap

What gets built next, agreed in the 2026-12-13 project review (`docs/decisions/2026-12-13-workflow.md`).
Three tracks, one thread each, at most three threads at once. Tick an item off here in the PR that
finishes it. Each item names the decision file that says what to build.

## Feel
1. [x] Branch protection on main: PRs merge only once the `checks passed` job passes (`2026-12-13-testing-standards.md`)
2. [x] ADS sensitivity scaled by zoom; aim-in time per weapon; one fixed aimed gun FOV per weapon; sprint FOV toggle (`2026-12-13-aiming-view-model-standards.md`)
3. [x] Horizontal FOV and camera effects for speed (`2026-12-14-fov-horizontal.md`)

## Art
1. [x] Punchier lighting by day and at dusk; the cartoon shader for weapons (`2026-12-13-art-direction.md`, `2026-12-18-lighting-look.md`)
2. [x] Weapons redone one per round, with placed wear and the view / world model split (`2026-12-13-weapon-rebuilds.md`)
3. [ ] Once the new guns and their animations are finished: redo every gun's hold, sprint pose, reload fit and kick on screen (`2026-12-14-view-model-hold.md`, with the fixes listed at its end)
4. [ ] Painted wear on flat-painted props and cars

## Interface
1. [x] The HUD bar at the bottom middle, in scuffed steel, with ability icons (`2026-12-13-hud-ui-direction.md`)
2. [x] Menus in the same look over a live view of the small map
3. [x] Automatic picture comparison for the HUD and menus at 1080p (`2026-12-13-testing-standards.md`)

## When a track frees up
- [ ] Release check: the performance probe holds a publish that got more than 10% slower
- [ ] Low-end check: measure the Low preset on a low-end PC (or a throttled stand-in) and add a lower preset if it falls short (`2026-12-13-balance-performance-process.md`)
- [ ] "Report a problem" button
- [ ] Balance sheet from the weapon files; match statistics in dev builds; playtest checklist with each dev build (`2026-12-13-balance-performance-process.md`)
- [ ] Audio pass (`2026-12-13-online-audio-standards.md`); ElevenLabs is set aside until keter says otherwise

## Later, on keter's word
- The game's own Steam app, anti-cheat and dedicated servers: at public release
- Progression: after the game is done on the small map
- Medium and large map art passes: after the game is done on the small map
