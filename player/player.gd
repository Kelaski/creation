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
@onready var head: PlayerCamera = $Head
@onready var visuals: PlayerVisuals = $Visuals
@onready var events: PlayerEvents = $PlayerEvents
@onready var rollback: RollbackSynchronizer = $RollbackSynchronizer


func _ready() -> void:
	add_to_group(GROUP)
	collision_layer = Motor.L_PLAYER
	collision_mask = Motor.MASK_FULL
	motor.slots = slots
	events.bind(motor, slots)
	events.landed.connect(head.on_landed)
	events.landed.connect(visuals.on_landed)
	events.crouch_changed.connect(visuals.set_crouched)
	configure_rollback()
	refresh_owner()


## Camera, mouse and body visibility for whoever controls this player's input. Call after
## changing PlayerInput's authority.
func refresh_owner() -> void:
	var local: bool = input.is_multiplayer_authority()
	head.setup(self, local)
	visuals.setup(local)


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
