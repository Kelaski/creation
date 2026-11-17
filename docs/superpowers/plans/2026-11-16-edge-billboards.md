# Edge billboards and welcome signs Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the 12 rim facade pieces with solid-based billboards carrying parody ads, and put one "Welcome to Poopville" sign on each map.

**Architecture:** A Blender billboard/sign kit (posts, frame, board, solid base) wrapped in two prop scenes, each with a small typed script that exposes the text and colours and builds `Label3D` text on the board. Arenas swap each `Rim/Facade*` node for an instance at the same spot.

**Tech Stack:** Godot 4.7.2, GDScript (strict typing), godot-ai MCP, Blender MCP.

**Spec:** `docs/decisions/2026-11-16-edge-billboards.md`; still binding: `2026-11-15-city-streets.md`, `2026-11-16-border-fence.md`.

## Global Constraints

- All 12 `Rim/Facade*` nodes replaced (small 2, medium 4, large 6); one per map is the welcome sign (nearest the most-used gate — the gate on the road through the arena centre or busiest junction; state which), the rest are billboards.
- Sign text: `"WELCOME TO POOPVILLE"` from one `@export var city_name: String = "Poopville"` (text built as `"WELCOME TO %s" % city_name.to_upper()`).
- Billboards: short parody ads (≤ ~24 characters headline, optional ≤ ~32 character sub-line), flat TF2 colours, as `Label3D` on the board, readable from the street; slogans are `@export` per instance, every billboard in a map different. Keep the tone silly, not crude beyond the city name.
- Shape: a solid base **≥2.0m tall** spanning the board's width (blocks 0.9m and 1.6m sightlines like the old facade), posts, and a board ~4m tall mounted above the base; board width an `@export` (default 10m; each instance sized to roughly the facade footprint it replaces, ±2m).
- Collision: base, posts and board on `Motor.L_WALL` (2), mask 0 — wall-rideable and mantleable. No collision on text/decor.
- Placement: same rim-band spot and yaw as the facade it replaces (board faces inward toward the city); nothing within 1.2m of the border ring (existing contract check), nothing on roads/sidewalks/gate lines.
- Fairness must still pass props on and off (farthest spawn pairs, zone sightlines, every marker played), plus every spawn walkable out (no boxed-in spawn). No Cover; never move a spawn for the net-check bot.
- `.glb` in `res://assets/models/street/`, wrappers in `res://props/street/`; godot-ai MCP for every `.gd/.tscn` edit; never edit `project.godot`.

## Review Focus

- A billboard that blocks less than the facade it replaced and opens a real spawn line (check the base really covers 0.9m/1.6m along the old facade's span).
- Board-top perches: can a player mantle onto a board top and see/shoot into a spawn that was previously hidden? Report any new high vantage over spawns.
- Text facing the wrong way (mirrored or facing the fence) or unreadable at street distance.
- Rim coverage check still honest with the new footprints.

---

### Task 1: Billboard and welcome-sign kit

**Files:**
- Create: `assets/models/street/{billboard,welcome_sign}.glb` (base + posts + frame + board; `-col`/`-convcol` collision, base centre origin, board facing −Z), `props/street/{billboard,welcome_sign}.tscn`, `props/street/billboard.gd` (`@tool class_name Billboard extends Node3D`: `@export var headline: String`, `@export var subline: String`, `@export var board_color: Color`, `@export var text_color: Color`, `@export var width: float = 10.0` scaling X of the model and collision; builds `Label3D`s on the board), `props/street/welcome_sign.gd` (`@tool class_name WelcomeSign extends Node3D`, `@export var city_name: String = "Poopville"`, same colour/width exports).
- Modify: `tests/headless/street_props_check.gd` — the two props: solid on layer 2 mask 0, base ≥2.0m tall across the width, board above it, text present and facing −Z, width export scales collision, `WelcomeSign` text == "WELCOME TO POOPVILLE".

Skills: `blender-director:blender-director`, `blender-modeler:blender-modeler`, `environment-artist:environment-artist`, `export-pipeline:export-pipeline`, `godot-prompter:assets-pipeline`, `godot-prompter:3d-essentials`

- [ ] RED (extend the check) → model/export → wrappers + scripts → GREEN → lineup render → commit.

### Task 2: Swap facades in all three arenas

**Files:**
- Modify: `maps/arena_{small,medium,large}_01.tscn` — replace each `Rim/Facade*` with a `billboard`/`welcome_sign` instance at its spot and yaw, sized to its footprint; distinct slogans per map.
- Modify: `tests/headless/arena_contract_check.gd` only if a check needs a genuine generic change (say why); add a check that each arena has exactly one `WelcomeSign` under `Rim` and no `Facade*` left.
- Modify: `docs/notes/2026-combat-feel-check.md` (what replaced what, fairness, perches).

Skills: `godot-prompter:3d-essentials`, `godot-prompter:physics-system`, `environment-artist:environment-artist`, `godot-prompter:godot-testing`

- [ ] Swap → two-height spawn/zone probe props on/off + walkability from every marker + check new board-top vantage over spawns → full headless suite, editor suite, `run_net_check.sh lobby small|medium|large` → screenshots (street level at a billboard and at each welcome sign) → commit.

### Task 3: Whole-branch review and fix wave

Skills: `godot-prompter:godot-code-review`
