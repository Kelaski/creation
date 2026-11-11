"""Compares a net_check run: the client's predicted positions against the host's.

    python -I tests/tools/compare_net.py HOST_LOG CLIENT_LOG --max-corr 0.05 --max-rate 1.0

Log lines (written by tests/headless/net_check.gd):
    POS <tick> <x> <y> <z>     client: its prediction (fresh ticks); host: last result per tick
    AUTH ok|bad                client: its player's authority was set up right
    HOSTPOS <x> <y> <z> <x0> <y0> <z0>   host: its own player's final and spawn position
Prints PASS/FAIL lines and TEST PASS / TEST FAIL; exits 0 on a pass.
"""
import argparse
import math
import sys

TICKRATE = 60


def read(path):
    pos, extra = {}, {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "POS" and len(parts) == 5:
                pos[int(parts[1])] = tuple(float(v) for v in parts[2:])
            elif parts[0] in ("AUTH", "HOSTPOS"):
                extra[parts[0]] = parts[1:]
    return pos, extra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("host_log")
    ap.add_argument("client_log")
    ap.add_argument("--max-corr", type=float, required=True)
    ap.add_argument("--max-rate", type=float, required=True)
    a = ap.parse_args()
    host, hx = read(a.host_log)
    client, cx = read(a.client_log)
    failed = 0

    def check(ok, what):
        nonlocal failed
        print(("PASS " if ok else "FAIL ") + what)
        failed += 0 if ok else 1

    check(cx.get("AUTH") == ["ok"], "client_spawned_with_authority (%s)" % cx.get("AUTH"))
    ticks = sorted(set(host) & set(client))
    check(len(ticks) > 6 * TICKRATE, "compared %d ticks (at least 6 s)" % len(ticks))
    if not ticks:
        print("TEST FAIL")
        return 1
    errs = [math.dist(host[t], client[t]) for t in ticks]
    check(errs[-1] < 0.05, "positions_agree at the end (%.4f m)" % errs[-1])
    worst = max(errs)
    episodes, inside = 0, False
    for e in errs:
        if e > 0.05 and not inside:
            episodes += 1
        inside = e > 0.05
    rate = episodes / (len(ticks) / TICKRATE)
    check(worst < a.max_corr, "largest correction %.4f m < %.2f" % (worst, a.max_corr))
    check(rate < a.max_rate, "corrections per second %.2f < %.2f" % (rate, a.max_rate))
    passed = min(p[2] for p in client.values())
    hp = [float(v) for v in hx.get("HOSTPOS", [])]
    if len(hp) == 6:
        moved = math.dist((hp[0], hp[2]), (hp[3], hp[5]))  # along the ground: it settles onto the floor from its spawn height
        check(moved < 0.01 and passed < hp[5] - 1.0, "players_pass_through (host player moved %.3f m; client reached z %.2f)" % (moved, passed))
    else:
        check(False, "players_pass_through: no HOSTPOS line")
    print("TEST PASS" if failed == 0 else "TEST FAIL (%d)" % failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
