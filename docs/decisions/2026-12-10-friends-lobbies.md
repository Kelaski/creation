# Friends-only lobbies that show whatever the host's Steam privacy — decisions

User, 2026-12-10: "I do have it so spacewar is hidden from my account on Steam, is there a way to
just always have lobbies show no matter the steam privacy?" then "then lets do your changes".
Changes the first row of `2026-12-08-lobby-invites.md` (Steam's friends-only lobby type).

## The bug (measured, two PCs, 2026-12-10)

A Steam friends-only lobby reaches a friend's browser only through "what is my friend playing"
(`getFriendGamePlayed`). A host who marked the game private in Steam (or hides game details) is
never reported as playing: the friend's PC saw the host "online", game `{}`, for 3 minutes, while
the lobby was readable by id and the reverse direction worked at once. An invite made it visible
(Steam shows a private game to an invited friend), which is why it worked in tests with invites.
Public lobbies are not affected (Steam's lobby list); only their FRIEND mark was.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Friends-only lobbies | **A listed (public-type) Steam lobby tagged `privacy = friends`, with the host's Steam id.** The browser (`SteamLobbies.for_viewer`) shows it only to players who have the host on their Steam friends list, which a hidden game doesn't affect; lobbies hosted by a friend are marked FRIEND and listed first | Works whatever anyone's privacy settings are | the game gets its own app id and Steam offers a better way |
| Rejected: keep Steam's friends-only type and rely on invites | Not used | Hosts with a hidden game never show for friends | — |
| Who may play | **The host's game decides** (`allowed_members`, sent to its server as the member list): the host's Steam friends, and whoever was invited by a player who may play (each member lists who they invited in lobby member data `inv`; a member's word counts only once they may play). Others are turned away by the server; an honest game leaves at once with "That lobby is for the host's friends." | Steam no longer keeps non-friends out, and "any lobby member can invite" (2026-12-08) keeps working for friends of friends | — |
| Known trade-off (user accepted) | The lobby's name and player count are visible to Steam's lobby list of the shared test app; a modified game could see them and sit in the Steam lobby, but can't play | The game hides and refuses; nothing of the match is reachable | it is abused |
| Quick play | Never picks a friends-only lobby | Quick play is for public lobbies | — |
| Invite only | Unchanged: Steam's private type, hidden from everyone | — | — |

Proven over Steam on two PCs (2026-12-10, 453522a): the host with the game hidden on Steam, friends
only, no invite; the friend's first list showed the lobby (`friends_only`, `friend`) and the match ran.

## Open / deferred
- **Assumed:** a turned-away player sees the server's "Join the host's lobby to play." when their
  game didn't refuse first.
