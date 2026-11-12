"""Compares a net_check run: the client's predicted positions against the host's.

    python -I tests/tools/compare_net.py HOST_LOG CLIENT_LOG --max-corr 0.05 --max-rate 1.0

Log lines (written by tests/headless/net_check.gd):
    POS <tick> <x> <y> <z>     client: its prediction (fresh ticks); host: last result per tick
    AUTH ok|bad                client: its player's authority was set up right
    HOSTPOS <x> <y> <z> <x0> <y0> <z0>   host: its own player's final and spawn position
With --combat (net_check run with --combat) these also count:
    SHOT <tick> <x> <y> <z>    client: a shot it fired on that tick, aimed at the host player as the
                               client displayed it (x y z)
    HIT <shot_tick> <host_tick> <hp>   host: damage the host player took from the shot fired on shot_tick
    HSHOT <tick> <now> <view_tick> <predicting>   host: a shot it simulated for the client on that tick, when (its
                               current tick), the view_tick it used, and whether the input was a guess
    AMMO <tick> <n>            both: the client player's ammo (client: fresh ticks; host: last per tick)
    VT <tick> <view_tick>      both: the client player's view_tick on that tick
    TPOS <tick> <x> <z>        host: where its own player (the target) was
    CONFIRMS <n>               client: hit confirmations it received from the host
With --dead-join (net_check run with --dead-join: the host's player is dead when the other joins):
    HPH <tick> <hp> <max_hp> <alive>   both: the host player's health as that game has it, twice a second
Prints PASS/FAIL lines and TEST PASS / TEST FAIL; exits 0 on a pass.
"""
import argparse
import math
import sys

TICKRATE = 60


