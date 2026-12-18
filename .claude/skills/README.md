# Vendored Claude Code skills

These skills are copied from Claude Code plugins so that any session that opens
this repo (including cloud sessions) loads them as project skills. Only the
skill folders were copied: no hooks, agents or MCP config. Each source is MIT
licensed; the license texts are in `LICENSES/`.

| Source plugin | Version | Upstream | License |
|---|---|---|---|
| godot-prompter (skillsmith marketplace) | 1.18.1 | github.com/jame581/GodotPrompter | LICENSES/godot-prompter.txt |
| superpowers (superpowers-marketplace) | 7.0.2 | github.com/obra/superpowers | LICENSES/superpowers.txt |
| andrej-karpathy-skills (karpathy-skills) | 1.0.0 | github.com/forrestchang/andrej-karpathy-skills | LICENSES/andrej-karpathy-skills.txt |
| blender-skills (commit 6a3a46f, skills v1.2.0) | 1.2.0 | github.com/EL4CTEO/blender-skills | LICENSES/blender-skills.txt |
| game-agent-skills (commit 646bdca) | 0.2.0 | github.com/TayHD/game-agent-skills | LICENSES/game-agent-skills.txt (MIT-0) |
| blender-agent-studio (commit 3f4fc0a) | - | github.com/ifBars/blender-agent-studio | LICENSES/blender-agent-studio.txt |

As project skills they load under bare names (`godot-grill`, `brainstorming`),
not the plugin-prefixed names (`godot-prompter:godot-grill`,
`superpowers:brainstorming`) that the skill texts sometimes use. Read a
prefixed reference as the bare name.

`blender-export-pipelines` itself is left out, but its `glb_summary()` read-back check was copied into `assets/source/buildings/blockout_py/lib.py` as `glb_summary()` / `check_glb()`, which every generator export calls.

To update, copy the newer plugin's `skills/*/` folders over these and bump the
version in this table.

Pruned 2026-12-06 to cut context use: skills for C#, XR, mobile, web, GDExtension, third-party addons, subagents and exports were removed because this project doesn't use them. Copy them back from the plugins if needed.

## Which skill when

At the start of a task find its row and load every skill in it, once per task, before the first edit.
Load none that don't fit. `docs/decisions/` and CLAUDE.md win over anything a skill says.

| Task | Load, in this order |
|---|---|
| New system, or an open design question | `godot-grill` (instead of `brainstorming`), then stop until keter answers; then the matching Godot skill below |
| Bug or playtest issue | `systematic-debugging`, then the matching Godot skill, or `godot-debugging` |
| Fix or feature in code | `test-driven-development` (the failing check in `tests/headless/` first), `karpathy-guidelines`, the matching Godot skill |
| First-person guns: hold, reload, recoil, sway, bob, sprint pose | `first-person-weapon-animation`; `docs/art/weapon-parts.md` for what moves |
| Player clips others see | `blender-core`, `blender-animation-workflow` (how it should look), `blender-animation` (the API, `loop_check.py`), `animation-system` for the AnimationTree; `blender-character-rigging` only when the rig or weights change |
| Camera effects | `camera-system`, with `first-person-weapon-animation` when the gun moves too. No whole-game hit-stop |
| Guns, ability props, hand-made models | `blender-core`, `blender-hardsurface-modeling`, `blender-asset-qa`, `asset-optimization`\* before export |
| Buildings and street props | `blender-core`, `environment-artist`\*; `blender-director`\* first when the asset takes several steps |
| Movement | `player-controller`, `physics-system` |
| Netcode | `multiplayer-sync`, `multiplayer-basics` (netfox rollback here, not `MultiplayerSynchronizer`) |
| HUD and menus | `hud-system` or `godot-ui`, `responsive-ui` |
| Effects, shaders, sound | `particles-vfx`, `shader-basics`, `audio-system` |
| Slow frames | `godot-optimization`, `rendering-pipeline` |
| Before saying done, fixed or passing | `verification-before-completion` |
| Wrapping up a PR | `finishing-a-development-branch` (merging waits for keter) |

\* Account skills: they come with the claude.ai account, not this repo, and load as `name:name`
(`environment-artist:environment-artist`). Without them, use the `blender-*` skills here.

- **Same skill twice in the list** (`godot-grill` and `godot-prompter:godot-grill`): load one, the bare name.
- **Plugins on the PC:** `godot-prompter`, `superpowers` and `andrej-karpathy-skills` are on. The others installed there are switched off; leave them off.
- **Superpowers' startup note** says to load a skill at a 1% chance. Here the table decides.
- **Skip:** `blender-modeler` (older than Blender 4.1), `uv-workflow`, `texture-workflow` and `export-pipeline` (the generators do that), `writing-plans` and `executing-plans` for small changes, `deep-research`, office and document skills, and `/code-review` and `simplify` unless keter asks.
- **MCP tools:** `godot-ai` for scenes, scripts and resources, `blender` for live Blender. Run `tools/open_apps.ps1` first (CLAUDE.md).

