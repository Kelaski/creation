extends RefCounted
class_name _HistoryBuffer

# Maps ticks (int) to arbitrary data
var _buffer: Dictionary = {}

# [creation patch] No tick in the buffer is older than this, so trim() walks only the ticks that go
# instead of listing every key each tick.
var _oldest: int = 0

func get_snapshot(tick: int):
	if _buffer.has(tick):
		return _buffer[tick]
	else:
		return null

func set_snapshot(tick: int, data):
	if _buffer.is_empty() or tick < _oldest:
		_oldest = tick
	_buffer[tick] = data

func get_buffer() -> Dictionary:
	return _buffer

func get_earliest_tick() -> int:
	return _buffer.keys().min()

func get_latest_tick() -> int:
	return _buffer.keys().max()

func get_closest_tick(tick: int) -> int:
	if _buffer.has(tick):
		return tick

	if _buffer.is_empty():
		return -1

	# [creation patch] Almost always the one asked for is a tick or two back: no need to list them all
	for back in range(1, 9):
		if _buffer.has(tick - back):
			return tick - back

	var earliest_tick = get_earliest_tick()
	if tick < earliest_tick:
		return earliest_tick

	var latest_tick = get_latest_tick()
	if tick > latest_tick:
		return latest_tick

	return _buffer.keys() \
		.filter(func (key): return key < tick) \
		.max()

func get_history(tick: int):
	var closest_tick = get_closest_tick(tick)
	return _buffer.get(closest_tick)

func trim(earliest_tick_to_keep: int):
	if earliest_tick_to_keep <= _oldest:
		return
	if earliest_tick_to_keep - _oldest <= _buffer.size():
		for tick in range(_oldest, earliest_tick_to_keep):
			_buffer.erase(tick)
	else:
		for tick in _buffer.keys():
			if tick < earliest_tick_to_keep:
				_buffer.erase(tick)
	_oldest = earliest_tick_to_keep

func clear():
	_buffer.clear()

func size() -> int:
	return _buffer.size()

func is_empty() -> bool:
	return _buffer.is_empty()

func has(tick) -> bool:
	return _buffer.has(tick)

func ticks() -> Array:
	return _buffer.keys()

func erase(tick):
	_buffer.erase(tick)
