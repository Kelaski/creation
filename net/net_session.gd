extends Node
## Starting and joining a match (autoload "NetSession"). ENet for now; the Steam peer and lobby
## come with the lobby work. netfox's clock is started by its NetworkEvents autoload once the
## connection is up (netfox/events/enabled), so nothing here calls NetworkTime.start().
##
## Command line (after `--`): --host, --join=<address>, --port=<n> (default 27205).
## With neither, start_from_args() hosts, so running a map from the editor just works.

signal hosted
signal joined
signal failed(reason: String)

const DEFAULT_PORT: int = 27205
const MAX_CLIENTS: int = 9  ## 10 players including the host
## ENet's packet throttle, set on every connection: interval (ms), acceleration, deceleration.
## Deceleration 0 turns the throttle-down off. With ENet's default (2), ordinary RTT jitter on a
## busy machine just after a join looked like congestion: the throttle fell to 2-8 of 32 for a
## whole 5 s epoch and ENet dropped 70-94% of netfox's unreliable packets (inputs and states),
## more in a row than netfox's input redundancy covers, so the host skipped the joiner's ticks
## (measured in Task 8d). netfox's redundancy already deals with real packet loss.
const THROTTLE_INTERVAL_MS: int = 5000
const THROTTLE_ACCELERATION: int = 2
const THROTTLE_DECELERATION: int = 0


## Hosts or joins from the command line. Returns "host" or "join".
func start_from_args() -> String:
	var port: int = DEFAULT_PORT
	var address: String = ""
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = arg.substr(7).to_int()
		elif arg.begins_with("--join="):
			address = arg.substr(7)
	if address != "":
		join(address, port)
		return "join"
	host(port)
	return "host"


func host(port: int) -> Error:
	var peer := ENetMultiplayerPeer.new()
	var err: Error = peer.create_server(port, MAX_CLIENTS)
	if err != OK:
		failed.emit("Couldn't host on port %d (%s)" % [port, error_string(err)])
		return err
	multiplayer.multiplayer_peer = peer  # netfox's NetworkEvents starts NetworkTime from here
	multiplayer.peer_connected.connect(func(id: int) -> void: _tune(peer.get_peer(id)))
	hosted.emit()
	return OK


func join(address: String, port: int) -> Error:
	var peer := ENetMultiplayerPeer.new()
	var err: Error = peer.create_client(address, port)
	if err != OK:
		failed.emit("Couldn't join %s:%d (%s)" % [address, port, error_string(err)])
		return err
	multiplayer.multiplayer_peer = peer
	multiplayer.connected_to_server.connect(_on_connected, CONNECT_ONE_SHOT)
	multiplayer.connection_failed.connect(func() -> void: failed.emit("Couldn't reach %s:%d" % [address, port]), CONNECT_ONE_SHOT)
	return OK


func _on_connected() -> void:
	_tune((multiplayer.multiplayer_peer as ENetMultiplayerPeer).get_peer(1))
	joined.emit()  # netfox's NetworkEvents starts (and syncs) NetworkTime on connection


## ENet's throttle for one connection (see THROTTLE_DECELERATION for why).
func _tune(p: ENetPacketPeer) -> void:
	if p != null:
		p.throttle_configure(THROTTLE_INTERVAL_MS, THROTTLE_ACCELERATION, THROTTLE_DECELERATION)
