extends Node
## Starting and joining a match (autoload "NetSession"), over ENet (host / join: the flags, every
## headless check) or Steam (host_steam / join_steam: a Steam lobby, then GodotSteam's
## SteamMultiplayerPeer through Steam's relay). Every Steam call goes through `steam`
## (SteamLobbies). netfox's clock is started by its NetworkEvents autoload once the connection is
## up (netfox/events/enabled), so nothing here calls NetworkTime.start().
##
## Joining goes through a handshake on SceneMultiplayer's authentication (the same for any
## MultiplayerPeer, ENet or Steam), so a peer is "connected" (peer_connected, connected_to_server)
## only once it is through:
##   joiner -> host  {"version": GameVersion, "name": player_name}
##   host -> joiner  {"reject": reason} (and drops it), or {"phase": int, "settings": Dictionary}
##   joiner          handshake(phase, settings); gets ready (loads the map...), then finish_join()
##   joiner -> host  {"ready": true}; both complete the authentication
##
## Command line (after `--`): --host, --join=<address>, --port=<n> (default 27205).
## With neither, start_from_args() hosts, so running a map from the editor just works.

signal hosted
signal joined
signal failed(reason: String)
## Joiner: the host let us in, in this lobby phase with these settings. Call finish_join() once
## ready for it (auto_finish does so at once).
signal handshake(phase: int, settings: Dictionary)
## Joiner: we were turned away or kicked (with the host's reason), or lost the host.
signal disconnected(reason: String)
## Host: a joiner's clock has synced (NetworkTime.after_client_sync); see is_synced().
signal peer_synced(id: int)
## host_steam_lobby(): our Steam lobby exists, with no connection of ours on it yet (the server
## process the host's game starts takes its friends' connections).
signal lobby_ready

const DEFAULT_PORT: int = 27205
const MAX_CLIENTS: int = 9  ## 10 players including the host
## Seconds either side waits for the handshake to finish before dropping the connection. A
## joiner finishes once its map is loaded, so a mid-match join's load must fit.
const AUTH_TIMEOUT: float = 15.0
## Non-ENet peers (Steam): seconds the host waits after a reject or kick before dropping the
## peer, so the reason gets there. ENet waits for its reliable queue instead.
const DROP_FALLBACK_S: float = 0.5
const MAX_NAME_LENGTH: int = 32
const LOST_HOST: String = "Lost connection to the host"
const LOBBY_FULL: String = "The lobby is full."
const BANNED: String = "The host has banned you from their games."
const NOT_A_MEMBER: String = "Join the host's lobby to play."
## A server's local side (DualPeer) admits only its owner's game; everyone else comes through Steam.
const LOCAL_SIDE_OWNER_ONLY: String = "Join this game through Steam."
## The owner's game of a Steam server process: how often it sends the server its lobby's members.
const MEMBER_RELAY_S: float = 0.25
const LOCAL_ADDRESS: String = "127.0.0.1"
## Host, Steam: a joiner Steam doesn't list as a lobby member yet is checked again every
## MEMBER_RETRY_S, for up to MEMBER_WAIT_S (well inside AUTH_TIMEOUT), before it is turned away.
const MEMBER_RETRY_S: float = 0.25
const MEMBER_WAIT_S: float = 3.0
## A reason from the host (reject, kick) is shown to the player: sanitized, at most this long.
const MAX_REASON_LENGTH: int = 120
## ENet's packet throttle, set on every connection: interval (ms), acceleration, deceleration.
## Deceleration 0 turns the throttle-down off. With ENet's default (2), ordinary RTT jitter on a
## busy machine just after a join looked like congestion: the throttle fell to 2-8 of 32 for a
## whole 5 s epoch and ENet dropped 70-94% of netfox's unreliable packets (inputs and states),
## more in a row than netfox's input redundancy covers, so the host skipped the joiner's ticks
## (measured in Task 8d). netfox's redundancy already deals with real packet loss.
const THROTTLE_INTERVAL_MS: int = 5000
const THROTTLE_ACCELERATION: int = 2
const THROTTLE_DECELERATION: int = 0
## Steam: send every message at once. By default Steam holds small messages up to its Nagle time
## (5 ms) to batch them, which delays and bunches netfox's per-tick input and state packets: the
## other player's moves then arrive unevenly (see RemoteView).
const STEAM_NO_NAGLE: bool = true
## The server process's Steam side does batch (2026-12-03, docs/decisions/2026-12-03-steam-sending.md):
## it sends a state per player per joiner every tick, and one packet each costs a header each. Its
## messages wait for the end of each frame's tick loop, then go out together (_flush_steam), so
## nothing waits on the Nagle timer.
const STEAM_SERVER_NAGLE: bool = true
## The server process's Steam send rate per joiner, bytes/s (Steam's SendRateMin and SendRateMax,
## which Valve says to set to the same value for now; Steam's default is 256 KB/s). Measured in the
## 6-player crowd run: ~60 KB/s per joiner. This leaves room for bursts (a join's full states,
## busy fights) and bigger lobbies without Steam holding messages back (the F3 send queue).
const STEAM_SERVER_SEND_RATE: int = 512 * 1024

