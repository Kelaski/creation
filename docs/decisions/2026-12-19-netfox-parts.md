# What we take from newer netfox

keter, 2026-12-19: "What about updating netfox and trying that out", then "let's port useful parts into
our own version". We stay on our patched 1.35.3 and copy over single fixes.

## Why not the new version

netfox 1.49.12 was timed against ours in a small separate project: ten bodies with the game's state
shape, almost no movement code, 128 Hz, 75 ms each way and 2% loss. Server time a tick:

| Players | Ours | 1.49.12 |
|---|---|---|
| 1 lagged | 2.9 ms | 4.3 to 5.1 ms |
| 4 lagged | 3.3 to 3.6 ms | 6.7 ms |
| 8 lagged | 3.9 ms | 7.2 ms, about 10 updates a second |
| 8, no lag | 1.8 ms | 5.2 ms |

It replays every player that has input for a replayed tick, ours only the late one. Its insides are
rewritten, so our roughly 450 changed lines would need redoing. Look again at a release that replays
only what changed.

## What came over

| Part | Choice | Why |
|---|---|---|
| Clock after a freeze | **Time samples more than 150 ms slower than the best recent one are left out** (`MAX_EXTRA_RTT`). Rejected: netfox's own rule, which drops only samples over 1 s | A sample that waits out a freeze counts the freeze as travel time. Table below |
| Leaving a match | Ticks, time samples and ping start at zero in the next one | They carried over until the new clock was set |
| Blending values netfox has no blend for | The default blend returns its value (a missing `return`) | Nothing in the game uses it yet |

A joiner's clock against the server's, worst after the freeze (two processes, 40 ms each way):

| Freeze | Before | netfox's rule | Ours |
|---|---|---|---|
| joiner, 0.6 s | 79 ms | 84 ms | 9 ms |
| joiner, 1.9 s | 403 ms | 12 ms | 6 ms |
| server, 0.6 s | 66 ms | 102 ms | 8 ms |
| server, 1.9 s | 477 ms | 166 ms | 13 ms |

Before, it took about 4 s to come back. The joiner's freezes were timed to hit a sample under way.

## What did not

- **Skipping replays over the frozen stretch** (netfox #662): the server's catch-up loop drops from about
  55 to 9 ms, but it throws away the last second of inputs, and a running player is pulled 9.8 m instead
  of 4.9 m.
- **Clock stretch fix** (#644): ours settles about 2 ms ahead on every game alike, so it cancels out.
- **Packet formats (schemas)**: we pack our own. The server sends about 29 KB/s to each joiner with four
  players, against the 512 KB/s a joiner may get over Steam.
- The other changes repair the new version's own insides or add features we do not use.

Check: `clock_sample_check`. Not tested: a Steam match.
