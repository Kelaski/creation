extends Node
class_name _RollbackHistoryTransmitter

var root: Node
var enable_input_broadcast: bool = true
var full_state_interval: int
var diff_ack_interval: int

# Provided externally by RBS
var _state_history: _PropertyHistoryBuffer
var _input_history: _PropertyHistoryBuffer
var _visibility_filter: PeerVisibilityFilter

var _state_property_config: _PropertyConfig
var _input_property_config: _PropertyConfig

var _property_cache: PropertyCache
var _skipset: _Set

# Collaborators
var _input_encoder: _RedundantHistoryEncoder
var _full_state_encoder: _SnapshotHistoryEncoder
var _diff_state_encoder: _DiffHistoryEncoder

# State
var _ackd_state: Dictionary = {}
var _next_full_state_tick: int
var _next_diff_ack_tick: int

var _earliest_input_tick: int
var _latest_state_tick: int
## [creation patch] The newest state tick received from each sender: a state for an older tick
## arrived late (out of order, as Steam's unreliable messages may) and is dropped, as ENet's
## unreliable ordered mode would.
var _received_state_tick: Dictionary[int, int] = {}
## [creation patch] See RollbackSynchronizer.other_peers_state_interval.
var other_peers_state_interval: int = 1
## [creation patch] See RollbackSynchronizer.view_state_properties.
var view_state_paths: Array[String] = []
## [creation patch] See RollbackSynchronizer.owner_state_interval and owner_plain_states.
var owner_state_interval: int = 1
var owner_plain_states: bool = false
## [creation patch] See RollbackSynchronizer.prediction_close.
var prediction_close: Callable = Callable()

var _is_predicted_tick: bool
var _is_initialized: bool

# [creation patch] True once a state arrives that differs from what this peer had predicted for its
# tick (or that it had no prediction for). Read and cleared by take_state_mismatch().
var _state_mismatch: bool = true

## [creation patch] On a client, carry each newest state received for a node it does not simulate
## (no owned input) forward over the ticks after it that only hold copies of an older state: netfox
## records such copies while the node waits for its next state, and used to refresh them by replaying
## those ticks every loop, which RollbackSynchronizer.replay_only_on_mismatch no longer does. A tick
## that differs from the one before (this client changed the node there, e.g. opened a door) and every
## tick after it are left alone.
static var refresh_predicted_copies: bool = false

# Signals
signal _on_transmit_state(state: Dictionary, tick: int)

static var _logger: NetfoxLogger = NetfoxLogger._for_netfox("RollbackHistoryTransmitter")

func get_earliest_input_tick() -> int:
	return _earliest_input_tick

func get_latest_state_tick() -> int:
	return _latest_state_tick

## [creation patch] Whether a state differing from this peer's prediction arrived since the last call.
func take_state_mismatch() -> bool:
	var m := _state_mismatch
	_state_mismatch = false
	return m

## [creation patch] Notes whether the authoritative `actual` state for `tick` matches what this peer
## had predicted (`predicted`, null if it had none).
func _check_prediction(predicted: _PropertySnapshot, actual: _PropertySnapshot) -> void:
	if predicted == null:
		_state_mismatch = true
	elif not predicted.equals(actual):
		# See RollbackSynchronizer.prediction_close
		if not prediction_close.is_valid() or not prediction_close.call(predicted._snapshot, actual._snapshot):
			_state_mismatch = true

## [creation patch] See refresh_predicted_copies. `before` is what the history held at `tick`
## before the state arrived; `actual` is the state.
func _refresh_copies(tick: int, before: _PropertySnapshot, actual: _PropertySnapshot) -> void:
	if not refresh_predicted_copies or before == null or tick != _latest_state_tick 			or not _get_owned_input_props().is_empty() or multiplayer.is_server():
		return
	_carry_forward(tick, before, actual, NetworkTime.tick)