## Host: returns [phase: int, settings: Dictionary] for a joiner's handshake reply. Unset, the
## reply is phase 0 with no settings. Lobby sets it.
var phase_provider: Callable
## Joiner: the name sent in the handshake (the host may use another, e.g. the Steam name).
var player_name: String = "Player"
## Joiner: the version sent in the handshake. Only tests change it.
var game_version: String = GameVersion.current()
## Joiner: call finish_join() as soon as handshake arrives (the flag path, headless checks). Main
## turns it off and finishes once the map is loaded.
var auto_finish: bool = true
## Host: the name each joiner gave in its handshake, by peer id.
var peer_names: Dictionary[int, String] = {}
## Host: each joiner's Steam id, for its avatar (0: unknown). Over Steam, the Steam peer's lookup;
## the owner's game (it joins a server process over ENet on this PC) is trusted with the one its
## hello claims; anyone else's claim is ignored.
var peer_steam_ids: Dictionary[int, int] = {}
## Joiner: the Steam id our hello claims; -1: ours from Steam (0 without it). Tests set it.
var steam_self_id: int = -1
## Host: joiners admitted at most (the handshake turns the next one away). Tests lower it.
var max_clients: int = MAX_CLIENTS
## Host: Steam ids turned away at the door (the host's ban list; Lobby sets it).
var banned_ids: Dictionary[int, bool] = {}
## Host, checks only: also take a Steam id from the hello of a joiner that did not come over Steam
## (ENet has none of its own).
var trust_claimed_ids: bool = false
## Steam: lobbies, names, invites. Unavailable headless or without Steam running.
var steam: SteamLobbies = SteamLobbies.new()
## This player's party (inactive without Steam): docs/decisions/2026-12-08-bans-quickplay-parties.md
var party: Party = Party.new()
## A server with no player and the host's own game (docs/decisions/2026-12-02-local-server.md):
## the same secret on both command lines (--owner-token=). The joiner sends it in its hello; the
## host records the first joiner that matches as owner_peer (Lobby gives it the host's controls).
## Empty: no owner.
var owner_token: String = ""
## Host: the joiner that sent owner_token (0: none yet, or it left).
var owner_peer: int = 0

var _synced: Dictionary[int, bool] = {}  ## host: joiners whose clocks have synced, this session
var _greeted: Dictionary[int, bool] = {}  ## host: joiners that passed the version check
var _turned_away: Dictionary[int, bool] = {}  ## host: joiners rejected, waiting to be dropped
var _checking: Dictionary[int, bool] = {}  ## host, Steam: joiners whose lobby membership is being rechecked
var _joining: bool = false  ## the last start was join() (the joiner handlers below stay connected)
var _got_phase: bool = false  ## joiner: this join's handshake reply arrived (later ones ignored)
var _awaiting_finish: bool = false  ## joiner: handshake received, finish_join() not yet called
var _left: bool = true  ## joiner: disconnected already emitted for this join
var _unreachable: String = ""  ## joiner: the failure message if the host can't be reached
var _steam_transport: bool = false  ## the current connection is a Steam one
var _steam_pending: bool = false  ## a host_steam / join_steam is waiting on Steam's lobby
var _lobby_only: bool = false  ## the pending create is host_steam_lobby()'s: no peer of ours on it
var _hosts_lobby: bool = false  ## we made the Steam lobby we are in (mirror_lobby writes to it)
var _keep_lobby: bool = false  ## join_local(): a fresh connection, the same Steam lobby
## Server process taking Steam connections for its owner's game (host_local_steam): who is in the
## lobby comes from the owner's game (_net_members), as this process is not in it.
var _relay_members: bool = false
var _relayed_members: PackedInt64Array = []
## The owner's game of such a server: sends it the lobby's members (every MEMBER_RELAY_S).
var _sends_members: bool = false
var _sent_members: PackedInt64Array = []
var _relay_s: float = 0.0
## Server process: its Steam side, flushed after every tick loop (STEAM_SERVER_NAGLE).
var _steam_side: SteamMultiplayerPeer = null