def read(path):
    pos, extra = {}, {}
    extra["SHOT"], extra["HIT"], extra["HSHOT"] = [], [], []
    extra["AIM"] = {}
    extra["HPH"] = []
    extra["AMMO"], extra["VT"], extra["TPOS"], extra["HSHOT_INFO"] = {}, {}, {}, {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "POS" and len(parts) == 5:
                pos[int(parts[1])] = tuple(float(v) for v in parts[2:])
            elif parts[0] in ("AUTH", "HOSTPOS"):
                extra[parts[0]] = parts[1:]
            elif parts[0] == "HPH" and len(parts) == 5:
                extra["HPH"].append((int(parts[1]), float(parts[2]), float(parts[3]), parts[4]))
            elif parts[0] == "CONFIRMS" and len(parts) == 2:
                extra["CONFIRMS"] = int(parts[1])
            elif parts[0] == "SHOT" and len(parts) == 5:
                extra["SHOT"].append(int(parts[1]))
                extra["AIM"][int(parts[1])] = (float(parts[2]), float(parts[4]))
            elif parts[0] == "HIT" and len(parts) == 4:
                extra["HIT"].append(int(parts[1]))
            elif parts[0] == "HSHOT" and len(parts) == 5:
                extra["HSHOT"].append(int(parts[1]))
                extra["HSHOT_INFO"][int(parts[1])] = (int(parts[2]), int(parts[3]), parts[4] == "true")
            elif parts[0] in ("AMMO", "VT") and len(parts) == 3:
                extra[parts[0]][int(parts[1])] = int(parts[2])
            elif parts[0] == "TPOS" and len(parts) == 4:
                extra["TPOS"][int(parts[1])] = (float(parts[2]), float(parts[3]))
    return pos, extra


def explain_misses(hx, cx, missed):
    """Why each miss: how far back the host had to look (now - view_tick; it looks back at most 12), and
    how far the shot's aim point was from the target at the tick the client was seeing (m; a hit is < 0.38)."""
    if not missed:
        return
    rows = []
    for t in missed:
        info = hx["HSHOT_INFO"].get(t)
        if info is None:
            rows.append("%d:never simulated" % t)
            continue
        now, vt, _ = info
        off = math.dist(cx["AIM"][t], hx["TPOS"][vt]) if vt in hx["TPOS"] else float("nan")
        rows.append("%d:back %d, %.2fm" % (t, now - vt, off))
    print("INFO misses (tick:ticks back, aim off target at view tick): " + "; ".join(rows))


def check_combat(a, hx, cx, check):
    shots, hits = cx["SHOT"], hx["HIT"]
    shot_set, hit_set = set(shots), set(hits)
    check(len(shots) >= 30, "client fired %d aimed shots (at least 30)" % len(shots))
    check(len(shot_set) == len(shots), "no shot logged twice by the client (%d lines, %d ticks)" % (len(shots), len(shot_set)))
    check(len(hit_set) == len(hits), "no shot counted twice by the host (%d hit lines, %d shots)" % (len(hits), len(hit_set)))
    ghosts = sorted(hit_set - shot_set)
    check(not ghosts, "every host hit is a shot the client fired (unmatched: %s)" % ghosts[:5])
    if shots:
        got = len(shot_set & hit_set)
        rate = got / len(shot_set)
        missed = sorted(shot_set - hit_set)
        check(rate >= a.min_hit, "hit rate %d/%d = %.1f%% >= %.0f%% (missed ticks: %s)" % (got, len(shot_set), rate * 100, a.min_hit * 100, missed[:12]))
        simulated = len(shot_set & set(hx["HSHOT"]))
        explain_misses(hx, cx, missed)
        print("INFO host simulated %d of the client's %d shots; client got %d hit confirmations" % (simulated, len(shot_set), cx.get("CONFIRMS", 0)))
    # ammo: same on both sides on every tick the client logged
    ca, ha = cx["AMMO"], hx["AMMO"]
    common = sorted(set(ca) & set(ha))
    bad = [t for t in common if ca[t] != ha[t]]
    check(len(common) > 6 * TICKRATE and not bad, "ammo equal on %d client-logged ticks (differs on %d; first: %s)" % (len(common), len(bad), [(t, ca[t], ha[t]) for t in bad[:4]]))
    check(len(ca) > 0 and min(ca.values()) < max(ca.values()), "ammo changed during the run (%s..%s)" % (min(ca.values(), default="-"), max(ca.values(), default="-")))
    # view_tick: sane, and the host used the one the client sent
    vt = cx["VT"]
    insane = [(t, v) for t, v in vt.items() if v < 0 or v > t or t - v > a.max_view_lag]
    lags = [t - v for t, v in vt.items() if 0 <= v <= t]
    check(len(vt) > 6 * TICKRATE and not insane, "view_tick sane on %d ticks: 0 <= view_tick <= tick, at most %d behind (worst %d, mean %.1f; bad: %s)" % (len(vt), a.max_view_lag, max(lags, default=-1), sum(lags) / max(1, len(lags)), insane[:4]))
    hv = hx["VT"]
    mism = [t for t in vt if t in hv and hv[t] != vt[t]]
    check(not mism, "host used the client's view_tick on every tick (%d differ of %d; first: %s)" % (len(mism), len(set(vt) & set(hv)), [(t, vt[t], hv[t]) for t in mism[:3]]))
    # the target really moved fast
    tp = hx["TPOS"]
    ts = sorted(tp)
    speeds = [math.dist(tp[b], tp[a_]) * TICKRATE / (b - a_) for a_, b in zip(ts, ts[1:]) if 0 < b - a_ <= 2]
    peak = max(speeds, default=0.0)
    check(peak >= 9.0, "target strafed at %.1f m/s peak (at least 9)" % peak)


def check_dead_join(hx, cx, check):
    seen, mine = cx["HPH"], hx["HPH"]
    check(len(seen) >= 6 and len(mine) >= 6, "health logged: client %d lines, host %d" % (len(seen), len(mine)))
    if not seen or not mine:
        return
    check(any(hp == 0.0 and alive == "false" for _, hp, _, alive in seen), "joiner saw the host player dead (hp 0) after joining")
    _, hp, mx, alive = seen[-1]
    _, hhp, hmx, halive = mine[-1]
    check(halive == "true" and hhp == hmx, "host player respawned at full health on the host (%.0f/%.0f alive=%s)" % (hhp, hmx, halive))
    check(alive == "true" and hp == mx and hp == hhp, "joiner sees it at full health once respawned (client %.0f/%.0f alive=%s; host %.0f)" % (hp, mx, alive, hhp))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("host_log")
    ap.add_argument("client_log")
    ap.add_argument("--max-corr", type=float, required=True)
    ap.add_argument("--max-rate", type=float, required=True)
    ap.add_argument("--combat", action="store_true", help="also check the shots (see above)")
    ap.add_argument("--dead-join", action="store_true", help="check the joiner's view of the dead-then-respawned host player's health")
    ap.add_argument("--min-hit", type=float, default=1.0, help="with --combat: share of aimed shots that must hit")
    ap.add_argument("--max-view-lag", type=int, default=6, help="with --combat: most ticks view_tick may trail the current tick")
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
    if a.combat:
        check_combat(a, hx, cx, check)
    elif a.dead_join:
        check_dead_join(hx, cx, check)
    elif len(hp) == 6:
        moved = math.dist((hp[0], hp[2]), (hp[3], hp[5]))  # along the ground: it settles onto the floor from its spawn height
        check(moved < 0.01 and passed < hp[5] - 1.0, "players_pass_through (host player moved %.3f m; client reached z %.2f)" % (moved, passed))
    else:
        check(False, "players_pass_through: no HOSTPOS line")
    print("TEST PASS" if failed == 0 else "TEST FAIL (%d)" % failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
