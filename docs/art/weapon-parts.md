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

## Grenade launcher

| Moving part | How it moves | Far |
|---|---|---|
| `Drum` | spins 60 degrees a shot about its axle (on past the two spare chambers in one go); swings out to the left with the crane, 60 degrees about `DrumHinge` | yes |
| `Crane` | the arm the drum turns on; swings out with it | yes |
| `Round` | the can a reload pushes into the top chamber; hidden at rest. Its origin is (0, 0, 0): the reload places it | yes |
| `Latch` | slides back 8 mm to let the drum swing out | |
| `Trigger` | tips back about its top (-12 degrees on x) | |
| `RearSight` | folds down backward about its pin (90 degrees on x) | |
| `Loader` | the cog plate that carries six cans into an empty drum; hidden at rest. Its origin is (0, 0, 0): the reload places it, its cans' bases on its face | yes |
| `SpareCan` | slides back out of its two straps | |

Fixed: `Fixed_Frame`, `Fixed_TopRails`, `Fixed_Barrel`, `Fixed_FrontGrip`, `Fixed_Grip`, `Fixed_Stock`.

The grenade in flight (`grenade.glb`, a tin can bomb) is one piece, one model for everyone.

## Bat

| Moving part | How it moves | Far |
|---|---|---|
| `Blade` | spins freely either way about its bolt (the x axis) in the slot | yes |
| `Tag` | swings about the eye screw in the knob (x and y axes, up to 60 degrees) | |

Fixed: `Fixed_Wood`, `Fixed_Cage`, `Fixed_Nails`, `Fixed_Wire`, `Fixed_Grip`, `Fixed_Eye`.

## Assault rifle

| Moving part | How it moves | Far |
|---|---|---|
| `Mag` | both taped magazines as one: tips forward and drops out of its well | yes |
| `Charge` | the bolt carrier and its handle: slides back 7.5 cm, opening the ejection port | yes |
| `Lens` | the red dot's glass; stays in its frame, the game draws the dot on it | yes |
| `Trigger` | tips back about its top (-12 degrees on x) | |
| `Safety` | the long lever: its tip swings down 14 degrees about the rear pin (x axis) | |
| `MagCatch` | the paddle behind the magazine: tips forward 12 degrees (x axis) | |
| `SightDial` | turns about its axis (x) | |
| `SlingRing` | swings about its lug, along the barrel | |

Fixed: `Fixed_Receiver`, `Fixed_Cover`, `Fixed_Barrel`, `Fixed_Handguard`, `Fixed_Optic`, `Fixed_Grip`, `Fixed_Stock`.
- The launcher's cans: `Round` is the loose one the hand brings in, `Can` the seated one. The game draws a copy of `Can` (`Can0..5`) in every loaded chamber, so chambers still to load are really empty.
- The launcher's two spare chambers hold finds from `junk.glb` (`weapons_py/junk.py`): twelve parts, all at a seated can's origin, +z out of the drum's back. The game puts one of each under `Junk0` and `Junk1` and shows one.
- The draw and the inspect are in `WeaponModel.SHOWS` (played by `GunShow`, on your own gun and on the one others see).