func _ready() -> void:
	BackgroundRun.setup(get_window())  # test copies: no mouse grab, off screen, muted
	# Recorded here for the whole session: a joiner's clock syncs while the host may still be in
	# the lobby, before any map exists to hear it.
	NetworkTime.after_client_sync.connect(_on_client_synced)
	NetworkTime.after_tick_loop.connect(_flush_steam)
	party.name = &"Party"
	add_child(party)
	start_steam()


## Turns Steam on and listens to its lobbies (once). A headless game skips Steam unless
## `headless_too` (the two-PC Steam checks). True if Steam is up.
func start_steam(headless_too: bool = false) -> bool:
	if steam.created.is_connected(_on_steam_created):
		return true
	if not steam.init(headless_too):
		return false
	party.setup(SteamPartyApi.new(steam))
	steam.created.connect(_on_steam_created)
	steam.joined.connect(_on_steam_joined)
	steam.failed.connect(_on_steam_failed)
	return true


func _process(delta: float) -> void:
	if not _sends_members:
		return
	_relay_s += delta
	if _relay_s < MEMBER_RELAY_S or multiplayer.multiplayer_peer is OfflineMultiplayerPeer:
		return
	_relay_s = 0.0
	if multiplayer.get_unique_id() == 1 or not 1 in multiplayer.get_peers():
		return  # not in (yet): the handshake comes first
	var ids: PackedInt64Array = steam.playing_member_ids()  # friends only: those the game lets in
	if ids != _sent_members:
		_sent_members = ids
		_net_members.rpc_id(1, ids)


## Server process taking Steam connections: the lobby's members, from its owner's game only.
@rpc("any_peer", "call_remote", "reliable")
func _net_members(ids: PackedInt64Array) -> void:
	if multiplayer.is_server() and _relay_members and owner_peer != 0 \
			and multiplayer.get_remote_sender_id() == owner_peer:
		_relayed_members = ids


## Whether the current connection runs over Steam (false over ENet or offline).
func is_steam() -> bool:
	return _steam_transport


## Host: whether peer `id`'s clock has synced (the host's own always has). Only the host records
## syncs, so elsewhere this is false for other peers.
func is_synced(id: int) -> bool:
	return id == 1 or _synced.has(id)


func _on_client_synced(id: int) -> void:
	_synced[id] = true
	peer_synced.emit(id)


## Hosts or joins from the command line. Returns "host" or "join".
func start_from_args() -> String:
	var port: int = DEFAULT_PORT
	var address: String = ""
	var dual_port: int = 0
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = arg.substr(7).to_int()
		elif arg.begins_with("--join="):
			address = arg.substr(7)
		elif arg.begins_with("--dual-port="):
			dual_port = arg.substr(12).to_int()
	if address != "":
		join(address, port)
		return "join"
	if dual_port > 0:
		host_dual(port, dual_port)
	else:
		host(port)
	return "host"


func host(port: int) -> Error:
	leave()
	var peer := ENetMultiplayerPeer.new()
	# One slot past the most joiners (MAX_CLIENTS, or one more on a server with no player): the
	# handshake turns the extra one away with a reason (max_clients).
	var err: Error = peer.create_server(port, MAX_CLIENTS + 1)
	if err != OK:
		failed.emit("Couldn't host on port %d (%s)" % [port, error_string(err)])
		return err
	_start_host(peer)
	return OK


