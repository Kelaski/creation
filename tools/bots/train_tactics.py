"""Self-play training of the bots' tactics (docs/decisions/2026-12-10-lobby-bots.md).

An evolution strategy over the BotTactics values: each generation tries a few random nudges of
the current tactics and their mirror images, each in its own headless bot match against the
current tactics (tools/bots/train_match.tscn), and moves the tactics toward the nudges that took
more of the kills. Every few generations the current tactics play the starting ones, and the
best-scoring set so far is kept. Human limits (BotSkill) are never trained.

    python tools/bots/train_tactics.py --hours 4 --work <dir> [--parallel 8] [--resume]

Writes <dir>/state.json (resumable), <dir>/log.txt and <dir>/best.json ({name: value}).
`--apply <best.json>` writes bots/tactics.tres from a result and exits.
"""
import argparse
import json
import os
import random
import re
import subprocess
import sys
import time

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
GODOT = os.environ.get("GODOT") or os.path.expanduser("~/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe")
BASE_PORT = 28100
SIGMA = 0.1           # size of a nudge, as a share of each value's allowed range
RATE = 0.12           # how far the averaged result of the nudges moves the tactics
MOMENTUM = 0.9        # the average runs over about ten generations, so one lucky match moves little
EVAL_EVERY = 8        # generations between matches against the starting tactics
MAPS = ["small", "small", "small", "medium"]


def read_bounds_and_defaults():
    text = open(os.path.join(REPO, "bots", "bot_tactics.gd"), encoding="utf-8").read()
    block = text[text.index("const BOUNDS"):text.index("\n}", text.index("const BOUNDS"))]
    bounds = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r'"(\w+)": \[([-\d.]+), ([-\d.]+)\]', block)}
    defaults = {}
    for name in bounds:
        m = re.search(r"@export var %s: float = ([-\d.]+)" % name, text)
        defaults[name] = float(m.group(1))
    return bounds, defaults


def to_values(unit, bounds):
    out = dict(FIXED)
    out.update({k: bounds[k][0] + min(1.0, max(0.0, unit[k])) * (bounds[k][1] - bounds[k][0]) for k in bounds})
    return out


FOCUS = ""
FIXED = {}


def run_matches(jobs, work, seconds, log):
    """jobs: list of (candidate values, baseline values, seed, swap, map). Returns the candidate's
    share of the kills per job (None for a match that failed)."""
    procs = []
    for i, (cand, base, seed, swap, size) in enumerate(jobs):
        paths = [os.path.join(work, "%s_%d.json" % (n, i)) for n in ("cand", "base", "out")]
        json.dump(cand, open(paths[0], "w"))
        json.dump(base, open(paths[1], "w"))
        if os.path.exists(paths[2]):
            os.remove(paths[2])
        cmd = [GODOT, "--headless", "--path", REPO, "res://tools/bots/train_match.tscn", "--",
               "--port=%d" % (BASE_PORT + i), "--seconds=%d" % seconds, "--map=%s" % size, "--seed=%d" % seed,
               "--swap=%d" % swap, "--candidate=" + paths[0], "--baseline=" + paths[1], "--out=" + paths[2]]
        if FOCUS:
            cmd.append("--focus=" + FOCUS)
        env = dict(os.environ, APPDATA=os.path.join(work, "appdata"))  # Godot's user:// lands here, not in the player's
        low = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
        procs.append((subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, creationflags=low), paths[2]))
    shares = []
    deadline = time.time() + seconds + 150
    for proc, out in procs:
        try:
            proc.wait(timeout=max(1.0, deadline - time.time()))
        except subprocess.TimeoutExpired:
            proc.kill()
        share = None
        try:
            r = json.load(open(out))
            total = r["score"][0] + r["score"][1]
            if r.get("ok") and total >= 8:
                share = r["score"][0] / total
        except Exception:
            pass
        shares.append(share)
    return shares


