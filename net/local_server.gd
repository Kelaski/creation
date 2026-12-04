extends RefCounted
## The host's game side of a server in its own process on the same PC
## (docs/decisions/2026-12-02-local-server.md): starts this game's own executable headless with
## --server, with a fresh owner token, and closes it again.
##
## The server closes itself when its owner (this game) leaves, and when its owner never arrives;
## stop() only makes sure, by ending the process if it is still up after that.

const TOKEN_BYTES: int = 16
const LOG_PATH: String = "user://local_server.log"  ## the server's own output, by default

var pid: int = -1
## Where the server writes its output (Main's --server-log; the checks give each game its own, so
## they never overwrite the player's).
var log_path: String = LOG_PATH
var token: String = ""


## Starts the server: this game joins it on `port` (ENet, this PC only). Friends come through Steam
## (`dual_port` 0: the server starts Steam and takes this account's Steam connections), or through
## ENet on `dual_port` (the stand-in for Steam in the headless checks). Returns OK, or an error when
## the process could not be started.
func start(port: int, dual_port: int) -> Error:
	stop()
	token = Crypto.new().generate_random_bytes(TOKEN_BYTES).hex_encode()
	var args: PackedStringArray = []
	if OS.has_feature("editor"):  # run from the editor binary: it must be told which project
		args.append_array(["--path", ProjectSettings.globalize_path("res://")])
	args.append_array(["--headless", "--log-file", ProjectSettings.globalize_path(log_path), "--",
			"--server", "--port=%d" % port, "--owner-token=" + token,
			"--dual-port=%d" % dual_port if dual_port > 0 else "--steam"])
	pid = OS.create_process(OS.get_executable_path(), args)
	if pid <= 0:
		pid = -1
		return ERR_CANT_CREATE
	return OK


func running() -> bool:
	return pid > 0 and OS.is_process_running(pid)


## Ends the server process if it is still running (only ever the one this started).
func stop() -> void:
	if running():
		OS.kill(pid)
	pid = -1
