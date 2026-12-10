# Dev balancing panel — decisions

User, 2026-12-10: "in dev builds allow players to change any value for gameplay such as guns,
abilities, movement, so that balancing testing can be changed in game. put this on a side menu
popout in the lobby labeled dev balancing". Grilled in four questions; the user picked
"recommended" for all of them.

Builds on `2026-12-09-dev-channel.md` (what a dev build is) and `2026-12-02-local-server.md` (the
server is a separate process; the owner's game holds the host's controls).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Who edits | **The lobby owner only** (`Lobby.has_controls()`); everyone else sees the panel read-only. The server takes the owner's values like any other lobby setting (`_req_owner`) and sends them to every player in the lobby snapshot. Rejected: anyone in the lobby | One source of truth, same path as the other host settings; nobody can forge it | testers want to tune at the same time |
| When values change | **Only in the lobby**; locked once a match starts (the server refuses changes outside `Phase.LOBBY`). Rejected: live mid-match | Movement and weapon values feed the rollback simulation; changing them mid-match risks desyncs | a quicker test loop is needed than back-to-lobby |
| Persistence | **Named presets saved on the owner's PC** (`user://dev_balance_presets.cfg`), plus "Reset all to defaults" and "Copy as text" (the changed values as `file: property = value (default x)` lines, pasted to Claude to turn into real `.tres` edits in a PR). Values in a lobby last for that session; leaving restores the defaults. Rejected: session only; presets shared to testers automatically | A tuning can be reloaded later; turning it into the real values is one paste | — |
| Which values | **Every exported number and on/off value** of the weapon stats, active abilities, passives and `move_tuning.tres`, found automatically (`get_property_list`, script variables, int/float/bool), grouped by file, changed values highlighted. Text, lists and `display_name`/`name`/`is_active` are left out. Rejected: a hand-kept list | New weapons and abilities show up with no extra work; internal values (collision masks) are constants, not exports | a value needs hiding |
| Which builds | **Dev builds only**: the editor and debug builds, and exports whose `version.txt` tag is a dev tag (`BuildVersion.is_dev`). A live export never shows the panel, and its server ignores balance requests | User's ask; dev and live never share a lobby | — |

## How (picked from the answers)
- `DevBalance` (`net/dev_balance.gd`), a child of the Lobby autoload like `SprayShare`: the catalog
  of tunable values, their defaults, the current overrides, applying them to the shared (cached)
  resources, cleaning untrusted values, presets and the text export. It holds every catalogued
  resource, so Godot's resource cache never drops an edited one and reloads it from disk.
- `Lobby.set_balance(values)` is a host action like `set_mode`; the snapshot carries `balance`.
- `DevBalancePanel` (`ui/main/dev_balance_panel.gd`), built in code: a "Dev Balancing" button in
  the lobby's bottom bar opens a panel on the right edge.

## Kept out of live play (user, 2026-12-10: "make sure it can't be used at all or for cheating")
- Live exports are `--export-release` with a `v...` tag, so `DevBalance.enabled_for()` is false: no
  button, the server refuses `set_balance`, and a game drops any `balance` a (modded) host sends.
- Faking a dev tag in `version.txt` also changes GameVersion, so that game only meets the same fake.
- `dev_balance_check` covers all three as a live build (`DevBalance.live_for_checks`).

## Open / deferred
- A per-value range guard: values are only checked to be finite numbers within ±1,000,000.
