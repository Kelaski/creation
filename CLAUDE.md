# Project Rules (Godot 4.8 - 3D Movement Shooter)

- **Engine:** Godot 4.8, modern 4.x APIs, Jolt Physics defaults. Netcode is netfox rollback (`addons/netfox`) plus GodotSteam; render-only things (sky, time of day, lights, decals) stay out of rollback state.
- **Art:** cartoony, stylized, like Team Fortress 2. Abilities are "active" or "passive".
- **Decisions:** recorded in `docs/decisions/*.md`, indexed by area in `docs/decisions/README.md` (add a new file's line there). What to build next is in `docs/roadmap.md`. Read the relevant ones before asking a design question, and never re-ask a decided one. Design calls are the user's: name the pattern, the rejected alternative and why, then let them choose.

- **Sketch first:** for anything visual (models, HUD, menus, lighting), show two to four quick options and build the one the user picks.

## Code Style (GDScript)
- Strict static typing on everything (`var speed: float = 5.0`), `@onready` for child nodes, `@export` for designer-tuned values.
- Composition with small `Node` or `Resource` scripts, not deep inheritance. Connect signals in code.

## 3D Assets (Blender MCP)
- Rich detail, no plain boxes; real lights in fixtures (groups `tod_interior` / `tod_street` / `tod_neon`).
- Skills: `blender-core` first in any Blender session (5.x API, MCP/headless patterns; replaces `blender-modeler`, which predates 4.1). `blender-director` plans multi-step assets; `environment-artist` for buildings and street props; `blender-hardsurface-modeling` for weapons, ability props and hand-made models; `blender-character-rigging` and `blender-animation` for the player rig, weights and clips (`loop_check.py` on cycles), with `blender-animation-workflow` for how the motion should look; `first-person-weapon-animation` for gun holds, reloads and view model motion; `asset-optimization` before exporting a new model. Style-kit bevels and palette win over the skills' defaults.
- QA: run `blender-asset-qa` `qa_check.py` (pass `uv=False` for vertex-colored models, which have no real UVs) on the player, weapons and hand-made models before calling them done; generator art stays gated by `tests/headless/art_audit_check`. Scripts sit in `.claude/skills/<skill>/scripts/`; import them in MCP calls as `blender-core` shows.
- Buildings and street props come from the generators in `assets/source/buildings/blockout_py/` and `assets/source/street/street_py/`. Edit the generator and regenerate; never hand-edit a `.glb`.
- Style: read `docs/art/style-kit.md` before modeling. New generators exec `assets/source/style/style_kit.py` after `lib.py` and use palette names, `add_bevel` and `paint()`.
- Collision meshes end in `-col` or `-convcol`; `*_post_import.gd` maps name prefixes to collision layers. Export `.glb` to `res://assets/models/`; every export calls `lib.check_glb()` (empty file, lost collision meshes, player clips/skin).

## Godot AI (MCP)
- After editing a `.gd` file, check the editor output for parse errors. Save edited `.tscn` / `.tres` via MCP.
- Commit the `.uid` file Godot makes next to every new script and shader, and never take one back out: a missing one blocks `main` from updating on the PCs (`tests/tools/uid_check.sh`, also in GitHub Actions).
- Never edit `project.godot` directly (use MCP project tools). Never kill Godot processes: the user's editor runs the same binary.

## Opening Godot and Blender (user's PC)
- Before using the godot-ai or blender MCP tools, run `powershell -ExecutionPolicy Bypass -File tools\open_apps.ps1 godot|blender|all`. It opens only what isn't open yet and returns once the MCP connection is up (exit 0). Don't ask the user to open the apps or press Connect first.
- Never close or restart an editor or Blender the user has open. If the script says it isn't ready, report what it printed.

## Testing
- Headless checks: `tests/tools/run_headless.sh <name>` (in `tests/headless/`); they print only FAIL lines, `CHECK_VERBOSE=1` shows PASS too. Editor suite: MCP `test_run`.
- Many checks: `tests/tools/run_all_headless.sh [-j N] [filter...]` runs them as hidden headless copies side by side (default half the cores), longest first by `tests/tools/check_times.txt`; add a new slow check's time there. `zfight_check` scans medium/large (INFO only) just with `ZFIGHT_INFO=1`.
- Net checks only through `tests/tools/run_net_check.sh` (`lan`, `lobby small|medium|large`); standalone runs overwrite the user's `lobby_net_check.log`.
- HUD and menu changes: `tests/tools/ui_pictures.sh check` (needs the PC) compares every screen at 1080p with the approved pictures; look at each CHANGED one, then `approve` the meant ones.
- Sightlines: diff `tests/tools/sightline_probe` against the base commit at `offset=0` and `offset=0.5`.
- After changing a component's `STATE_PROPS` or `VIEW_PROPS`, regenerate its packers: `godot --headless --path . res://tests/headless/packed_codegen_check.tscn -- --write` (`packed_codegen_check` fails until then). A new sent input field goes into `PlayerInput.INPUT_PROPS` and `net_input`.
- Two-PC Steam match: `tests/tools/steam_match_pair` (see its header; it sends no invites, and never run it while someone plays on either PC's account).
- Run only the checks a change touches; leave no background scripts running.
- Test copies on the user's PC must not interrupt them: run `--headless` unless a picture is needed; windowed runs go through `tools/run_background.sh <scene> [args]` (on Windows it runs on a hidden desktop, so it never takes focus or pops up; never launch a windowed copy directly): no mouse grab, muted. `tools/background_probe.ps1` verifies it. Call `BackgroundRun.capture_mouse()`, never set `MOUSE_MODE_CAPTURED` directly.
- Cloud sessions: `bash tools/setup_godot_linux.sh` once (first import's netfox autoload errors are expected), then `tests/tools/run_all_headless.sh [filter...]` and the ENet net checks work. Steam, `test_run` and anything needing a GPU or screenshots need the user's PC. GitHub Actions (`headless-checks.yml`) runs the headless set and main net checks on `main` pushes and PRs.

## Map Fairness
- No new long sightline onto a spawn or zone, and no new perch. Hide things with `lib.CREST` (pent or ridge tops); never raise a top.
- Building holes open into lit interiors, never black voids (`openings` check). `prop_audit` and `zfight` stay at 0. The small arena has exactly 2 direct roof accesses (fire station, motel).

## Git
- Feature branch, conventional commits. Remove your worktree once its PR is merged. Push and open PRs freely; when checks pass, report "ready for testing" and wait for the user's go-ahead before merging. Never publish a release without their explicit word.
- `dev` (the test branch) is rebuilt by `tools/dev_branch.sh` from main plus the open PRs labeled `on-dev`; never merge into it or push to it. "merge dev" from the user means `tools/dev_branch.sh on <pr>`. It stops at a new conflict: edit the files it names, then `fix`. Dev builds (`tools/release.sh dev-publish`) only on their word.
- Every player-facing change gets one short line in a "## Release notes" section of the PR description (under **New**, **Changed** or **Fixed**). Branches never edit `docs/release-notes/unreleased.md`: it is written once, at release time, from those sections. Lines are for players, US English, no internal names, skip internal-only changes. The in-game updater shows the whole file in a scroll box, so keep the most important lines first. `tools/release.sh publish` ships that file and starts it over.

## Skills
- Start of every task: find its row in "Which skill when" in `.claude/skills/README.md` and load every skill in that row, once, before the first edit. That table also says which plugins and skills to skip.
- New systems or unclear requirements start with `godot-grill`; known changes go straight to the domain skill. Decision files win over a skill's numbers.
- `.claude/skills/` holds trimmed copies of the GodotPrompter, Superpowers, Karpathy and Blender skills so cloud sessions load them. They load under bare names; read `godot-prompter:<name>` or `superpowers:<name>` as `<name>`.
