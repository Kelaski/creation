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
With --tag (net_check run with --tag: the host runs tag mode, the other joins during the countdown, is
frozen with forward held, then walks to the tag and takes it):
    TAG <tick> <phase> <left> <holder> <freeze_from> <freeze_until>   both: the tag state as that game has it
                               after every 60th tick (left = ticks on the round clock at that tick)
    TAGEV <tick> <holder>      host: the tag state changed on that tick, and who holds the tag after it (the
                               joiner hears a little later; a change of holder it may show a little earlier)
    TAGJOIN <tick> <phase> <state_from> <state_until> <player_from> <player_until>   both: when the joiner's
                               player was first there: the phase, the state's freeze window and that player's
    TEAM <id> <team>           both: a player's team as that game spawned it
    ME <id>                    client: its own player id
    TRACK <tick>               client: from this tick it holds forward, aimed at the tag
Every mode:
    CLK <tick> <clock_offset> <rtt> <remote_offset>   client: its clock against the host's (s), round trip (s)

The join window is reported (INFO), not judged: the ticks before the joiner's clock sync settles (the
first SETTLE_RUN ticks in a row with |clock_offset| under one tick). The largest correction,
corrections per second and the view_tick checks start after it; the join window's own numbers are
printed. The hit rate counts only shots fired after it (the join window's rate is INFO); a clock that never settles fails the combat run.
Ticks the host never simulated for the client (a client tick missing from the host's POS log: netfox
skips a tick whose input never arrived, every redundant copy lost) are listed (INFO), and an AMMO
mismatch within one round trip after one is marked as such in the ammo line, but it still fails: on a
real failing run (2026-11-12) the mismatch followed no skipped tick, so that explanation is unproven.
Prints PASS/FAIL lines and TEST PASS / TEST FAIL; exits 0 on a pass.
"""
import argparse
import math
import sys

TICKRATE = 128
SETTLE_RUN = TICKRATE  # ticks in a row with the clock within one tick of the host's: synced


def read(path):
    pos, extra = {}, {}
    extra["SHOT"], extra["HIT"], extra["HSHOT"] = [], [], []
    extra["AIM"] = {}
    extra["HPH"] = []
    extra["AMMO"], extra["VT"], extra["TPOS"], extra["HSHOT_INFO"] = {}, {}, {}, {}
    extra["CLK"] = {}
    extra["TAG"], extra["TAGEV"], extra["TEAM"] = {}, [], {}
    extra["DOOR"] = {}
    extra["RV"], extra["OV"], extra["BODY"] = [], [], []
    extra["SWING"] = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "POS" and len(parts) == 5:
                pos[int(parts[1])] = tuple(float(v) for v in parts[2:])
            elif parts[0] in ("AUTH", "HOSTPOS"):
                extra[parts[0]] = parts[1:]
            elif parts[0] == "BODY" and len(parts) == 7:
                extra["BODY"].append((int(parts[1]), parts[2], int(parts[3]), [float(v) for v in parts[4:7]]))
            elif parts[0] in ("RV", "OV") and len(parts) == 6:
                extra[parts[0]].append((int(parts[1]), parts[2] == "1") + tuple(float(v) for v in parts[3:]))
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
            elif parts[0] == "CLK" and len(parts) >= 4:
                extra["CLK"][int(parts[1])] = (float(parts[2]), float(parts[3]))
            elif parts[0] == "TAG" and len(parts) == 7:
                extra["TAG"][int(parts[1])] = tuple(int(v) for v in parts[2:])
            elif parts[0] == "TAGEV" and len(parts) == 3:
                extra["TAGEV"].append((int(parts[1]), int(parts[2])))
            elif parts[0] == "TAGJOIN" and len(parts) == 7:
                extra.setdefault("TAGJOIN", tuple(int(v) for v in parts[1:]))
            elif parts[0] == "DOOR" and len(parts) == 4:
                extra["DOOR"][int(parts[1])] = (float(parts[2]), int(parts[3]))
            elif parts[0] == "SWING" and len(parts) == 2:
                extra["SWING"].append(int(parts[1]))
            elif parts[0] == "TEAM" and len(parts) == 3:
                extra["TEAM"][int(parts[1])] = int(parts[2])
            elif parts[0] in ("ME", "TRACK") and len(parts) == 2:
                extra[parts[0]] = int(parts[1])
            elif parts[0] == "TPOS" and len(parts) == 4:
                extra["TPOS"][int(parts[1])] = (float(parts[2]), float(parts[3]))
    return pos, extra


def settle_tick(clk):
    """First tick of SETTLE_RUN logged ticks in a row whose clock offset is under one tick (None: never,
    or no CLK lines)."""
    run_start, run = None, 0
    for t in sorted(clk):
        if abs(clk[t][0]) < 1.0 / TICKRATE:
            if run == 0:
                run_start = t
            run += 1
            if run >= SETTLE_RUN:
                return run_start
        else:
            run = 0
    return None


def rtt_ticks(clk, settle):
    """One round trip in ticks (the largest RTT the client measured once synced), rounded up."""
    rtts = [clk[t][1] for t in clk if settle is None or t >= settle]
    return math.ceil(max(rtts, default=0.0) * TICKRATE)


def skipped_ticks(host_pos, client_pos):
    """Client ticks inside the host's logged range that the host never simulated for the client."""
    if not host_pos:
        return []
    lo, hi = min(host_pos), max(host_pos)
    return sorted(t for t in client_pos if lo <= t <= hi and t not in host_pos)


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


def check_combat(a, hx, cx, check, settle, skipped, rtt):
    shots, hits = cx["SHOT"], hx["HIT"]
    check(settle is not None, "the client's clock settled (no settle point in the CLK lines: the hit rate cannot be judged)")
    shot_set, hit_set = set(shots), set(hits)
    check(len(shots) >= 30, "client fired %d aimed shots (at least 30)" % len(shots))
    check(len(shot_set) == len(shots), "no shot logged twice by the client (%d lines, %d ticks)" % (len(shots), len(shot_set)))
    check(len(hit_set) == len(hits), "no shot counted twice by the host (%d hit lines, %d shots)" % (len(hits), len(hit_set)))
    ghosts = sorted(hit_set - shot_set)
    check(not ghosts, "every host hit is a shot the client fired (unmatched: %s)" % ghosts[:5])
    if shots:
        # the gate judges shots fired after the clock settled; the join window's own rate is INFO
        join_set = {t for t in shot_set if settle is not None and t < settle}
        judged = shot_set - join_set
        if join_set:
            jgot = len(join_set & hit_set)
            print("INFO join window hit rate: %d/%d = %.1f%% (not judged; missed ticks: %s)" % (jgot, len(join_set), jgot / len(join_set) * 100, sorted(join_set - hit_set)[:12]))
        got = len(judged & hit_set)
        rate = got / max(1, len(judged))
        missed = sorted(judged - hit_set)
        check(bool(judged) and rate >= a.min_hit, "hit rate after the clock settled %d/%d = %.1f%% >= %.0f%% (missed ticks: %s)" % (got, len(judged), rate * 100, a.min_hit * 100, missed[:12]))
        simulated = len(shot_set & set(hx["HSHOT"]))
        explain_misses(hx, cx, missed)
        print("INFO host simulated %d of the client's %d shots; client got %d hit confirmations" % (simulated, len(shot_set), cx.get("CONFIRMS", 0)))
    # ammo: same on both sides on every tick the client logged
    ca, ha = cx["AMMO"], hx["AMMO"]
    common = sorted(set(ca) & set(ha))
    bad = [t for t in common if ca[t] != ha[t]]
    after_skip = [t for t in bad if any(s < t <= s + rtt + 1 for s in skipped)]
    if skipped:
        print("INFO host never simulated %d client tick(s) (input lost): %s" % (len(skipped), skipped[:12]))
    check(len(common) > 6 * TICKRATE and not bad, "ammo equal on %d client-logged ticks (differs on %d, %d of them within one round trip (%d ticks) after a host-skipped tick; first: %s)" % (len(common), len(bad), len(after_skip), rtt + 1, [(t, ca[t], ha[t]) for t in bad[:4]]))
    check(len(ca) > 0 and min(ca.values()) < max(ca.values()), "ammo changed during the run (%s..%s)" % (min(ca.values(), default="-"), max(ca.values(), default="-")))
    # view_tick: sane, and the host used the one the client sent
    vt_all = cx["VT"]
    if settle is not None:
        jl = [t - v for t, v in vt_all.items() if t < settle]
        print("INFO join window view_tick: %d ticks, worst %d behind, mean %.1f" % (len(jl), max(jl, default=-1), sum(jl) / max(1, len(jl))))
    vt = {t: v for t, v in vt_all.items() if settle is None or t >= settle}
    insane = [(t, v) for t, v in vt.items() if v < 0 or v > t or t - v > a.max_view_lag]
    lags = [t - v for t, v in vt.items() if 0 <= v <= t]
    check(len(vt) > 6 * TICKRATE and not insane, "view_tick sane on %d ticks after the clock settled: 0 <= view_tick <= tick, at most %d behind (worst %d, mean %.1f; bad: %s)" % (len(vt), a.max_view_lag, max(lags, default=-1), sum(lags) / max(1, len(lags)), insane[:4]))
    vt = vt_all
    hv = hx["VT"]
    mism = [t for t in vt if t in hv and hv[t] != vt[t]]
    check(not mism, "host used the client's view_tick on every tick (%d differ of %d; first: %s)" % (len(mism), len(set(vt) & set(hv)), [(t, vt[t], hv[t]) for t in mism[:3]]))
    # the target really moved fast
    tp = hx["TPOS"]
    ts = sorted(tp)
    speeds = [math.dist(tp[b], tp[a_]) * TICKRATE / (b - a_) for a_, b in zip(ts, ts[1:]) if 0 < b - a_ <= 2]
    peak = max(speeds, default=0.0)
    check(peak >= 9.0, "target strafed at %.1f m/s peak (at least 9)" % peak)


def check_door(hx, cx, client_pos, check):
    """--door: the host opened the door from the joiner's Interact, the joiner's game shows it open
    too and agrees with the host at the end, and the joiner walked through the doorway."""
    h, c = hx["DOOR"], cx["DOOR"]
    check(len(h) > 60 and len(c) > 60, "door state logged: host %d ticks, client %d" % (len(h), len(c)))
    if not h or not c:
        return
    check(any(tg == -1 for _, tg in h.values()), "host: the joiner's Interact opened the door away from it (target -1)")
    check(any(f <= -0.99 for f, _ in c.values()), "joiner: its game shows the door fully open")
    common = sorted(set(h) & set(c))
    last = common[-1] if common else None
    check(last is not None and abs(h[last][0] - c[last][0]) < 1e-3 and h[last][1] == c[last][1],
          "door state agrees at the end (tick %s: host %s, client %s)" % (last, h.get(last), c.get(last)))
    reached = min(p[2] for p in client_pos.values())
    check(reached < 3.6 - 1.0, "joiner walked through the doorway (reached z %.2f, door at z 3.6)" % reached)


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


def check_respawn_frames(frames, who, check):
    """frames: (tick, shown, x, y, z) per drawn frame. The player is shown, hidden (dead), shown
    again: from the first frame it is shown again it must stand where it respawned (where it is at
    the end), never where it died or on the way between the two."""
    gone = next((i for i, f in enumerate(frames) if not f[1]), None)
    back = next((i for i in range(gone or 0, len(frames)) if frames[i][1]), None) if gone is not None else None
    check(gone is not None and gone > 0 and back is not None, "%s: seen alive, dead, then alive again (%d frames)" % (who, len(frames)))
    if gone is None or gone == 0 or back is None:
        return
    died, end = frames[gone - 1][2:], frames[-1][2:]
    apart = math.dist(died, end)
    check(apart > 2.0, "%s: respawned %.2f m from where it died (over 2 m, or the run shows nothing)" % (who, apart))
    off = [(f[0], math.dist(f[2:], end)) for f in frames[back:] if f[1] and math.dist((f[2], f[4]), (end[0], end[2])) > 0.1]
    at_death = [o for o in off if abs(o[1] - apart) < 0.1]
    check(not off, "%s: never shown away from its spawn after respawning (%d frames away, %d of them where it died; first at tick %s, %.2f m off)"
          % (who, len(off), len(at_death), off[0][0] if off else "-", off[0][1] if off else 0.0))


def check_respawn(hx, cx, check):
    check_respawn_frames(hx["RV"], "the joiner's player on the host's game", check)
    check_respawn_frames(cx["RV"], "the host's player on the joiner's game", check)
    check_respawn_frames(cx["OV"], "the joiner's own player on its game", check)
    for who, name in ((0, "the host's player"), (1, "the joiner's player")):
        for what in ("drop", "burst"):
            h = [b for b in hx["BODY"] if b[1] == what and b[2] == who]
            c = [b for b in cx["BODY"] if b[1] == what and b[2] == who]
            check(len(h) == 1 and len(c) == 1, "%s: one ragdoll %s on each game (%d, %d)" % (name, what, len(h), len(c)))
            if not h or not c:
                continue
            off = math.dist(h[0][3], c[0][3])
            check(off < 0.15, "%s: the ragdoll's %s is at the same place on both games (%.3f m apart)" % (name, what, off))
        hb = {b[1]: b for b in hx["BODY"] if b[2] == who}
        if len(hb) == 2:
            check(hb["burst"][3][1] < hb["drop"][3][1] - 0.4, "%s: the ragdoll fell over (%.2f m down)" % (name, hb["drop"][3][1] - hb["burst"][3][1]))


PREROUND, HELD = 1, 3  # TagRound.Phase
TAG_GRACE = 30  # ticks after a host state change in which the joiner may not have heard of it yet
# ticks before a change of holder in which the joiner may already show it: it predicts its own pickup,
# and its sample of that tick can be taken before the host's own simulation of the tick changes the
# state. Only holder changes: the clock-driven ones (phase, freeze window) the joiner cannot run ahead of.
TAG_LEAD = 6


def check_tag(hx, cx, client_pos, check, settle):
    """The joiner's copy of the tag state against the host's, judged after the joiner's clock settled."""
    check(settle is not None, "the client's clock settled (no settle point in the CLK lines: the tag state cannot be judged)")
    me = cx.get("ME", 0)
    hj, cj = hx.get("TAGJOIN"), cx.get("TAGJOIN")
    check(hj is not None and cj is not None, "both games logged the joiner's arrival (host %s, client %s)" % (hj, cj))
    if hj is None or cj is None or settle is None:
        return
    check(hj[1] == PREROUND and cj[1] == PREROUND, "the joiner arrived during the countdown (phase: host %d, client %d)" % (hj[1], cj[1]))
    window = hj[2:4]
    check(window[1] > window[0] > 0 and hj[4:6] == window and cj[2:4] == window and cj[4:6] == window,
          "same freeze window everywhere: host state %s, host's copy of the joiner %s, joiner's state %s, joiner's player %s" % (window, hj[4:6], cj[2:4], cj[4:6]))
    check(hx["TEAM"].get(1) == 0 and hx["TEAM"].get(me) == 1, "the joiner is on the smaller team: host 0, joiner 1 (host says %s)" % hx["TEAM"])
    check(cx["TEAM"] == hx["TEAM"], "both games have the same teams (client %s)" % cx["TEAM"])
    # the state, sampled every 60 ticks on both
    changes = [e for e, _ in hx["TAGEV"]]
    holder_changes, last = [], 0  # TagRound.holder starts at 0 (nobody)
    for e, h in hx["TAGEV"]:
        if h != last:
            holder_changes.append(e)
        last = h
    ht, ct = hx["TAG"], cx["TAG"]
    common = sorted(t for t in set(ht) & set(ct) if t >= settle)
    judged = [t for t in common if not any(e <= t <= e + TAG_GRACE for e in changes)
              and not any(e - TAG_LEAD <= t < e for e in holder_changes)]
    print("INFO tag samples: %d on both after the clock settled, %d judged (%d within %d ticks after a host state change or %d before a change of holder; %d holder changes)" % (len(common), len(judged), len(common) - len(judged), TAG_GRACE, TAG_LEAD, len(holder_changes)))
    bad = [(t, ht[t], ct[t]) for t in judged if ht[t][0] != ct[t][0] or ht[t][2:] != ct[t][2:]]
    check(len(judged) >= 6 and not bad, "phase, holder and freeze window equal on %d samples (at least 6; differ: %s)" % (len(judged), bad[:3]))
    drift = max((abs(ht[t][1] - ct[t][1]) for t in judged), default=0)
    check(drift <= 1, "the round clock within 1 tick of the host's at the same tick (worst %d)" % drift)
    pre = [t for t in judged if ht[t][0] == PREROUND]
    held = [t for t in judged if ht[t][0] == HELD]
    check(len(pre) >= 1, "sampled during the countdown (%d samples)" % len(pre))
    running = len(held) >= 2 and ht[held[-1]][1] < ht[held[0]][1] and ct[held[-1]][1] < ct[held[0]][1]
    check(running, "sampled with the clock running (%d HELD samples, %s -> %s ticks left)" % (len(held), ct[held[0]][1] if held else "-", ct[held[-1]][1] if held else "-"))
    check(bool(held) and all(ct[t][2] == me for t in held), "the joiner walked to the tag and holds it (holder %s, joiner %d)" % (sorted({ct[t][2] for t in held}), me))
    # frozen: forward held from TRACK, no movement before the window ends, then it walks
    track = cx.get("TRACK")
    check(track is not None and track < window[1], "the joiner held forward before the countdown ended (from tick %s, RUSH at %d)" % (track, window[1]))
    if track is None:
        return
    start = max(track, settle)
    frozen = [client_pos[t] for t in sorted(client_pos) if start <= t < window[1]]
    after = [client_pos[t] for t in sorted(client_pos) if t >= window[1]]
    flat = lambda a, b: math.dist((a[0], a[2]), (b[0], b[2]))
    slid = max((flat(p, frozen[0]) for p in frozen), default=0.0)
    check(len(frozen) >= 30 and slid < 0.01, "frozen with forward held: %.4f m moved over %d ticks (at least 30)" % (slid, len(frozen)))
    went = flat(after[-1], frozen[0]) if after and frozen else 0.0
    check(went > 5.0, "...and walked %.1f m once the countdown ended" % went)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("host_log")
    ap.add_argument("client_log")
    ap.add_argument("--max-corr", type=float, required=True)
    ap.add_argument("--max-rate", type=float, required=True)
    ap.add_argument("--combat", action="store_true", help="also check the shots (see above)")
    ap.add_argument("--dead-join", action="store_true", help="check the joiner's view of the dead-then-respawned host player's health")
    ap.add_argument("--tag", action="store_true", help="check the joiner's copy of the tag state (see above)")
    ap.add_argument("--respawn", action="store_true", help="check how each game draws a respawning player (net_check --respawn)")
    ap.add_argument("--door", action="store_true", help="check a door opened by the joiner (net_check --door)")
    ap.add_argument("--bat", action="store_true", help="the movement track with bat swings (net_check --bat): the swings happened")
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
    all_ticks = sorted(set(host) & set(client))
    settle = settle_tick(cx["CLK"])
    if settle is None:
        print("INFO no clock-sync settle point in the client log (no CLK lines, or never settled): judging every tick")
    ticks = [t for t in all_ticks if settle is None or t >= settle]
    check(len(ticks) > 6 * TICKRATE, "compared %d ticks after the clock settled (at least 6 s)" % len(ticks))
    if not ticks:
        print("TEST FAIL")
        return 1

    def corrections(ts):
        es = [math.dist(host[t], client[t]) for t in ts]
        episodes, inside = 0, False
        for e in es:
            if e > 0.05 and not inside:
                episodes += 1
            inside = e > 0.05
        return es, episodes / max(1e-9, len(ts) / TICKRATE)

    errs, rate = corrections(ticks)
    check(errs[-1] < 0.05, "positions_agree at the end (%.4f m)" % errs[-1])
    worst = max(errs)
    if settle is not None:
        join = [t for t in all_ticks if t < settle]
        jerrs, jrate = corrections(join) if join else ([], 0.0)
        print("INFO join window: ticks %s..%d (%d compared, %.1f s) before the clock settled: largest correction %.4f m, %.2f corrections/s"
              % (min(join, default=settle), settle - 1, len(join), len(join) / TICKRATE, max(jerrs, default=0.0), jrate))
    check(worst < a.max_corr, "largest correction %.4f m < %.2f (after the clock settled)" % (worst, a.max_corr))
    check(rate < a.max_rate, "corrections per second %.2f < %.2f (after the clock settled)" % (rate, a.max_rate))
    passed = min(p[2] for p in client.values())
    hp = [float(v) for v in hx.get("HOSTPOS", [])]
    if a.combat:
        check_combat(a, hx, cx, check, settle, skipped_ticks(host, client), rtt_ticks(cx["CLK"], settle))
    elif a.dead_join:
        check_dead_join(hx, cx, check)
    elif a.tag:
        check_tag(hx, cx, client, check, settle)
    elif a.respawn:
        check_respawn(hx, cx, check)
    elif a.door:
        check_door(hx, cx, client, check)
    elif a.bat:
        swings = cx.get("SWING", [])
        check(len(swings) >= 6, "the joiner swung the bat %d times along the track (at least 6)" % len(swings))
    elif len(hp) == 6:
        moved = math.dist((hp[0], hp[2]), (hp[3], hp[5]))  # along the ground: it settles onto the floor from its spawn height
        check(moved < 0.01 and passed < hp[5] - 1.0, "players_pass_through (host player moved %.3f m; client reached z %.2f)" % (moved, passed))
    else:
        check(False, "players_pass_through: no HOSTPOS line")
    print("TEST PASS" if failed == 0 else "TEST FAIL (%d)" % failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
