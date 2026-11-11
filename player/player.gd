class_name Player
extends CharacterBody3D
## A player: a thin root that wires its components together. The host controls this node;
## the owning player's game controls its PlayerInput. netfox calls _rollback_tick for every
## tick, fresh or replayed; it is the only _rollback_tick under this node, so the order of
## the steps below is fixed.

const GROUP: StringName = &"players"

## Team (Magnet only pulls teammates). Set when spawning; the team system comes later.
@export var team: int = 0

@onready var input: PlayerInput = $PlayerInput
@onready var motor: Motor = $Motor
@onready var slots: AbilitySlots = $AbilitySlots
@onready var head: Node3D = $Head
@onready var rollback: RollbackSynchronizer = $RollbackSynchronizer


func _ready() -> void:
	add_to_group(GROUP)
	collision_layer = Motor.L_PLAYER
	collision_mask = Motor.MASK_FULL
	motor.slots = slots
	configure_rollback()


## Tells netfox what to save and rewind and what input to send, from the components' own
## lists (so a new state field only has to be added in one place). Call again after
## changing authority.
func configure_rollback() -> void:
	var state: Array[String] = [":transform", ":velocity"]
	for prop: String in Motor.STATE_PROPS:
		state.append("Motor:" + prop)
	for prop: String in AbilitySlots.STATE_PROPS:
		state.append("AbilitySlots:" + prop)
	var inputs: Array[String] = []
	for prop: String in PlayerInput.INPUT_PROPS:
		inputs.append("PlayerInput:" + prop)
	rollback.state_properties = state
	rollback.input_properties = inputs
	rollback.process_settings()


func _rollback_tick(delta: float, _tick: int, _is_fresh: bool) -> void:
	if slots.tick_pull(motor, delta):
		return  # Magnet: flying to a teammate, nothing else happens
	motor.begin_tick(input, delta)
	slots.tick(input, motor, delta)
	motor.finish_tick(delta)