## [creation patch] Puts `actual` on each tick after `tick` (up to `until`) that holds `before`,
## stopping at the first that does not.
func _carry_forward(tick: int, before: _PropertySnapshot, actual: _PropertySnapshot, until: int) -> void:
	var t := tick + 1
	while t <= until and _state_history.has(t):
		if not _state_history.get_snapshot(t).equals(before):
			break
		_state_history.set_snapshot(t, actual)
		t += 1

## [creation patch] See _received_state_tick: false for a state older than one already received.
## The same tick again is taken: the host re-sends a tick it re-simulated (a late input).
func _take_state_tick(sender: int, tick: int) -> bool:
	if tick < _received_state_tick.get(sender, -1):
		return false
	_received_state_tick[sender] = tick
	return true

func set_predicted_tick(p_is_predicted_tick) -> void:
	_is_predicted_tick = p_is_predicted_tick

func sync_settings(p_root: Node, p_enable_input_broadcast: bool, p_full_state_interval: int, p_diff_ack_interval: int) -> void:
	root = p_root
	enable_input_broadcast = p_enable_input_broadcast
	full_state_interval = p_full_state_interval
	diff_ack_interval = p_diff_ack_interval

func configure(
		p_state_history: _PropertyHistoryBuffer, p_input_history: _PropertyHistoryBuffer,
		p_state_property_config: _PropertyConfig, p_input_property_config: _PropertyConfig,
		p_visibility_filter: PeerVisibilityFilter,
		p_property_cache: PropertyCache,
		p_skipset: _Set
	) -> void:
	_state_history = p_state_history
	_input_history = p_input_history
	_state_property_config = p_state_property_config
	_input_property_config = p_input_property_config
	_visibility_filter = p_visibility_filter
	_property_cache = p_property_cache
	_skipset = p_skipset

	_input_encoder = _RedundantHistoryEncoder.new(_input_history, _property_cache)
	_full_state_encoder = _SnapshotHistoryEncoder.new(_state_history, _property_cache)
	_diff_state_encoder = _DiffHistoryEncoder.new(_state_history, _property_cache)

	_is_initialized = true

	reset()

func reset() -> void:
	_ackd_state.clear()
	_received_state_tick.clear()
	_latest_state_tick = NetworkTime.tick - 1
	_earliest_input_tick = NetworkTime.tick
	_next_full_state_tick = NetworkTime.tick
	_next_diff_ack_tick = NetworkTime.tick

	# Scatter full state sends, so not all nodes send at the same tick
	if is_inside_tree():
		_next_full_state_tick += hash(root.get_path()) % maxi(1, full_state_interval)
		_next_diff_ack_tick += hash(root.get_path()) % maxi(1, diff_ack_interval)
	else:
		_next_full_state_tick += hash(root.name) % maxi(1, full_state_interval)
		_next_diff_ack_tick += hash(root.name) % maxi(1, diff_ack_interval)

	_diff_state_encoder.add_properties(_state_property_config.get_properties())
	_full_state_encoder.set_properties(_get_owned_state_props())
	_input_encoder.set_properties(_get_owned_input_props())

func conclude_tick_loop() -> void:
	_earliest_input_tick = NetworkTime.tick

func transmit_input(tick: int) -> void:
	if not _get_owned_input_props().is_empty():
		var input_tick: int = tick + NetworkRollback.input_delay
		var input_data := _input_encoder.encode(input_tick, _get_owned_input_props())
		var state_owning_peer := root.get_multiplayer_authority()
		NetworkRollback.register_input_submission(root, tick)

		if enable_input_broadcast:
			for peer in _visibility_filter.get_rpc_target_peers():
				_submit_input.rpc_id(peer, input_tick, input_data)
		elif state_owning_peer != multiplayer.get_unique_id():
			_submit_input.rpc_id(state_owning_peer, input_tick, input_data)

