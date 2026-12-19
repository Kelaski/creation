extends Node
## A joiner keeps its clock on the server's by timing small messages there and back. When either game
## freezes for a moment (a load), the message under way looks slow, and the clock was pulled off by
## it: up to half a second, for seconds. Also: nothing timed in one match is kept for the next, and
## values netfox has no blend for are still blended to one of the two.
## Run with `tests/tools/run_headless.sh clock_sample_check`.

const RTT: float = 0.08
const SAMPLES: int = 8

var _failed: int = 0


func _ready() -> void:
	_freeze(0.3)
	_freeze(0.9)
	_freeze(1.9)
	_slower_connection()
	_next_match()
	_check(Interpolators.interpolate("a", "b", 0.2) == "a" and Interpolators.interpolate("a", "b", 0.8) == "b", "a value with no blend of its own is one of the two")
	_check(Interpolators.default_apply.call(true, false, 0.2) == true, "...with the default blend too")
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _sync() -> _NetworkTimeSynchronizer:
	var s := _NetworkTimeSynchronizer.new()
	s._sample_buffer = _RingBuffer.new(SAMPLES)
	return s


## A message that took `there` to the server and `back`, `ahead` the server's clock against ours.
func _sample(there: float, back: float, ahead: float = 0.0) -> NetworkClockSample:
	var c := NetworkClockSample.new()
	c.ping_sent = 100.0
	c.ping_received = 100.0 + there + ahead
	c.pong_sent = c.ping_received
	c.pong_received = 100.0 + there + back
	return c


## Both clocks agree; one answer waited out a freeze of `seconds` on this side.
func _freeze(seconds: float) -> void:
	var s: _NetworkTimeSynchronizer = _sync()
	for i: int in SAMPLES - 1:
		s._sample_buffer.push(_sample(RTT / 2.0, RTT / 2.0))
	s._sample_buffer.push(_sample(RTT / 2.0, RTT / 2.0 + seconds))
	var before: float = s.get_time()
	s._discipline_clock()
	var moved: float = s.get_time() - before
	_check(absf(moved) < 0.002, "a %.1f s freeze leaves the clock where it was (moved %+.0f ms)" % [seconds, moved * 1000.0])
	_check(absf(s.rtt - RTT) < 0.005, "...and the ping (%.0f ms)" % (s.rtt * 1000.0))
	s.free()


## The connection itself gets slower: the slow answers are the true ones once no older one is left.
func _slower_connection() -> void:
	var s: _NetworkTimeSynchronizer = _sync()
	for i: int in SAMPLES:
		s._sample_buffer.push(_sample(RTT / 2.0, RTT / 2.0))
	for i: int in SAMPLES:
		s._sample_buffer.push(_sample(0.3, 0.3, 0.08))
	var before: float = s.get_time()
	s._discipline_clock()
	_check(absf(s.rtt - 0.6) < 0.005, "a connection that got slower shows its new ping (%.0f ms)" % (s.rtt * 1000.0))
	_check(s.get_time() - before > 0.008, "...and still moves the clock to the server's (%+.0f ms)" % ((s.get_time() - before) * 1000.0))
	s.free()


func _next_match() -> void:
	var s: _NetworkTimeSynchronizer = _sync()
	s._awaiting_samples[3] = NetworkClockSample.new()
	s._offset = 0.4
	s._rtt = 0.3
	s._rtt_jitter = 0.2
	s.stop()
	_check(s._awaiting_samples.is_empty() and s.rtt == 0.0 and s.rtt_jitter == 0.0 and s.remote_offset == 0.0, "leaving a match forgets its timings")
	s.free()
	NetworkTime._tick = 5000
	NetworkTime._initial_sync_done = true
	NetworkRollback._tick = 5000
	NetworkTime.stop()
	_check(NetworkTime.tick == 0 and not NetworkTime.is_initial_sync_done() and NetworkRollback.tick == 0, "...and its ticks (%d, %d)" % [NetworkTime.tick, NetworkRollback.tick])
