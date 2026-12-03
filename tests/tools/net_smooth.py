"""How smooth one game of a net_check run was: its frame cost and the other player's motion on screen.

    python -I tests/tools/net_smooth.py LOG [LOG...] [--skip-s 3]

Reads the FRM lines tests/headless/net_check.gd writes every frame:
    FRM <tick> <frame_ms> <netfox_us> <rollback_ticks> <x> <z> <prepare_us> <simulate_us> <record_us> <tickloop_us> <tail_us>
and prints, per log:
  - netfox's cost per frame (tick loop + rollback, microseconds): median, 95th, 99th percentile, worst;
  - rollback ticks simulated per frame: mean and worst, and each tick's mean time per stage;
  - the other player's motion: its speed on screen each frame against the median speed of the frames
    around it. A "stall" is a frame it barely moves (< 15% of that) while it is moving; a "jump" one
    it moves more than twice that. A smooth remote player has neither. Also the largest single-frame
    jump (m).
Only reports; exits 0.
"""
import argparse
import statistics


def pct(xs, p):
    if not xs:
        return 0
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(len(xs) * p))]


def analyse(path, skip_s):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("FRM "):
                t = line.split()
                st = [int(x) for x in t[7:12]] if len(t) >= 12 else [0, 0, 0, 0, 0]
                rows.append((int(t[1]), float(t[2]), int(t[3]), int(t[4]), float(t[5]), float(t[6]), *st))
    if not rows:
        print(f"{path}: no FRM lines")
        return
    t0 = rows[0][0]
    rows = [r for r in rows if r[0] - t0 >= skip_s * 60]
    loops = [r[2] for r in rows if r[2] >= 0]
    rb = [r[3] for r in rows]
    speeds = []
    steps = []
    for a, b in zip(rows, rows[1:]):
        d = ((b[4] - a[4]) ** 2 + (b[5] - a[5]) ** 2) ** 0.5
        dt = b[1] / 1000.0
        steps.append(d)
        speeds.append(d / dt if dt > 0 else 0.0)
    stalls = jumps = moving = 0
    worst_jump = 0.0
    w = 7
    for i, v in enumerate(speeds):
        ref = statistics.median(speeds[max(0, i - w): i + w + 1])
        if ref < 3.0:
            continue  # standing or turning round
        moving += 1
        if v < 0.15 * ref:
            stalls += 1
        elif v > 2.0 * ref:
            jumps += 1
            worst_jump = max(worst_jump, steps[i])
    frames = [r[1] for r in rows]
    print(f"{path}: {len(rows)} frames, frame median {statistics.median(frames):.1f} ms")
    if loops:
        print(f"  netfox per frame (us): median {pct(loops, .5)}, p95 {pct(loops, .95)}, p99 {pct(loops, .99)}, worst {max(loops)}")
    print(f"  rollback ticks per frame: mean {statistics.mean(rb):.2f}, worst {max(rb)}")
    n = max(1, sum(rb))
    prep, sim, rec = (sum(r[6 + i] for r in rows) / n for i in range(3))
    print(f"  per rollback tick (us): prepare {prep:.0f}, simulate {sim:.0f}, record {rec:.0f}")
    ticked = [r for r in rows if r[2] >= 0]
    if ticked:
        print(f"  per ticking frame (us, mean): tick loop {statistics.mean(r[9] for r in ticked):.0f}, "
              f"rollback {statistics.mean(r[6] + r[7] + r[8] for r in ticked):.0f}, after it {statistics.mean(r[10] for r in ticked):.0f}")
    if moving:
        print(f"  other player, {moving} moving frames: stalls {stalls} ({100.0 * stalls / moving:.1f}%), "
              f"jumps {jumps} ({100.0 * jumps / moving:.1f}%), largest jump {worst_jump:.3f} m")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("logs", nargs="+")
    ap.add_argument("--skip-s", type=float, default=3.0, help="seconds of the start to leave out (the join)")
    a = ap.parse_args()
    for p in a.logs:
        analyse(p, a.skip_s)


if __name__ == "__main__":
    main()
