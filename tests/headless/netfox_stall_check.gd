extends Node
## A long frame (a load, a hitch) that netfox takes for a pause must leave its ticks on the server's
## clock. Its pause handling re-anchored the tick to the reference clock but not the stepping clock the
## ticks follow, so whatever that clock was off by (it runs up to 25% fast or slow to track the server)
## times the stall stayed in the ticks for good: a 1.85 s stall at 5% fast left the owner's game
## 97 ms behind the server for the whole match (its inputs all arrived that late).
## Run with `tests/tools/run_headless.sh netfox_stall_check`.

const PORT: int = 27461
const STALL_MS: int = 1300
const TOLERANCE_S: float = 0.02  ## two ticks at 128 Hz, plus a frame's slack
const SETTLE_FRAMES: int = 10
const CONVERGE_MS: int = 1500  ## real time for netfox's clock to reach the server's again (25% a second)

var _failed: int = 0


var _deadline: int = 0  ## real time (frames run faster than real time, so game timers would fire early)


func _process(_delta: float) -> void:
	if Time.get_ticks_msec() > _deadline:
		print("TEST FAIL: timed out")
		get_tree().quit(1)


func _ready() -> void:
	_deadline = Time.get_ticks_msec() + 30000
	await _run()
	multiplayer.multiplayer_peer = null
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


## How far netfox's tick runs from the reference clock (negative: behind), in seconds.
func _offset() -> float:
	return NetworkTime.time - NetworkTimeSynchronizer.get_time()


func _frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame


## Real time, not game time (the checks run frames faster than real time).
func _real_ms(ms: int) -> void:
	var end: int = Time.get_ticks_msec() + ms
	while Time.get_ticks_msec() < end:
		await get_tree().process_frame


func _run() -> void:
	var peer := ENetMultiplayerPeer.new()
	_check(peer.create_server(PORT) == OK, "hosting")
	multiplayer.multiplayer_peer = peer  # netfox's NetworkEvents starts NetworkTime
	var t: int = 0
	while not NetworkTime._is_active() and t < 300:
		await get_tree().process_frame
		t += 1
	_check(NetworkTime._is_active(), "NetworkTime runs")
	await _frames(SETTLE_FRAMES)
	_check(absf(_offset()) < TOLERANCE_S, "before any stall the tick is on the clock (%+.0f ms)" % (_offset() * 1000.0))
	for stretch: float in [1.1, 0.9]:
		# The clock was being stretched when the frame stalled (as it is while tracking the server).
		NetworkTime._clock_stretch_factor = stretch
		OS.delay_msec(STALL_MS)
		await _real_ms(CONVERGE_MS)
		_check(absf(_offset()) < TOLERANCE_S, "after a %d ms stall with the clock at x%.1f the tick is still on the server's clock (%+.0f ms)" % [STALL_MS, stretch, _offset() * 1000.0])