func transmit_state(tick: int) -> void:
	if _get_owned_state_props().is_empty():
		# We don't own state, don't transmit anything
		return

	# PATCH(creation, see docs/notes/netfox-api.md): a tick we never recorded state for (a peer's
	# input arrived for a tick before this node existed) would go out with every value null.
	if not _state_history.has(tick):
		return

	if _is_predicted_tick and not _input_property_config.get_properties().is_empty():
		# Don't transmit anything if we're predicting
		# EXCEPT when we're running inputless
		return

	# Include properties we own
	# [creation patch] The values just recorded for this tick are taken from the history, not read
	# from the node again: record_state ran right before this, and reading a packed component
	# (PackedState) packs it a second time (~100 us per simulated player per tick on the server).
	var full_state := _PropertySnapshot.new()
	var recorded := _state_history.get_snapshot(tick)

	for property in _get_owned_state_props():
		if _should_broadcast(property, tick):
			var path := property.to_string()
			full_state.set_value(path, recorded.get_value(path) if recorded.has(path) else property.get_value())

	_on_transmit_state.emit(full_state, tick)

	# No properties to send?
	if full_state.is_empty():
		return

	_latest_state_tick = max(_latest_state_tick, tick)

	var is_sending_diffs := NetworkRollback.enable_diff_states
	var is_full_state_tick := not is_sending_diffs or (full_state_interval > 0 and tick > _next_full_state_tick)

	var off_tick := other_peers_state_interval > 1 and posmod(tick, other_peers_state_interval) != 0

	# [creation patch] View states: everyone but the input's owner gets view_state_paths only (on
	# on ticks); the owner gets the full or diff state, every tick.
	if not view_state_paths.is_empty():
		var input_owner := _input_owner()
		if not off_tick:
			# The recorded state where there is one (what the owner gets too), else the node's
			var view_data: Array = []
			for path in view_state_paths:
				if recorded.has(path):
					view_data.append(recorded.get_value(path))
				else:
					view_data.append(_property_cache.get_entry(path).get_value())
			for peer in _visibility_filter.get_visible_peers():
				if peer != input_owner:
					_submit_view_state.rpc_id(peer, view_data, tick)
		if input_owner > 0 and input_owner in _visibility_filter.get_visible_peers():
			if owner_plain_states:
				if owner_state_interval <= 1 or posmod(tick, owner_state_interval) == 0:
					_submit_plain_state.rpc_id(input_owner, _full_state_encoder.encode(tick, _get_owned_state_props()), tick)
			elif is_full_state_tick or not _send_diff_state(tick, input_owner):
				_send_full_state(tick, input_owner)
		if is_full_state_tick and is_sending_diffs:
			_next_full_state_tick = tick + full_state_interval
		return

	# [creation patch] Off ticks go only to the input's owner (other_peers_state_interval)
	if off_tick:
		var owner := _input_owner()
		if owner <= 0 or not owner in _visibility_filter.get_visible_peers():
			return
		if is_full_state_tick or not _send_diff_state(tick, owner):
			_send_full_state(tick, owner)
		return

	if is_full_state_tick:
		# Broadcast new full state
		for peer in _visibility_filter.get_rpc_target_peers():
			_send_full_state(tick, peer)

		# Adjust next full state if sending diffs
		if is_sending_diffs:
			_next_full_state_tick = tick + full_state_interval
	else:
		# Send diffs to each peer
		for peer in _visibility_filter.get_visible_peers():
			if not _send_diff_state(tick, peer):
				_send_full_state(tick, peer)

## [creation patch] (moved out of transmit_state) Sends `peer` the diff from the state it last
## acknowledged; false when a full state is needed instead (nothing acknowledged, or all changed).
func _send_diff_state(tick: int, peer: int) -> bool:
	var reference_tick := _ackd_state.get(peer, -1) as int
	if reference_tick < 0 or not _state_history.has(reference_tick):
		# Peer hasn't ack'd any tick, or we don't have the ack'd tick
		return false

	# Prepare diff
	var diff_state_data := _diff_state_encoder.encode(tick, reference_tick, _get_owned_state_props())

	if _diff_state_encoder.get_full_snapshot().size() == _diff_state_encoder.get_encoded_snapshot().size():
		# State is completely different, send full state
		return false

	# Send only diff
	_submit_diff_state.rpc_id(peer, diff_state_data, tick, reference_tick)

	# Push metrics
	NetworkPerformance.push_full_state(_diff_state_encoder.get_full_snapshot())
	NetworkPerformance.push_sent_state(_diff_state_encoder.get_encoded_snapshot())
	return true