## Training (docs/decisions/2026-12-11-training-lobby-news.md): the player's own game, with no Steam
## and nobody else. A real server, as netfox's clock needs one, but on this PC's loopback only, on a
## free port, and refusing every connection.
func host_training() -> Error:
	leave()
	var peer := ENetMultiplayerPeer.new()
	peer.set_bind_ip(LOCAL_ADDRESS)
	var err: Error = peer.create_server(0, 1)
	if err != OK:
		failed.emit("Couldn't start Training (%s)" % error_string(err))
		return err
	peer.refuse_new_connections = true
	_start_host(peer)
	return OK


## Prototype of a server process's connection (docs/decisions/2026-12-02-local-server.md): one
## DualPeer listening on two ENet ports, the second standing in for Steam. Joiners may come
## through either. Run with --dual-port=<n> (net_check's "combat-dual" mode).
func host_dual(port: int, dual_port: int) -> Error:
	leave()
	var a := ENetMultiplayerPeer.new()
	a.set_bind_ip(LOCAL_ADDRESS)  # the local side: this PC only (its owner's game)
	var b := ENetMultiplayerPeer.new()
	for pair: Array in [[a, port], [b, dual_port]]:
		var err: Error = (pair[0] as ENetMultiplayerPeer).create_server(pair[1] as int, MAX_CLIENTS + 1)
		if err != OK:
			a.close()
			b.close()
			failed.emit("Couldn't host on port %d (%s)" % [pair[1], error_string(err)])
			return err
	_start_host(DualPeer.new(a, b))
	return OK


## A server process the host's game started (Main --server --steam): its friends come through
## Steam, to this account's Steam id (the host's game opens no Steam connection of its own), and
## the host's game through ENet on this PC only. Who is in the Steam lobby comes from the owner's
## game, which made the lobby. failed says why Steam could not be used.
func host_local_steam(port: int) -> Error:
	leave()
	if not steam.init(true):
		failed.emit.call_deferred("the server couldn't start Steam (%s)" % steam.error())
		return ERR_UNAVAILABLE
	var a := ENetMultiplayerPeer.new()
	a.set_bind_ip(LOCAL_ADDRESS)
	var err: Error = a.create_server(port, MAX_CLIENTS + 1)
	if err != OK:
		failed.emit.call_deferred("the server couldn't listen on port %d (%s)" % [port, error_string(err)])
		return err
	for config: int in [Steam.NETWORKING_CONFIG_SEND_RATE_MIN, Steam.NETWORKING_CONFIG_SEND_RATE_MAX]:
		if not Steam.setGlobalConfigValueInt32(config, STEAM_SERVER_SEND_RATE):
			push_warning("Steam send rate not set (config %d): Steam's default (256 KB/s) applies" % config)
	var b := SteamMultiplayerPeer.new()
	b.no_nagle = not STEAM_SERVER_NAGLE
	var serr: int = b.create_host(0)
	if serr != OK:
		a.close()
		failed.emit.call_deferred("the server couldn't take Steam connections (%s)" % error_string(serr))
		return ERR_CANT_CREATE
	_relay_members = true
	_relayed_members = []
	_start_host(DualPeer.new(a, b))
	_steam_side = b if STEAM_SERVER_NAGLE else null
	return OK


## Server process: sends what this frame's ticks queued on the Steam side, one flush per joiner
## (see STEAM_SERVER_NAGLE).
func _flush_steam() -> void:
	if _steam_side == null:
		return
	var dual := multiplayer.multiplayer_peer as DualPeer
	if dual == null:
		return
	for id: int in multiplayer.get_peers():
		if dual.owner_of(id) != _steam_side:
			continue
		var p: SteamPacketPeer = _steam_side.get_peer(id)
		if p != null:
			Steam.flushMessagesOnConnection(p.get_connection_handle())


## The host's game, hosting with a separate server: creates the Steam lobby (privacy as in
## host_steam) and holds it, with no connection of its own on it; lobby_ready or failed follows.
## Then start the server and join_local() it.
func host_steam_lobby(privacy: int) -> Error:
	var err: Error = host_steam(privacy)
	_lobby_only = err == OK
	return err


