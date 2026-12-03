extends RefCounted
class_name _RollbackHistoryRecorder

# Provided externally by RBS
var _state_history: _PropertyHistoryBuffer
var _input_history: _PropertyHistoryBuffer

var _state_property_config: _PropertyConfig
var _input_property_config: _PropertyConfig

var _property_cache: PropertyCache

var _latest_state_tick: int
var _skipset: _Set

# [creation patch] Reusing an idle node's state (RollbackSynchronizer.reuse_idle_states): the
# snapshots last applied in this rollback loop. Applying the same snapshot again changes nothing
# while nothing else touched the node, so apply_tick skips it; invalidate() forgets them.
var reuse_idle_states: bool = false
var _applied_state: _PropertySnapshot = null
var _applied_input: _PropertySnapshot = null

func configure(
		p_state_history: _PropertyHistoryBuffer, p_input_history: _PropertyHistoryBuffer,
		p_state_property_config: _PropertyConfig, p_input_property_config: _PropertyConfig,
		p_property_cache: PropertyCache,
		p_skipset: _Set
	) -> void:
	_state_history = p_state_history
	_input_history = p_input_history
	_state_property_config = p_state_property_config
	_input_property_config = p_input_property_config
	_property_cache = p_property_cache
	_skipset = p_skipset

func set_latest_state_tick(p_latest_state_tick: int) -> void:
	_latest_state_tick = p_latest_state_tick

func apply_state(tick: int) -> void:
	# Apply state for tick
	var state = _state_history.get_history(tick)
	state.apply(_property_cache)
	invalidate()

## [creation patch] Forgets the snapshots last applied: the next apply_tick applies in full.
func invalidate() -> void:
	_applied_state = null
	_applied_input = null

func apply_display_state() -> void:
	apply_state(NetworkRollback.display_tick)

func apply_tick(tick: int) -> void:
	var state := _state_history.get_history(tick)
	var input := _input_history.get_history(tick)

	# [creation patch] see reuse_idle_states
	if not reuse_idle_states:
		state.apply(_property_cache)
		input.apply(_property_cache)
		return
	if state != _applied_state:
		state.apply(_property_cache)
		_applied_state = state
	if input != _applied_input:
		input.apply(_property_cache)
		_applied_input = input

func trim_history() -> void:
	# Trim history
	_state_history.trim()
	_input_history.trim()

func record_input(tick: int) -> void:
	# Record input
	if not _get_recorded_input_props().is_empty():
		var input = _PropertySnapshot.extract(_get_recorded_input_props())
		var input_tick: int = tick + NetworkRollback.input_delay
		_input_history.set_snapshot(input_tick, input)

func record_state(tick: int) -> void:
	# Record state for specified tick ( current + 1 )
	# Check if any of the managed nodes were mutated
	var is_mutated := _get_recorded_state_props().any(func(pe):
		return NetworkRollback.is_mutated(pe.node, tick - 1))

	var record_state := _PropertySnapshot.extract(_get_state_props_to_record(tick))
	if record_state.size():
		var merge_state := _state_history.get_history(tick - 1)
		_state_history.set_snapshot(tick, merge_state.merge(record_state))

## [creation patch] Records the state for `tick` of a node nothing changed in the tick before it (not
## simulated, not mutated): its values are still the ones applied from the previous tick's history,
## so that snapshot is kept for this tick too instead of packing the same values again.
func record_idle_state(tick: int) -> void:
	if not _should_record_tick(tick):
		return
	var previous := _state_history.get_history(tick - 1)
	if previous.is_empty():
		record_state(tick)
		return
	_state_history.set_snapshot(tick, previous)

func _should_record_tick(tick: int) -> bool:
	if _get_recorded_state_props().is_empty():
		# Don't record tick if there's no props to record
		return false

	if _get_recorded_state_props().any(func(pe):
		return NetworkRollback.is_mutated(pe.node, tick - 1)):
		# If there's any node that was mutated, there's something to record
		return true

	# Otherwise, record only if we don't have authoritative state for the tick
	return tick > _latest_state_tick

func _get_state_props_to_record(tick: int) -> Array[PropertyEntry]:
	if not _should_record_tick(tick):
		return []
	if _skipset.is_empty():
		return _get_recorded_state_props()

	return _get_recorded_state_props().filter(func(pe): return _should_record_property(pe, tick))

func _should_record_property(property_entry: PropertyEntry, tick: int) -> bool:
	if NetworkRollback.is_mutated(property_entry.node, tick - 1):
		return true
	if _skipset.has(property_entry.node):
		return false
	return true

# =============================================================================
# Shared utils, extract later

func _get_recorded_state_props() -> Array[PropertyEntry]:
	return _state_property_config.get_properties()

func _get_owned_state_props() -> Array[PropertyEntry]:
	return _state_property_config.get_owned_properties()

func _get_recorded_input_props() -> Array[PropertyEntry]:
	return _input_property_config.get_owned_properties()

func _get_owned_input_props() -> Array[PropertyEntry]:
	return _input_property_config.get_owned_properties()
