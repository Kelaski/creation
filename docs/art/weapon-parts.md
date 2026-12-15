# Weapon parts, for animating

keter, 2026-12-15: "make sure every part is categorized and labeled, so for animations they know what would move".

- Every rebuilt gun (`assets/models/weapons/<id>.glb`, its `.blend` in `assets/source/weapons/`) is split into named parts.
- **`Fixed_*`** never moves on its own. **Any other name is a moving part**, with its origin where it really hinges or slides from.
- Each part carries two custom properties, in Blender and in Godot (`get_meta("extras")`): `category` (`moving` or `fixed`) and `moves` (how it moves, or what it is).
- `WeaponModel.pose()` moves any part by name: add a track with that name to `RELOAD`, `CYCLE` or `FULL` in `player/weapon_model.gd`.
- The gun others see (`world/<id>.glb`) keeps only the parts marked "far"; the rest is one `Body`.
- The list lives in `PART_INFO` in each gun's generator (`assets/source/weapons/weapons_py/<id>.py`); a piece filed under an unlisted part stops the build. Checked by `weapon_model_check`.
- Axes: the barrel points along -z, up is +y, right is +x.

## Sniper

| Moving part | How it moves | Far |
|---|---|---|
| `Bolt` | turns up 65 degrees about the barrel's line, then slides back 8 cm | yes |
| `Round` | the round a reload pushes into the port; hidden at rest | yes |
| `Mag` | drops straight down out of its well | yes |
| `Trigger` | tips back about its top (-12 degrees on x) | |
| `BipodLegL`, `BipodLegR` | swing down about the axle (+80 degrees on x; splay 15 degrees on z, left leg negative) | |
| `BipodStrap` | holds the folded legs; hide it when they swing out | |
| `ScopeDialTop` | turns about its upright axis | |
| `SpareRound1` to `3` | lift up out of their loops | |

Fixed: `Fixed_Frame`, `Fixed_Grip`, `Fixed_Handguard`, `Fixed_Receiver`, `Fixed_Barrel`, `Fixed_Scope`, `Fixed_Stock`.

## Shotgun

| Moving part | How it moves | Far |
|---|---|---|
| `Pump` | slides back 9 cm along the magazine tube, its action bars with it | yes |
| `Shell` | the shell a reload pushes into the loading port; hidden at rest | yes |
| `Bolt` | slides back up to 7 cm with the pump, opening the ejection port | |
| `Trigger` | tips back about its top (-12 degrees on x) | |
| `Safety` | pushes across 4 mm | |
| `SlingRing` | swings about its lug, along the barrel | |
| `SpareShell1` to `4` | lift up out of their loops | |

Fixed: `Fixed_Receiver`, `Fixed_Barrel`, `Fixed_MagTube`, `Fixed_HeatShield`, `Fixed_ShellHolder`, `Fixed_Stock`.

## Still to come

The launcher, bat and rifle get the same split in their own rounds.
