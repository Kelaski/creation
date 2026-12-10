# Friends' lobbies in the browser, in-game invites — decisions

User, 2026-12-08: "When selecting friends only it doesnt show my lobby to steam friends, also make the
invite friends button come up with its own invite UI and when i invite a friend it will show up in their
game." Builds on `2026-11-12-steam-networking.md` (Public / Friends only / Invite only, the browser, invites).
Questions answered with "use recommended settings for all questions" (user, 2026-12-08).

## The bug (fact)

Steam's lobby list (`requestLobbyList`) returns public lobbies only. A friends-only lobby is "joinable by
friends and invitees, but does not show up in the lobby list" (Steamworks, `k_ELobbyTypeFriendsOnly`). The
browser asked only that list, so a friends-only lobby could never appear in it. Also, the Invite friends
button was hidden for a host (their own game reaches its server over local ENet, so it didn't count as "on
Steam").

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Friends-only lobbies in the browser | The browser also asks Steam which lobby each friend is in (`getFriendGamePlayed`), fetches those lobbies' data, and lists them first, marked **FRIEND**. Invite-only lobbies stay hidden (Steam hides them from friends too) | The only way Steam offers to find a friends-only lobby | — |
| Invite screen | The game's own list over the lobby room (`InviteFriends`): Invite per friend (then "Invited", locked for 15 s, the same time the received card shows; then Invite again), Refresh, Close. Any lobby member can invite, as before | User | — |
| Who is listed (Q1) | **Online friends only**, friends already in the game first, then by name | Recommended: offline friends can't respond; the list stays short | players want to invite offline friends |
| Rejected: all friends, offline too | Not used | Long list, invites nobody sees | — |
| Where a received invite shows (Q2) | **Everywhere** (`InviteNotice`): a corner card with Join / Dismiss over the menus and over a match. In a match the mouse is captured, so it says "Press Esc to answer" and stays on top of the pause menu | Recommended: invites aren't missed and the card never blocks play | it gets in the way mid-fight |
| Rejected: menus only | Not used | A mid-match invite would be lost | — |
| Sending | `inviteUserToLobby`. A friend with the game open gets the card; otherwise Steam shows its own invite and launches the game into the lobby (`+connect_lobby`, already handled) | Steam's standard path | — |
| Which invites count | Only lobbies tagged as this game (`game` = `creation`): app 480 is shared with other games | Same filter as the browser | the game gets its own app id |
| Netcode | None of this touches the match: Steam friends and lobby calls only, all inside `SteamLobbies` | — | — |

Changed 2026-12-10: friends-only lobbies no longer use Steam's friends-only type (a host with a hidden
game never showed); see `2026-12-10-friends-lobbies.md`.

## Open / deferred
- **Assumed:** the invite card goes away after 15 s; a newer invite replaces the one showing.
- **Assumed:** the Steam overlay invite window is no longer used (the new list replaces it).
- **Assumed:** accepting an invite while hosting closes your own lobby, like Steam's "Join Game" does today.
- Friend avatars (keter, 2026-12-08): each row shows the friend's Steam avatar at 32 px, left of the name, with the top bar's colored-letter tile until it arrives (the shared `Avatars` cache). Size follows the row; not a separate design call.