## [creation patch] The peer that owns this node's input (0: none, or it is ours).
func _input_owner() -> int:
	for property in _input_property_config.get_properties():
		var owner: int = property.node.get_multiplayer_authority()
		if owner != multiplayer.get_unique_id():
			return owner
	return 0

func _should_broadcast(property: PropertyEntry, tick: int) -> bool:
	# Only broadcast if we've simulated the node
	# NOTE: _can_simulate checks mutations, but to override _skipset
	# we check first
	if NetworkRollback.is_mutated(property.node, tick - 1):
		return true
	if _skipset.has(property.node):
		return false
	if NetworkRollback.is_rollback_aware(property.node):
		return NetworkRollback.is_simulated(property.node)

	# Node is not rollback-aware, broadcast updates only if we own it
	return property.node.is_multiplayer_authority()

func _send_full_state(tick: int, peer: int = 0) -> void:
	var full_state_snapshot := _state_history.get_snapshot(tick).as_dictionary()
	var full_state_data := _full_state_encoder.encode(tick, _get_owned_state_props())

	_submit_full_state.rpc_id(peer, full_state_data, tick)

	if peer <= 0:
		NetworkPerformance.push_full_state_broadcast(full_state_snapshot)
		NetworkPerformance.push_sent_state_broadcast(full_state_snapshot)
	else:
		NetworkPerformance.push_full_state(full_state_snapshot)
		NetworkPerformance.push_sent_state(full_state_snapshot)

func _notification(what):
	if what == NOTIFICATION_PREDELETE:
		NetworkRollback.free_input_submission_data_for(root)

@rpc("any_peer", "unreliable", "call_remote")
func _submit_input(tick: int, data: Array) -> void:
	if not is_inside_tree():
		return  # [creation patch] out of the tree (a player being taken out): no multiplayer to ask
	if not _is_initialized:
		# Settings not processed yet
		return

	var sender := multiplayer.get_remote_sender_id()
	var snapshots := _input_encoder.decode(data, _input_property_config.get_properties_owned_by(sender))
	var earliest_received_input = _input_encoder.apply(tick, snapshots, sender)
	if earliest_received_input >= 0:
		_earliest_input_tick = mini(_earliest_input_tick, earliest_received_input)
		NetworkRollback.register_input_submission(root, tick)

# `serialized_state` is a serialized _PropertySnapshot
@rpc("any_peer", "unreliable_ordered", "call_remote")
func _submit_full_state(data: Array, tick: int) -> void:
	var sender := _take_full_state(data, tick)
	if sender > 0 and NetworkRollback.enable_diff_states:
		_ack_full_state.rpc_id(sender, tick)

## [creation patch] A full state that is not acknowledged (owner_plain_states).
@rpc("any_peer", "unreliable_ordered", "call_remote")
func _submit_plain_state(data: Array, tick: int) -> void:
	_take_full_state(data, tick)

## [creation patch] (moved out of _submit_full_state) Puts a received full state into the history.
## Returns its sender, or 0 when it was not taken.
func _take_full_state(data: Array, tick: int) -> int:
	if not is_inside_tree():
		return 0  # [creation patch] out of the tree (a player being taken out): no multiplayer to ask
	if not _is_initialized:
		# Settings not processed yet
		return 0

	var sender := multiplayer.get_remote_sender_id()
	if not _take_state_tick(sender, tick):
		return 0
	var snapshot := _full_state_encoder.decode(data, _state_property_config.get_properties_owned_by(sender))
	var predicted: _PropertySnapshot = _state_history.get_snapshot(tick) if _state_history.has(tick) else null
	if not _full_state_encoder.apply(tick, snapshot, sender):
		# Invalid data
		return 0
	var actual: _PropertySnapshot = _state_history.get_snapshot(tick)
	_check_prediction(predicted, actual)

	_latest_state_tick = tick
	_refresh_copies(tick, predicted, actual)
	return sender