## Joins the server process on this PC (as its owner, with owner_token), staying in our Steam
## lobby; while connected, sends the server the lobby's members.
func join_local(port: int) -> Error:
	_keep_lobby = true
	var err: Error = join(LOCAL_ADDRESS, port)
	_keep_lobby = false
	_sends_members = err == OK and _hosts_lobby
	_sent_members = []
	return err


## Hosts over Steam: creates a Steam lobby with this privacy (Lobby's: 0 invite only, 1 friends
## only, 2 public), then hosts on it. hosted or failed follows.
func host_steam(privacy: int) -> Error:
	leave()
	if not steam.available():
		failed.emit.call_deferred(steam.error())
		return ERR_UNAVAILABLE
	_steam_pending = true
	steam.create(privacy, MAX_CLIENTS + 1)
	return OK


## Joins a Steam lobby (browser, invite, "Join Game"); then the host, over Steam's relay. joined
## (or disconnected) or failed follows.
func join_steam(lobby_id: int) -> Error:
	leave()
	if not steam.available():
		failed.emit.call_deferred(steam.error())
		return ERR_UNAVAILABLE
	_steam_pending = true
	steam.join(lobby_id)
	return OK


## Drops the connection (ENet or Steam) and leaves the Steam lobby; a create or join still
## waiting on Steam is canceled. Nothing is emitted.
func leave() -> void:
	_steam_pending = false
	_steam_transport = false
	_left = true
	_awaiting_finish = false
	_relay_members = false
	_sends_members = false
	_steam_side = null
	banned_ids.clear()
	if not _keep_lobby:
		_lobby_only = false
		_hosts_lobby = false
		steam.leave()
	var peer: MultiplayerPeer = multiplayer.multiplayer_peer
	if peer != null and not peer is OfflineMultiplayerPeer:
		peer.close()
		multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	# netfox stops its clock only when the server drops us, not when we leave: stop it here, or the
	# next connection's NetworkTime.start() is refused ("already in use") and keeps this game's
	# tick, so every snapshot from a new server is "older than 128 frames" (a gray screen).
	NetworkTime.stop()


## Host, Steam: what the server browser shows about our lobby, and who may join it. Ignored
## unless we host over Steam.
func mirror_lobby(mode: String, status: String, privacy: int) -> void:
	if not _hosts_lobby:
		return
	steam.set_lobby_data("mode", mode)
	steam.set_lobby_data("status", status)
	steam.set_privacy(privacy)


func _on_steam_created(_lobby_id: int) -> void:
	if not _steam_pending:
		return
	_steam_pending = false
	_hosts_lobby = true
	if _lobby_only:
		lobby_ready.emit()
		return
	var peer := SteamMultiplayerPeer.new()
	peer.no_nagle = STEAM_NO_NAGLE
	var err: int = peer.create_host(0)
	if err != OK:
		steam.leave()
		failed.emit("Couldn't start hosting over Steam (%s)" % error_string(err))
		return
	_steam_transport = true
	_start_host(peer)


func _on_steam_joined(_lobby_id: int, owner: int) -> void:
	if not _steam_pending:
		return
	_steam_pending = false
	var peer := SteamMultiplayerPeer.new()
	peer.no_nagle = STEAM_NO_NAGLE
	var err: int = peer.create_client(owner, 0)
	if err != OK:
		steam.leave()
		failed.emit("Couldn't connect to the host over Steam (%s)" % error_string(err))
		return
	_steam_transport = true
	_start_join(peer, "Couldn't reach the host over Steam")


func _on_steam_failed(reason: String) -> void:
	if not _steam_pending:
		return
	_steam_pending = false
	failed.emit(reason)