def write_tres(values, path):
    lines = ['[gd_resource type="Resource" script_class="BotTactics" load_steps=2 format=3]', "",
             '[ext_resource type="Script" path="res://bots/bot_tactics.gd" id="1"]', "", "[resource]", 'script = ExtResource("1")']
    lines += ["%s = %s" % (k, repr(round(float(v), 3))) for k, v in values.items()]
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=4.0)
    ap.add_argument("--work", default=os.path.join(REPO, ".superpowers", "bot_training"))
    ap.add_argument("--parallel", type=int, default=8)
    ap.add_argument("--seconds", type=int, default=100)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--apply")
    ap.add_argument("--versus", help="only play <json> against the starting tactics, --matches times, and print the share")
    ap.add_argument("--matches", type=int, default=24)
    ap.add_argument("--focus", default="", help="a weapon: most bots carry it and only its hits and kills count")
    ap.add_argument("--only", default="", help="comma-separated tactic names to train (default: all)")
    ap.add_argument("--confirm", type=int, default=0, help="matches against the starting tactics once training ends")
    a = ap.parse_args()
    global FOCUS
    FOCUS = a.focus
    all_bounds, defaults = read_bounds_and_defaults()
    bounds = {k: v for k, v in all_bounds.items() if not a.only or k in a.only.split(",")}
    current = os.path.join(REPO, "bots", "tactics.tres")
    if os.path.exists(current):  # start from the tactics the bots play by now
        for m in re.finditer(r"^(\w+) = ([-\d.]+)$", open(current, encoding="utf-8").read(), re.M):
            if m.group(1) in defaults:
                defaults[m.group(1)] = float(m.group(2))
    FIXED.update({k: defaults[k] for k in all_bounds if k not in bounds})
    if a.apply:
        write_tres(json.load(open(a.apply)), os.path.join(REPO, "bots", "tactics.tres"))
        return
    os.makedirs(os.path.join(a.work, "appdata"), exist_ok=True)
    if a.versus:
        cand = json.load(open(a.versus))
        start = {k: defaults[k] for k in all_bounds}
        rng = random.Random(time.time())
        got = []
        for first in range(0, a.matches, a.parallel):
            n = min(a.parallel, a.matches - first)
            jobs = [(cand, start, rng.randrange(1, 10 ** 6), (first + i) % 2, MAPS[(first + i) % len(MAPS)]) for i in range(n)]
            got += [s for s in run_matches(jobs, a.work, a.seconds, None) if s is not None]
        mean = sum(got) / max(1, len(got))
        sd = (sum((s - mean) ** 2 for s in got) / max(1, len(got) - 1)) ** 0.5
        print("share %.3f over %d matches (standard error %.3f)" % (mean, len(got), sd / max(1, len(got)) ** 0.5))
        return
    start_unit = {k: (defaults[k] - bounds[k][0]) / (bounds[k][1] - bounds[k][0]) for k in bounds}
    state_path = os.path.join(a.work, "state.json")
    state = {"gen": 0, "unit": dict(start_unit), "best_unit": dict(start_unit), "best_share": 0.5, "evals": [], "matches": 0}
    if a.resume and os.path.exists(state_path):
        state = json.load(open(state_path))
    log = open(os.path.join(a.work, "log.txt"), "a", encoding="utf-8")

    def say(text):
        log.write(time.strftime("%H:%M:%S ") + text + "\n")
        log.flush()
        print(text, flush=True)

    end = time.time() + a.hours * 3600
    pairs = a.parallel // 2
    rng = random.Random(time.time())
    start_values = to_values(start_unit, bounds)
    empty = 0
    end -= a.confirm / a.parallel * (a.seconds + 15)  # leave time for the confirmation
    say("training %d values for %.1f h, %d matches at a time of %d s" % (len(bounds), a.hours, a.parallel, a.seconds))
    while time.time() + a.seconds + 60 < end:
        unit = state["unit"]
        base = to_values(unit, bounds)
        noise, jobs = [], []
        for p in range(pairs):
            eps = {k: rng.gauss(0.0, 1.0) for k in bounds}
            noise.append(eps)
            seed = rng.randrange(1, 10 ** 6)
            size = rng.choice(MAPS)
            for sign in (1.0, -1.0):  # a nudge and its mirror image, on the same seats and loadouts
                cand = to_values({k: unit[k] + sign * SIGMA * eps[k] for k in bounds}, bounds)
                jobs.append((cand, base, seed, p % 2, size))
        shares = run_matches(jobs, a.work, a.seconds, say)
        state["matches"] += len(jobs)
        grad = {k: 0.0 for k in bounds}
        used = 0
        for p in range(pairs):
            plus, minus = shares[2 * p], shares[2 * p + 1]
            if plus is None or minus is None:
                continue
            used += 1
            for k in bounds:
                grad[k] += (plus - minus) * noise[p][k]
        if used:
            avg = state.setdefault("avg", {k: 0.0 for k in bounds})
            for k in bounds:
                avg[k] = MOMENTUM * avg[k] + (1.0 - MOMENTUM) * grad[k] / used
                unit[k] = min(1.0, max(0.0, unit[k] + RATE * avg[k]))
        state["gen"] += 1
        empty = 0 if used else empty + 1
        if empty >= 3:
            say("stopping: three generations in a row with no finished match")
            break
        got = [s for s in shares if s is not None]
        say("gen %d: %d of %d matches, candidate shares %s" % (state["gen"], len(got), len(jobs), " ".join("%.2f" % s for s in got)))
        if state["gen"] % EVAL_EVERY == 0 and time.time() + a.seconds + 60 < end:
            now_values = to_values(unit, bounds)
            jobs = [(now_values, start_values, rng.randrange(1, 10 ** 6), i % 2, MAPS[i % len(MAPS)]) for i in range(a.parallel)]
            got = [s for s in run_matches(jobs, a.work, a.seconds, say) if s is not None]
            state["matches"] += len(jobs)
            if got:
                share = sum(got) / len(got)
                state["evals"].append({"gen": state["gen"], "share": share, "n": len(got)})
                # The last three checks together: one check alone is too noisy to pick a best by.
                recent = state["evals"][-3:]
                smooth = sum(e["share"] * e["n"] for e in recent) / sum(e["n"] for e in recent)
                say("  vs the starting tactics: %.3f of the kills over %d matches (last three checks: %.3f)" % (share, len(got), smooth))
                if len(recent) == 3 and smooth > state["best_share"]:
                    state["best_share"] = smooth
                    state["best_unit"] = dict(unit)
                    json.dump(to_values(unit, bounds), open(os.path.join(a.work, "best.json"), "w"), indent=1)
                    say("  new best")
        json.dump(state, open(state_path, "w"))
    json.dump(to_values(state["unit"], bounds), open(os.path.join(a.work, "last.json"), "w"), indent=1)
    if a.confirm:
        # The confirmation: the best set (or the last, with no best yet) against the starting tactics.
        pick = state["best_unit"] if state["best_share"] > 0.5 else state["unit"]
        cand = to_values(pick, bounds)
        got = []
        for first in range(0, a.confirm, a.parallel):
            n = min(a.parallel, a.confirm - first)
            jobs = [(cand, start_values, rng.randrange(1, 10 ** 6), (first + i) % 2, MAPS[(first + i) % len(MAPS)]) for i in range(n)]
            got += [s for s in run_matches(jobs, a.work, a.seconds, say) if s is not None]
        if got:
            mean = sum(got) / len(got)
            sd = (sum((s - mean) ** 2 for s in got) / max(1, len(got) - 1)) ** 0.5
            say("confirmation: %.3f over %d matches (standard error %.3f)" % (mean, len(got), sd / len(got) ** 0.5))
            json.dump({"values": cand, "share": mean, "se": sd / len(got) ** 0.5, "n": len(got)}, open(os.path.join(a.work, "confirmed.json"), "w"), indent=1)
    say("done: %d generations, %d matches, best %.3f" % (state["gen"], state["matches"], state["best_share"]))


if __name__ == "__main__":
    main()
