# Vendored Claude Code skills

These skills are copied from Claude Code plugins so that any session that opens
this repo (including cloud sessions) loads them as project skills. Only the
skill folders were copied: no hooks, agents or MCP config. Each source is MIT
licensed; the license texts are in `LICENSES/`.

| Source plugin | Version | Upstream | License |
|---|---|---|---|
| godot-prompter (skillsmith marketplace) | 1.18.0 | github.com/jame581/GodotPrompter | LICENSES/godot-prompter.txt |
| superpowers (superpowers-marketplace) | 7.0.2 | github.com/obra/superpowers | LICENSES/superpowers.txt |
| andrej-karpathy-skills (karpathy-skills) | 1.0.0 | github.com/forrestchang/andrej-karpathy-skills | LICENSES/andrej-karpathy-skills.txt |

As project skills they load under bare names (`godot-grill`, `brainstorming`),
not the plugin-prefixed names (`godot-prompter:godot-grill`,
`superpowers:brainstorming`) that the skill texts sometimes use. Read a
prefixed reference as the bare name.

To update, copy the newer plugin's `skills/*/` folders over these and bump the
version in this table.

## Skills by source

- **godot-prompter:** `2d-essentials`, `3d-essentials`, `ability-system`, `addon-development`, `ai-navigation`, `animation-system`, `assets-pipeline`, `audio-system`, `beehave`, `camera-system`, `component-system`, `csharp-godot`, `csharp-signals`, `dedicated-server`, `dependency-injection`, `dialogue-manager`, `dialogue-system`, `event-bus`, `export-pipeline`, `gdextension`, `gdscript-advanced`, `gdscript-patterns`, `godot-brainstorming`, `godot-code-review`, `godot-debugging`, `godot-grill`, `godot-mentor`, `godot-optimization`, `godot-project-setup`, `godot-testing`, `godot-ui`, `hud-system`, `input-handling`, `inventory-system`, `limboai`, `localization`, `math-essentials`, `mobile-development`, `multiplayer-basics`, `multiplayer-sync`, `multithreading`, `particles-vfx`, `phantom-camera`, `physics-system`, `player-controller`, `popochiu`, `procedural-generation`, `rendering-pipeline`, `resource-pattern`, `responsive-ui`, `save-load`, `scene-organization`, `shader-basics`, `state-machine`, `tween-animation`, `using-godot-prompter`, `web-export`, `web-services`, `xr-development`
- **superpowers:** `brainstorming`, `diagnosing-superpowers`, `dispatching-parallel-agents`, `executing-plans`, `finishing-a-development-branch`, `receiving-code-review`, `requesting-code-review`, `subagent-driven-development`, `systematic-debugging`, `test-driven-development`, `using-git-worktrees`, `using-superpowers`, `verification-before-completion`, `writing-plans`, `writing-skills`
- **andrej-karpathy-skills:** `karpathy-guidelines`
