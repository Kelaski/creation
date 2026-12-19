class_name DeathStyle
extends RefCounted
## How a kill looks (docs/decisions/2026-12-17-body-animations.md): every weapon has its own death, with
## some chance in it. The host picks one (pick) and Ragdolls sends it; looks only.

enum Kind {
	PLAIN,  ## falls where they stood
	HEAD_POP,  ## the sniper's headshot: the head blows up, the body sways, then drops
	CUT,  ## the sniper anywhere else: in two at the waist, the legs left standing a moment
	BITS,  ## a shotgun up close: blown to bits at once
	BLAST,  ## a grenade: the same, higher, wider and scorched
	LIMB,  ## a shotgun from far: an arm or a leg comes off
	RIDDLED,  ## the rifle: shaken on their feet, the limb that was hit comes off
	HEAD_OFF,  ## the bat to the head: it flies off whole
	HOME_RUN,  ## the bat anywhere else: sent flying until a wall stops them
}

const UPPER: Array[StringName] = [&"head", &"torso", &"arm_r", &"arm_l"]
const LOWER: Array[StringName] = [&"hips", &"leg_r", &"leg_l"]
const LIMBS: Array[StringName] = [&"arm_r", &"arm_l", &"leg_r", &"leg_l"]
const CLOSE: float = 10.0  ## m: the shotgun's full damage (ShotgunStats.pellet_near_dist)
const HEAD_NEAR: float = 0.16  ## m from the bat's aim to the head's middle that count as a head hit
const LIFT: float = 1.6  ## m/s up, on top of the push

var kind: Kind = Kind.PLAIN
var limb: StringName = &""  ## the one that comes off (LIMB, RIDDLED), as Gore.PIECES names it
var push: Vector3 = Vector3.ZERO  ## m/s
var at: Vector3 = Vector3.INF  ## where the hit landed (world); INF: nowhere known


## The death of `v`, killed with `weapon` by `k` (null: nobody); `blast_at`: where the last grenade went off.
static func pick(v: Player, k: Player, weapon: String, head: bool, blast_at: Vector3) -> DeathStyle:
	var s := DeathStyle.new()
	if weapon == "gl":
		s.kind = Kind.BLAST
		s.push = (v.global_position + Vector3.UP - blast_at).normalized() * 6.0
		return s
	if k == null or k == v:
		return s
	var dir: Vector3 = k.motor.aim_dir()
	var eye: Vector3 = k.motor.eye_position()
	var strength: float = 0.0
	match weapon:
		"sniper":
			s.kind = Kind.HEAD_POP if head else Kind.CUT
			strength = 5.0 if head else 5.5
		"shotgun":
			s.kind = Kind.BITS if k.global_position.distance_to(v.global_position) <= CLOSE else Kind.LIMB
			strength = 8.0
		"ar":
			s.kind = Kind.RIDDLED
			strength = 4.0
		"bat":
			s.kind = Kind.HEAD_OFF if _off(eye, dir, v.visuals.bone_at(&"head") + Vector3.UP * 0.09) < HEAD_NEAR else Kind.HOME_RUN
			strength = 6.0 if s.kind == Kind.HEAD_OFF else 21.0
		"thrown":
			strength = 6.0
	if s.kind == Kind.LIMB or s.kind == Kind.RIDDLED:
		var best: float = INF
		for l: StringName in LIMBS:
			var d: float = _off(eye, dir, v.visuals.bone_at(Gore.PIECES[l][1])) * randf_range(0.8, 1.25)
			if d < best:
				best = d
				s.limb = l
	if strength > 0.0:
		s.push = dir.rotated(Vector3.UP, randf_range(-0.2, 0.2)) * strength * randf_range(0.88, 1.15) + Vector3.UP * LIFT * (3.5 if s.kind == Kind.HOME_RUN else 1.0)
	return s


static func _off(eye: Vector3, dir: Vector3, at: Vector3) -> float:
	return (at - eye).slide(dir).length()


## The pieces the body goes down without.
func gone() -> Array[StringName]:
	match kind:
		Kind.HEAD_POP, Kind.HEAD_OFF:
			return [&"head"]
		Kind.CUT:
			return UPPER
		Kind.LIMB, Kind.RIDDLED:
			return [limb]
	return []


## Whether nothing is left to fall.
func instant() -> bool:
	return kind == Kind.BITS or kind == Kind.BLAST
