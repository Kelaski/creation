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

Pruned 2026-12-06 to cut context use: skills for C#, XR, mobile, web, GDExtension, third-party addons, subagents and exports were removed because this project doesn't use them. Copy them back from the plugins if needed.

## Skills by source

- **godot-prompter:** `3d-essentials`, `ability-system`, `addon-development`, `ai-navigation`, `animation-system`, `assets-pipeline`, `audio-system`, `camera-system`, `component-system`, `dedicated-server`, `dependency-injection`, `dialogue-system`, `event-bus`, `gdscript-advanced`, `gdscript-patterns`, `godot-code-review`, `godot-debugging`, `godot-grill`, `godot-optimization`, `godot-project-setup`, `godot-testing`, `godot-ui`, `hud-system`, `input-handling`, `inventory-system`, `math-essentials`, `multiplayer-basics`, `multiplayer-sync`, `multithreading`, `particles-vfx`, `physics-system`, `player-controller`, `procedural-generation`, `rendering-pipeline`, `resource-pattern`, `responsive-ui`, `save-load`, `scene-organization`, `shader-basics`, `state-machine`, `tween-animation`, `using-godot-prompter`
- **superpowers:** `brainstorming`, `executing-plans`, `finishing-a-development-branch`, `receiving-code-review`, `requesting-code-review`, `systematic-debugging`, `test-driven-development`, `using-git-worktrees`, `verification-before-completion`, `writing-plans`
- **andrej-karpathy-skills:** `karpathy-guidelines`