## Host, any transport: a fresh session's bookkeeping and the handshake, then the peer goes live.
func _start_host(peer: MultiplayerPeer) -> void:
	_joining = false
	peer_names.clear()
	peer_steam_ids.clear()
	_synced.clear()
	_greeted.clear()
	_checking.clear()
	_turned_away.clear()
	owner_peer = 0
	var mp := _scene_multiplayer()
	mp.auth_callback = _on_auth_host
	mp.auth_timeout = AUTH_TIMEOUT
	_connect_once(mp.peer_authenticating, _tune)
	_connect_once(mp.peer_authentication_failed, _forget)
	_connect_once(mp.peer_disconnected, _forget)
	# Joiners talk only to the server (inputs go to it alone), so it relays nothing between them nor
	# announces them to each other: a Steam joiner can't take that ("add peer" errors on joining).
	# It can only change with no live peer (the offline one counts as live).
	if mp.server_relay:
		mp.multiplayer_peer = null
		mp.server_relay = false
	multiplayer.multiplayer_peer = peer  # netfox's NetworkEvents starts NetworkTime from here
	hosted.emit()


func join(address: String, port: int) -> Error:
	leave()
	var peer := ENetMultiplayerPeer.new()
	var err: Error = peer.create_client(address, port)
	if err != OK:
		failed.emit("Couldn't join %s:%d (%s)" % [address, port, error_string(err)])
		return err
	_start_join(peer, "Couldn't reach %s:%d" % [address, port])
	return OK


## Joiner, any transport: this join's state and the handshake, then the peer goes live.
## `unreachable` is the failure message if the host never answers.
func _start_join(peer: MultiplayerPeer, unreachable: String) -> void:
	_joining = true
	_got_phase = false
	_awaiting_finish = false
	_left = false
	_unreachable = unreachable
	var mp := _scene_multiplayer()
	mp.auth_callback = _on_auth_joiner
	mp.auth_timeout = AUTH_TIMEOUT
	_connect_once(mp.peer_authenticating, _on_joiner_authenticating)
	_connect_once(mp.peer_authentication_failed, _on_joiner_auth_failed)
	_connect_once(mp.server_disconnected, _on_server_disconnected)
	_connect_once(mp.connected_to_server, _on_connected)
	_connect_once(mp.connection_failed, _on_connection_failed)
	multiplayer.multiplayer_peer = peer


## Joiner: ready to play (map loaded); tells the host and finishes the handshake.
func finish_join() -> void:
	if not _awaiting_finish:
		return
	_awaiting_finish = false
	var mp := _scene_multiplayer()
	mp.send_auth(1, var_to_bytes({"ready": true}))
	mp.complete_auth(1)


## Host: drops a joiner, telling them why (one still in the handshake is turned away).
func kick(id: int, reason: String) -> void:
	if not multiplayer.is_server():
		return
	if id in _scene_multiplayer().get_authenticating_peers():
		if not _turned_away.has(id):
			_turn_away(id, reason)
	elif id in multiplayer.get_peers():
		_rejected.rpc_id(id, reason)
		_drop(id)


## Joiner: the host kicked us.
@rpc("authority", "call_remote", "reliable")
func _rejected(reason: String) -> void:
	_leave(reason, true)


## Host: a joiner's handshake message (hello or ready).
func _on_auth_host(id: int, data: PackedByteArray) -> void:
	if _turned_away.has(id):
		return
	var msg: Variant = bytes_to_var(data)
	if not msg is Dictionary:
		_turn_away(id, "Bad handshake")
		return
	var d: Dictionary = msg
	if d.has("version"):
		if str(d["version"]) != GameVersion.current():
			_turn_away(id, "Different game version (host has %s)" % GameVersion.current())
			return
		if _checking.has(id):
			return  # a repeated hello while its membership check runs
		# Joiners in the room, those past this check and still loading, and those whose Steam
		# membership is still being checked count against the cap.
		if multiplayer.get_peers().size() + _greeted.size() + _checking.size() >= max_clients:
			_turn_away(id, LOBBY_FULL)
			return
		# Anyone who knows our Steam id can connect to the Steam peer; only lobby members (who got
		# past its privacy and member limit) may play.
		var dual := multiplayer.multiplayer_peer as DualPeer
		if dual != null and dual.owner_of(id) == dual.local_side() \
				and (owner_token == "" or owner_peer != 0 or str(d.get("owner", "")) != owner_token):
			_turn_away(id, LOCAL_SIDE_OWNER_ONLY)
			return
		if _over_steam(id) and not _is_lobby_member(id):
			if not await _await_membership(id):
				return  # turned away, or gone meanwhile
		peer_names[id] = _steam_name(id, str(d.get("name", ""))) if _over_steam(id) \
				else str(d.get("name", "")).left(MAX_NAME_LENGTH)
		if owner_token != "" and owner_peer == 0 and str(d.get("owner", "")) == owner_token:
			owner_peer = id
		var looked_up: SteamMultiplayerPeer = _steam_peer_for(id)
		peer_steam_ids[id] = steam_id_for(looked_up.get_steam_id_for_peer_id(id) if looked_up != null else 0,
				owner_peer == id or (trust_claimed_ids and looked_up == null), d.get("steam_id", 0))
		if owner_peer != id and banned_ids.has(peer_steam_ids[id]):
			peer_names.erase(id)
			peer_steam_ids.erase(id)
			_turn_away(id, BANNED)
			return
		_greeted[id] = true
		var reply: Array = phase_provider.call() if phase_provider.is_valid() else [0, {}]
		_send_auth(id, {"phase": reply[0] as int, "settings": reply[1] as Dictionary})
	elif d.get("ready", false) == true and _greeted.has(id):
		_greeted.erase(id)
		_scene_multiplayer().complete_auth(id)
	else:
		_turn_away(id, "Bad handshake")