# State is a serialized _PropertySnapshot (Dictionary[String, Variant])
@rpc("any_peer", "unreliable_ordered", "call_remote")
func _submit_diff_state(data: PackedByteArray, tick: int, reference_tick: int) -> void:
	if not is_inside_tree():
		return  # [creation patch] out of the tree (a player being taken out): no multiplayer to ask
	if not _is_initialized:
		# Settings not processed yet
		return

	var sender = multiplayer.get_remote_sender_id()
	if not _take_state_tick(sender, tick):
		return
	var diff_snapshot := _diff_state_encoder.decode(data, _state_property_config.get_properties_owned_by(sender))
	var predicted: _PropertySnapshot = _state_history.get_snapshot(tick) if _state_history.has(tick) else null
	if not _diff_state_encoder.apply(tick, diff_snapshot, reference_tick, sender):
		# Invalid data
		return
	# The state for `tick` is the reference's with the diff on top (an empty diff leaves the history
	# at `tick` as it was, so read the reference, not the history)
	var actual: _PropertySnapshot = null
	if _state_history.has(reference_tick):
		actual = _state_history.get_snapshot(reference_tick).merge(diff_snapshot)
		_check_prediction(predicted, actual)
		_state_history.set_snapshot(tick, actual)  # an empty diff left the tick's old (predicted) state
	else:
		_state_mismatch = true

	_latest_state_tick = tick
	if actual != null:
		_refresh_copies(tick, predicted, actual)

	if NetworkRollback.enable_diff_states:
		if diff_ack_interval > 0 and tick > _next_diff_ack_tick:
			_ack_diff_state.rpc_id(sender, tick)
			_next_diff_ack_tick = tick + diff_ack_interval

## [creation patch] A view state (see view_state_paths): the values of view_state_paths for `tick`,
## in that order. It becomes this tick's whole history snapshot: only those properties are set on
## the node (this game draws it and does not simulate it).
@rpc("any_peer", "unreliable_ordered", "call_remote")
func _submit_view_state(data: Array, tick: int) -> void:
	if not is_inside_tree():
		return
	if not _is_initialized or data.size() != view_state_paths.size():
		return
	var sender := multiplayer.get_remote_sender_id()
	if not _take_state_tick(sender, tick):
		return
	if tick < NetworkRollback.history_start:
		return
	var snapshot := _PropertySnapshot.new()
	for i in range(data.size()):
		snapshot.set_value(view_state_paths[i], data[i])
	snapshot.sanitize(sender, _property_cache)
	if snapshot.is_empty():
		return
	var predicted: _PropertySnapshot = _state_history.get_snapshot(tick) if _state_history.has(tick) else null
	_state_history.set_snapshot(tick, snapshot)
	_latest_state_tick = tick
	_refresh_copies(tick, predicted, snapshot)

@rpc("any_peer", "reliable", "call_remote")
func _ack_full_state(tick: int) -> void:
	if not is_inside_tree():
		return  # [creation patch] out of the tree (a player being taken out): no multiplayer to ask
	var sender_id := multiplayer.get_remote_sender_id()
	_ackd_state[sender_id] = tick

	_logger.trace("Peer %d ack'd full state for tick %d", [sender_id, tick])

@rpc("any_peer", "unreliable_ordered", "call_remote")
func _ack_diff_state(tick: int) -> void:
	if not is_inside_tree():
		return  # [creation patch] out of the tree (a player being taken out): no multiplayer to ask
	var sender_id := multiplayer.get_remote_sender_id()
	_ackd_state[sender_id] = tick

	_logger.trace("Peer %d ack'd diff state for tick %d", [sender_id, tick])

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
