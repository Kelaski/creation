# Visual Pass Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development. Steps use checkbox (`- [ ]`) syntax.

**Goal:** a real sky with a random per-round time of day, ground to the horizon, see-through glass and damage holes, interior lights that follow the time of day, and texture variety that fits each object.

**Architecture:**
- **Time of day:** a `TimeOfDay` preset Resource (sky, sun, ambient, fog, light-group levels) applied by one environment node in each arena.
- **Who picks:** the host picks or rolls the preset in the lobby and sends it with the round start. Clients apply it locally. It is render-only, so it stays outside the rollback state.
- **Lights:** building and prop lights join groups (`tod_interior`, `tod_street`, `tod_neon`) that the preset scales.

**Tech Stack:** Godot 4.7.2 (Forward+), Jolt, netfox, GDScript (strict typing), Blender MCP generators in `assets/source/`.

**Spec:** `docs/decisions/2026-11-26-visual-pass.md`. Existing art rules: the Detail bar in `docs/superpowers/specs/2026-11-18-small-arena-buildings-design.md`.

## Global Constraints
- **Engine and code:**
  - Godot 4.7.2, strict static typing, `@export` for tuned values.
  - Build through the godot-ai MCP and check the editor log after every `.gd` edit.
  - Never edit `project.godot`. Never kill Godot processes.
- **Hands off:** the uncommitted `project.godot`, `addons/godot_ai/*`, `HANDOFF.md` and `lobby_net_check.log`.
- **Net checks:** run them only through `tests/tools/run_net_check.sh`, never standalone.
- **Lights:** visual only. Nothing in rollback state may depend on the time of day.
- **Fairness:**
  - No new long sightline onto a spawn or zone.
  - No new perch.
  - Roof access stays at 2.
  - `prop_audit` and `zfight` stay at zero.
- **Background processes:** never leave a probe or script running in the background when you report.
- **Commits:** on `feature/visual-pass`, with conventional messages ending in `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **Testing (R26):** run the checks a change touches, then the small fairness set once at the end of each task. The editor suite and the net checks run only at the end of V3.

## Review Focus
1. **Night readability:** a player standing in shadow at night must still read clearly against a wall.
2. **Late joiner:** a player who joins mid-round must get that round's preset.
3. **See-through openings:** glass and holes must not open a sightline onto a spawn that the probes miss. The sightline probe must treat glass as opaque and holes as open.
4. **Draw cost:** the sky and horizon ground must not add per-frame cost at street level. Measure frame time.
5. **Light groups:** every light that the time-of-day system should drive must be in a group. Check this with a test.

---

### Task V1: Sky, horizon ground, time of day (all three arenas)
Skills: `godot-prompter:3d-essentials`, `godot-prompter:rendering-pipeline`, `godot-prompter:resource-pattern`, `godot-prompter:multiplayer-sync`, `godot-prompter:godot-ui`, `blender-modeler`, `environment-artist`.

- [ ] **Presets:** add `TimeOfDay` Resources for day, golden_hour, overcast, dusk and night. Each sets:
  - the sky (a stylised TF2-like painted sky: gradient plus clouds, with stars and a moon at night);
  - the sun or moon DirectionalLight3D angle, colour and energy, with shadows;
  - ambient light, fog and glow;
  - levels for the light groups `tod_interior`, `tod_street` and `tod_neon`.
- [ ] **Environment node:** add one per arena. It applies a preset and replaces the current WorldEnvironment and sun in small, medium and large.
- [ ] **Horizon ground:** ground out to the horizon, beyond the existing 60 m of visual roads, with low hills and fields fading into fog. Add a distant city skyline silhouette ring on the sky or as far geometry. All of it is visual only, with no collision.
- [ ] **Lobby:** add a Time of day option: Random (default) plus the five presets. The host rolls or picks the preset and sends it with the round start. Late joiners receive the current preset. It is not part of rollback state.
- [ ] **Light groups:** tag the existing lights into groups: street lamps and traffic signals go in `tod_street`, signs and neon in `tod_neon`.
- [ ] **Tests:**
  - a headless check that every arena has the environment node;
  - each preset applies;
  - every Light3D in the arenas is in a `tod_*` group, or is on an exempt list;
  - the night preset meets a minimum ambient level for readability.
- [ ] **Net check:** extend `lobby_net_check` (through the script only) so the joiner and a late joiner see the host's preset.
- [ ] **Shots:** every preset from the street centre and the school roof, in small, medium and large.

### Task V2: Small-arena buildings: glass, see-through holes, interior lights, named fixes
Skills: `blender-modeler`, `environment-artist`, `godot-prompter:3d-essentials`, `godot-prompter:physics-system`, `godot-prompter:shader-basics`.

- [ ] **Glass:** window panes become real glass, with a transparent stylised material and light reflection or tint, and you can see inside. Panes keep their collision. Broken panes have no glass, with shards at the edges. Update the sightline probe so intact glass is opaque.
- [ ] **Damage holes:** every hole becomes a real opening, in the visuals and in collision, showing the actual interior. Remove the black voids and the 4 cm fake depth. Check every new opening with the sightline probe, the wall-top probe and the perch checks; shrink or move any that fail.
- [ ] **Interior lights:**
  - Lights sit in fixtures inside every building: ceiling lamps, fluorescents, desk lamps.
  - They are in `tod_interior`, so they are off by day except shop fluorescents, and warm at dusk and night.
  - Some flicker or are broken in run-down buildings, using the existing BlinkLight.
  - Lit window glow follows the same group.
  - Keep the light count sane: report it, and use shadows sparingly.
- [ ] **Stinkersons (north house):** it has two doorways where it should have one. Find out why and remove the extra. The house trim covers the bottom of the door: fix the trim or the door height.
- [ ] **Library sign:** the bottom border disappears. It is not z-fighting, so find the cause (culling, a one-sided face, visibility range, depth sorting) and fix it.
- [ ] **Park fountain:** it should not be concrete. Use stone or brick, with tile, painted metal or water materials that fit.
- [ ] **Tests:**
  - a check that all openings are real (no black void meshes; a ray through each hole reaches the interior);
  - a check that glass is transparent and has collision;
  - the light-group check from V1 covers the interior lights.
- [ ] **Shots:** each building by day and at night from the street, interiors seen through glass and holes, the Stinkersons door, the library sign bottom, and the fountain.

### Task V3: Texture audit and variety (small arena, plus shared kit and props)
Skills: `texture-workflow`, `environment-artist`, `godot-prompter:shader-basics`, `godot-prompter:3d-essentials`.

- [ ] **Dirt-wall variants:** at least four hand-painted dirty-wall variants at 1024 px or less, mixed per wall at random. Use a world-position random pick or a blend in the triplanar shader, plus large-scale grime and edge-dirt masks, so no repeat is visible across a facade.
- [ ] **Texture audit:** go through every material in the small arena (buildings, kit, street props, carriers, ground) and check its texture fits the object type: brick for brick, plaster, concrete, metal, wood types (Q2), fabric, tile, asphalt and so on. Add new textures where needed. You may redo anything.
- [ ] **Report:** a table of each material, its object, and whether it was kept, changed or new.
- [ ] **Final testing:** the editor suite via MCP `test_run`; `run_net_check.sh lan` and `lobby small` (plus `lobby medium` and `lobby large` if V1 touched them); the frame time at the street centre, school roof and lot, for day and night.