## Host, Steam: Steam's member list can lag a joiner's connection, so a joiner not listed yet is
## checked again every MEMBER_RETRY_S for up to MEMBER_WAIT_S, holding its place in _checking.
## True once it is a member; false if it never is (turned away) or it left or was turned away
## meanwhile (then nothing is left to do).
func _await_membership(id: int) -> bool:
	_checking[id] = true
	var mp := _scene_multiplayer()
	var waited: float = 0.0
	while waited < MEMBER_WAIT_S:
		await get_tree().create_timer(MEMBER_RETRY_S).timeout
		waited += MEMBER_RETRY_S
		if not _checking.has(id) or not id in mp.get_authenticating_peers():
			_checking.erase(id)
			return false
		if _is_lobby_member(id):
			_checking.erase(id)
			return true
	_turn_away(id, NOT_A_MEMBER)
	return false


## Host: whether joiner `id` came over Steam (everyone does on a Steam host; on a server process,
## those through its Steam side).
func _over_steam(id: int) -> bool:
	return _steam_transport or _steam_peer_for(id) != null


## Host: the Steam peer joiner `id` came through (null: not over Steam).
func _steam_peer_for(id: int) -> SteamMultiplayerPeer:
	var p: MultiplayerPeer = multiplayer.multiplayer_peer
	var dual := p as DualPeer
	if dual != null:
		p = dual.owner_of(id)
	return p as SteamMultiplayerPeer


## Host, Steam: whether peer `id`'s Steam account is in our Steam lobby (a server process: the
## lobby its owner's game reported).
func _is_lobby_member(id: int) -> bool:
	var peer: SteamMultiplayerPeer = _steam_peer_for(id)
	if peer == null:
		return false
	var sid: int = peer.get_steam_id_for_peer_id(id)
	if _relay_members:
		return sid != 0 and sid in _relayed_members
	return steam.is_member(sid)


## Host, Steam: a joiner's name is their Steam name as Steam tells us (sanitized). The name they
## sent themselves (sanitized too) only stands in while Steam doesn't know theirs yet.
func _steam_name(id: int, given: String) -> String:
	var peer: SteamMultiplayerPeer = _steam_peer_for(id)
	var looked_up: String = steam.name_of(peer.get_steam_id_for_peer_id(id)) if peer != null else ""
	return looked_up if looked_up != "" else SteamLobbies.sanitize(given)


## Host: a joiner's Steam id: what its Steam peer says, else (only when `trusted`, the owner's own
## game) what its hello claims, else 0.
static func steam_id_for(from_peer: int, trusted: bool, claimed: Variant) -> int:
	if from_peer > 0:
		return from_peer
	return claimed as int if trusted and claimed is int and claimed > 0 else 0


## Host: sends a reject, then drops the joiner once it has gone out.
func _turn_away(id: int, reason: String) -> void:
	_turned_away[id] = true
	_greeted.erase(id)
	_checking.erase(id)
	_send_auth(id, {"reject": reason})
	_drop(id)