## Skills by source

- **godot-prompter:** `3d-essentials`, `ability-system`, `addon-development`, `ai-navigation`, `animation-system`, `assets-pipeline`, `audio-system`, `camera-system`, `component-system`, `dedicated-server`, `dependency-injection`, `dialogue-system`, `event-bus`, `gdscript-advanced`, `gdscript-patterns`, `godot-code-review`, `godot-debugging`, `godot-grill`, `godot-optimization`, `godot-project-setup`, `godot-testing`, `godot-ui`, `hud-system`, `input-handling`, `inventory-system`, `math-essentials`, `multiplayer-basics`, `multiplayer-sync`, `multithreading`, `particles-vfx`, `physics-system`, `player-controller`, `procedural-generation`, `rendering-pipeline`, `resource-pattern`, `responsive-ui`, `save-load`, `scene-organization`, `shader-basics`, `state-machine`, `tween-animation`, `using-godot-prompter`
- **superpowers:** `brainstorming`, `executing-plans`, `finishing-a-development-branch`, `receiving-code-review`, `requesting-code-review`, `systematic-debugging`, `test-driven-development`, `using-git-worktrees`, `verification-before-completion`, `writing-plans`
- **andrej-karpathy-skills:** `karpathy-guidelines`
- **blender-skills:** `blender-core`, `blender-asset-qa`, `blender-hardsurface-modeling`, `blender-character-rigging`, `blender-animation`
- **game-agent-skills:** `first-person-weapon-animation`
- **blender-agent-studio:** `blender-animation-workflow`

## blender-skills notes

Added 2026-12-08: 5 of the upstream 28 skills, each read in full, with no network calls (the only subprocess is `blender-core/scripts/run_in_blender.py` starting a local Blender, plus `wslpath` on WSL). The `scripts/_bpyx.py` copies are identical, as upstream ships them. Local edits: `blender-core/SKILL.md`'s routing table lists only the vendored skills plus the account skills this project uses; `blender-asset-qa/scripts/qa_check.py` adds up to 5 sample spots (`at`) to each z-fighting / back-to-back entry.

Left out on purpose: Unity/Unreal/Roblox/web export and optimization (`blender-export-pipelines`, `blender-game-optimization`), render-only looks that don't reach Godot (`blender-stylized-npr`, `blender-time-of-day`, `blender-weather-fx`, `blender-lighting-lookdev`, `blender-rendering`), texture workflows the vertex-color generators don't use (`blender-pbr-materials`, `blender-texturing`, `blender-texture-baking`, `blender-retopology-uv`), Geometry Nodes and terrain (`blender-geometry-nodes`, `blender-environment-kits`), conventions that clash with ours (`blender-scene-setup`), the chained playbooks that need the missing skills (`blender-workflow-recipes`), and work the game has no use for yet (`blender-sculpting`, `blender-clothing`, `blender-hair-grooming`, `blender-facial-shapekeys`, `blender-simulation`, `blender-video-editing`, `blender-addon-development`, `blender-pipeline-automation`).

`blender-export-pipelines` itself is left out, but its `glb_summary()` read-back check was copied into `assets/source/buildings/blockout_py/lib.py` as `glb_summary()` / `check_glb()`, which every generator export calls.

To update, copy the newer `skills/<name>/` folders over these, re-apply the routing-table edit, and read the diff for network calls before committing.

## Animation skills notes

Added 2026-12-15 (keter picked both). Each skill's files were read in full. Both are adapted, so don't copy a newer version over them: read the upstream diff and carry over what fits.

- `first-person-weapon-animation` (one file, text only) was written for Unreal with a full first-person body. Rewritten around `WeaponModel`, `ViewModel` and `ViewHands`. Kept: gun-first order, reload anatomy, procedural layers, the bob clock lesson, feel-bug method. Left out: the Unreal rig, sockets and export steps, finger checks (our hands are balls), and the review page, blind critics and stamps.
- `blender-animation-workflow` is one skill of a plugin; the plugin, its MCP server and its Blender addon are not used. Left out: the Mixamo workflow and its import script (player clips are keyframed, `2026-12-08-player-animations`), the shared agent guidance (`astra-workflow.md`, it overlaps CLAUDE.md), and the sitting, first-person hand and clothing parts.
