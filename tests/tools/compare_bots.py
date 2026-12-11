"""Compares the host's and the joiner's logs of tests/headless/bot_net_check.gd (run_net_check.sh bots).

The joiner must have spawned every bot as a named bot player that is never local, shown each one
close to where the host had it around the same tick (it shows other players a little in the past),
seen the bots move, and seen the same kills as the host. Exits 0 on a pass.
"""
import sys
from collections import defaultdict

LAG_TICKS = 48      # the joiner may show a bot this far behind the host
NEAR = 1.0          # m: how close the shown bot must be to somewhere the host had it in that window
MIN_SHARE = 0.97    # of the judged samples
SKIP_TICKS = 256    # after the joiner's first sample: its clock settles


def read(path):
    bots, kills, seen = defaultdict(dict), [], {}
    for line in open(path, encoding="utf-8"):
        f = line.split()
        if not f:
            continue
        if f[0] == "BOT":
            bots[int(f[2])][int(f[1])] = (float(f[3]), float(f[4]), float(f[5]), f[6] == "1")
        elif f[0] == "KILL":
            kills.append((int(f[2]), int(f[3])))
        elif f[0] == "SEEN":
            seen[int(f[1])] = (f[2], f[3] == "true", f[4] == "true")
    return bots, kills, seen


def main():
    host_path, client_path, want = sys.argv[1], sys.argv[2], int(sys.argv[3])
    hb, hk, _ = read(host_path)
    cb, ck, seen = read(client_path)
    failed = 0

    def check(ok, what):
        nonlocal failed
        if not ok:
            failed += 1
        if not ok or "-v" in sys.argv:
            print(("PASS " if ok else "FAIL ") + what)

    check(len(seen) == want, "the joiner spawned %d bots (%d)" % (want, len(seen)))
    check(all(is_bot and not local for _, is_bot, local in seen.values()), "each is a bot player, never local (%s)" % seen)
    check(all(not name.startswith("Player_") for name, _, _ in seen.values()), "bots have names (%s)" % [s[0] for s in seen.values()])
    judged = near = 0
    worst = 0.0
    for bot, samples in cb.items():
        ticks = sorted(samples)
        if not ticks or bot not in hb:
            continue
        host = hb[bot]
        moved = 0.0
        last = None
        for t in ticks:
            x, y, z, alive = samples[t]
            if last is not None:
                step = ((x - last[0]) ** 2 + (z - last[2]) ** 2) ** 0.5
                moved += step if step < 5.0 else 0.0
            last = (x, y, z)
            if t < ticks[0] + SKIP_TICKS or not alive:
                continue
            window = [host[u] for u in range(t - LAG_TICKS, t + 17) if u in host]
            if not window or not all(w[3] for w in window):
                continue  # a death or respawn in the window: the place jumps
            d = min(((x - w[0]) ** 2 + (y - w[1]) ** 2 + (z - w[2]) ** 2) ** 0.5 for w in window)
            judged += 1
            near += d <= NEAR
            worst = max(worst, d)
        check(moved > 20.0, "bot %d moves on the joiner's game (%.0f m)" % (bot, moved))
    share = near / judged if judged else 0.0
    print("INFO %d samples judged, %.1f%% within %.1f m of the host's bot (worst %.2f m); kills: host %d, joiner %d" % (judged, share * 100, NEAR, worst, len(hk), len(ck)))
    check(judged > 100 and share >= MIN_SHARE, "the joiner shows the bots where the host has them (%.1f%% of %d)" % (share * 100, judged))
    it = iter(hk)
    check(all(k in it for k in ck), "every kill the joiner saw is the host's, in order")
    check(len(ck) >= 1, "the joiner saw kills (%d)" % len(ck))
    print("RESULT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
    sys.exit(1 if failed else 0)


main()