## Host: disconnects a peer after what was just sent to it reliably (a reject or the kick RPC)
## gets there. ENet: disconnects once its reliable queue is delivered. Others (Steam): after
## DROP_FALLBACK_S, unless the peer left meanwhile.
func _drop(id: int) -> void:
	var enet := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if enet != null:
		var p: ENetPacketPeer = enet.get_peer(id)
		if p != null:
			p.peer_disconnect_later()
		return
	var mp := _scene_multiplayer()
	await get_tree().create_timer(DROP_FALLBACK_S).timeout
	if id in mp.get_peers() or id in mp.get_authenticating_peers():
		mp.disconnect_peer(id)


## Host: a joiner left or never got through.
func _forget(id: int) -> void:
	if id == owner_peer:
		owner_peer = 0
	peer_names.erase(id)
	peer_steam_ids.erase(id)
	_synced.erase(id)
	_greeted.erase(id)
	_checking.erase(id)
	_turned_away.erase(id)


## Joiner: connected to the host, handshake starting; says who we are.
func _on_joiner_authenticating(id: int) -> void:
	if not _joining:
		return
	_tune(id)
	var hello: Dictionary = {"version": game_version, "name": player_name}
	var my_steam_id: int = steam_self_id if steam_self_id >= 0 			else (int(Steam.getSteamID()) if steam.available() else 0)
	if my_steam_id > 0:
		hello["steam_id"] = my_steam_id
	if owner_token != "":
		hello["owner"] = owner_token
	_send_auth(id, hello)


## Joiner: the host's reply.
func _on_auth_joiner(_id: int, data: PackedByteArray) -> void:
	var msg: Variant = bytes_to_var(data)
	if not msg is Dictionary:
		return
	var d: Dictionary = msg
	if d.has("reject"):
		_leave(str(d["reject"]), true)
	elif d.has("phase") and not _got_phase:
		_got_phase = true
		_awaiting_finish = true
		handshake.emit(d["phase"] as int, d.get("settings", {}) as Dictionary)
		if auto_finish:
			finish_join()


func _on_joiner_auth_failed(_id: int) -> void:
	if _joining:
		_leave(LOST_HOST)


func _on_server_disconnected() -> void:
	if _joining:
		_leave(LOST_HOST)


## Joiner: emits disconnected once per join, with the first reason heard. When the host said why
## (reject, kick), closes this end too rather than wait for the host to drop us.
func _leave(reason: String, from_host: bool = false) -> void:
	_awaiting_finish = false
	if _left:
		return
	_left = true
	# The host's words are untrusted text; ours (LOST_HOST) go out as they are.
	disconnected.emit(SteamLobbies.sanitize(reason, MAX_REASON_LENGTH) if from_host else reason)
	var peer: MultiplayerPeer = multiplayer.multiplayer_peer
	if from_host and peer != null:
		peer.close.call_deferred()


func _on_connection_failed() -> void:
	if _joining:
		failed.emit(_unreachable)


func _on_connected() -> void:
	joined.emit()  # netfox's NetworkEvents starts (and syncs) NetworkTime on connection


func _send_auth(id: int, msg: Dictionary) -> void:
	_scene_multiplayer().send_auth(id, var_to_bytes(msg))


func _scene_multiplayer() -> SceneMultiplayer:
	return multiplayer as SceneMultiplayer


func _connect_once(sig: Signal, callable: Callable) -> void:
	if not sig.is_connected(callable):
		sig.connect(callable)


## ENet's throttle for one connection (see THROTTLE_DECELERATION for why). Other peers (Steam)
## have no such throttle.
func _tune(id: int) -> void:
	var enet := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	var dual := multiplayer.multiplayer_peer as DualPeer
	if dual != null:
		enet = dual.owner_of(id) as ENetMultiplayerPeer
	if enet == null:
		return
	var p: ENetPacketPeer = enet.get_peer(id)
	if p != null:
		p.throttle_configure(THROTTLE_INTERVAL_MS, THROTTLE_ACCELERATION, THROTTLE_DECELERATION)
