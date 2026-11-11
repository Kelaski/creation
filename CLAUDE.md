# Project Rules (Godot 4.7.2 - 3D Movement Shooter)

## Project Context
- **Engine:** Godot 4.7.2. Use modern 4.x APIs and Jolt Physics defaults.
- **Genre:** 3D movement shooter.
- **Art Style:** Cartoony and stylized, similar to Team Fortress 2.
- **Gameplay Architecture:** Player abilities are divided into two distinct categories: "active" and "passive".

## Code Style (GDScript)
- Use strict static typing on all variables, parameters, arrays, and return types (`var speed: float = 5.0`).
- Use `@onready` for child node references.
- Use `@export` for designer-tuned values (e.g., jump height, ability cooldowns).
- Prefer composition with small `Node` or `Resource` scripts over deep inheritance trees.
- Connect signals in code (`signal_name.connect(_on_signal_name)`) rather than editor connections when building new scenes via MCP.

## 3D Asset Pipeline (Blender MCP)
- Model assets using the `blender-modeler` and `environment-artist` skills.
- Maintain a stylized, low-noise topology matching the TF2 art style.
- Ensure all origin points are aligned to the grid for modular level generation.
- Append `-col` or `-convcol` to collision meshes in Blender before exporting.
- Export assets as `.glb` files into `res://assets/models/`.

## Godot AI (MCP) Workflow
- Check the Godot editor output/debugger for GDScript parse errors after modifying any `.gd` file.
- Always save modified `.tscn` and `.tres` resources via MCP after editing the SceneTree.
- Never edit `project.godot` directly. Use MCP project setting tools or ask the user to change it.

## GodotPrompter
- Before implementing any Godot system (movement, cameras, abilities, UI, physics, shaders, etc.), check for a matching `godot-prompter:*` skill and invoke it. This applies to subagents too.
- For new systems or unclear requirements, start with `godot-prompter:godot-grill`; for known changes or bug fixes, go straight to the domain skill (e.g. `player-controller`, `ability-system`, `camera-system`).
- Before building, state the pattern chosen, the alternative rejected, and why. Design decisions are the user's call.
- Full index: `godot-prompter:using-godot-prompter`.
