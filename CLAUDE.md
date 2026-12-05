# Project Rules (Godot 4.7.2 - 3D Movement Shooter)

## Project Context
- **Engine:** Godot 4.7.2. Use modern 4.x APIs and Jolt Physics defaults.
- **Genre:** 3D movement shooter.
- **Networking:** netfox rollback (`addons/netfox`) plus GodotSteam. Anything render-only (sky, time of day, lights, decals) must stay out of rollback state.
- **Art Style:** Cartoony and stylized, similar to Team Fortress 2.
- **Gameplay Architecture:** Player abilities are divided into two distinct categories: "active" and "passive".
- **Decisions:** the user's recorded design decisions are in `docs/decisions/*.md`. Read the relevant ones before asking a design question, and never re-ask a decided one.

## Code Style (GDScript)
- Use strict static typing on all variables, parameters, arrays, and return types (`var speed: float = 5.0`).
- Use `@onready` for child node references.
- Use `@export` for designer-tuned values (e.g., jump height, ability cooldowns).
- Prefer composition with small `Node` or `Resource` scripts over deep inheritance trees.
- Connect signals in code (`signal_name.connect(_on_signal_name)`) rather than editor connections when building new scenes via MCP.

## 3D Asset Pipeline (Blender MCP)
- Model assets using the `blender-modeler` and `environment-artist` skills.
- Maintain a stylized, low-noise topology matching the TF2 art style. Use rich detail rather than plain boxes, and put real lights in fixtures that need them (in the `tod_interior` / `tod_street` / `tod_neon` groups).
- Buildings and street props come from Python generators (`assets/source/buildings/blockout_py/`, `assets/source/street/street_py/`). Edit the generator and regenerate in Blender; never hand-edit the exported `.glb`.
- Append `-col` or `-convcol` to collision meshes in Blender before exporting. The `*_post_import.gd` scripts map mesh-name prefixes to collision layers.
- Export assets as `.glb` files into `res://assets/models/`.

## Godot AI (MCP) Workflow
- Check the Godot editor output/debugger for GDScript parse errors after modifying any `.gd` file.
- Always save modified `.tscn` and `.tres` resources via MCP after editing the SceneTree.
- Never edit `project.godot` directly. Use MCP project setting tools or ask the user to change it.
- Never kill Godot processes: the user's editor runs the same binary.

## Testing
- Headless checks: `tests/tools/run_headless.sh <name>` (checks live in `tests/headless/`). Editor suite: MCP `test_run`. Checks print only FAIL lines; `CHECK_VERBOSE=1` prints every PASS too.
- Net checks only through `tests/tools/run_net_check.sh` (`lan`, `lobby small|medium|large`). Never run net_check or lobby_net_check standalone, because that overwrites the user's `lobby_net_check.log`.
- Sightlines: diff `tests/tools/sightline_probe` against the base commit at both `offset=0` and `offset=0.5`.
- Run only the checks a change touches. Leave no background scripts running.
- Cloud sessions (no Godot on the machine): run `bash tools/setup_godot_linux.sh` once (installs Godot 4.7.2 to `~/.local/godot-4.7.2`, links `~/.local/bin/godot`, imports the project twice; the first import's netfox autoload errors are expected). Then every headless check and the ENet net checks run there; `tests/tools/run_all_headless.sh [filter...]` runs the whole headless set. Steam, the editor suite (MCP `test_run`) and anything needing a GPU or screenshots still need the user's PC.
- GitHub Actions (`.github/workflows/headless-checks.yml`) runs the headless set and the main net checks on pushes to `main` and on PRs.

## Map Fairness Rules
- No new long sightline onto a spawn or zone, and no new perch.
- Hide things with `lib.CREST` (pent or ridge tops); never raise a top, because that creates perches.
- Holes in buildings must be real openings into a lit interior, never black voids (`openings` check).
- `prop_audit` and `zfight` must stay at 0. The small arena has exactly 2 roof accesses (school and library).

## Git
- Work on a feature branch with conventional commit messages.
- You may push and open PRs without asking. When the work is wrapping up and its checks pass, report that it's ready for testing and wait for the user's go-ahead before merging to main: they may want to add more.
- Never publish a release (Windows and Linux builds with patch notes) without the user's explicit word.
- Every player-facing change adds one short line to `docs/release-notes/unreleased.md` (under **New**, **Changed** or **Fixed**) in the same PR: written for players, US English, no internal names. Skip internal-only changes (tests, CI, tooling, docs). The in-game updater shows only the first 700 characters, so keep lines brief. `tools/release.sh publish` ships that file and starts it over.

## GodotPrompter
- Before implementing any Godot system (movement, cameras, abilities, UI, physics, shaders, etc.), check for a matching `godot-prompter:*` skill and invoke it.
- For new systems or unclear requirements, start with `godot-prompter:godot-grill`; for known changes or bug fixes, go straight to the domain skill (e.g. `player-controller`, `ability-system`, `camera-system`).
- Before building, state the pattern chosen, the alternative rejected, and why. Design decisions are the user's call.
- Full index: `godot-prompter:using-godot-prompter`.

## Skills in the repo
- `.claude/skills/` holds copies of the GodotPrompter, Superpowers and Karpathy-guidelines skills (MIT; licenses in `.claude/skills/LICENSES/`), so cloud sessions load them too. Skills only: no plugin hooks, agents or MCP config.
- There they load under bare names: `godot-grill`, `player-controller`, `brainstorming`, `karpathy-guidelines`. Read any `godot-prompter:<name>` or `superpowers:<name>` reference as `<name>`.
- Sources, versions and how to update: `.claude/skills/README.md`.
