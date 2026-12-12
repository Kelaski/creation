"""Training for Scrapyard (docs/decisions/2026-12-12-scrapyard-training.md): the robots' tactics
(RobotTactics) against a team of bots, and the bots' tactics against robots (BotRobotTactics).

An evolution strategy: each generation tries random nudges of the current tactics and their mirror
images, each in its own headless run (tools/bots/train_scrapyard.tscn, the same wave, loadouts and
seed for a nudge and its mirror), and moves the tactics toward the nudges that did better. The two
sides take turns, each learning against the other's latest. Only values in the two BOUNDS tables
move, each inside its bounds; robot speeds, health, damage and the rev-up warning never do.

    python tools/bots/train_scrapyard.py train --work <dir> --until 08:15 --plan bots:60,robots:90
    python tools/bots/train_scrapyard.py versus --work <dir> --side robots --file <json> [--base <json>] [--against <json>] --runs 200
    python tools/bots/train_scrapyard.py levels --work <dir> --runs 40      each difficulty as the game plays it
    python tools/bots/train_scrapyard.py apply --side robots|bots --file <json> --to <tres>

Started again with the same --work it goes on where it stopped. Godot copies run headless at low
priority with their own user folder and ports; each has a timeout, and one that fails is left out.
"""
import argparse
import concurrent.futures
import json
import math
import os
import queue
import random
import re
import subprocess
import time

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
GODOT = os.environ.get("GODOT") or os.path.expanduser("~/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64.exe")
BASE_PORT = 29200
SIGMA = 0.15       # size of a nudge, as a share of each value's allowed range
RATE = 0.06        # how far a generation's average moves the tactics
MOMENTUM = 0.85
SIDES = {"robots": ("modes/scrapyard/robot_tactics.gd", "RobotTactics"), "bots": ("bots/bot_robot_tactics.gd", "BotRobotTactics")}


def read_side(side):
    text = open(os.path.join(REPO, SIDES[side][0]), encoding="utf-8").read()
    block = text[text.index("const BOUNDS"):text.index("\n}", text.index("const BOUNDS"))]
    bounds = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r'"(\w+)": \[([-\d.]+), ([-\d.]+)\]', block)}
    start = {k: float(re.search(r"@export var %s: float = ([-\d.]+)" % k, text).group(1)) for k in bounds}
    return bounds, start


def to_unit(v, b):
    return {k: (v[k] - b[k][0]) / (b[k][1] - b[k][0]) for k in b}


def to_values(u, b):
    return {k: round(b[k][0] + min(1.0, max(0.0, u[k])) * (b[k][1] - b[k][0]), 4) for k in b}


def score(side, r):
    """Robots: health taken off the bots for health lost, and how fast. Bots: the reverse, and how
    much they took off robots at all (so hiding is no answer)."""
    trade = math.log((r["bot_hp"] + 30.0) / (r["robot_hp"] + 60.0))
    if side == "robots":
        return trade + 0.3 * math.log((r["bot_hp"] + 30.0) / (r["time"] + 10.0))
    return -trade + 0.3 * math.log(r["robot_hp"] + 60.0)


class Pool:
    """Runs matches side by side, each worker with its own port and user folder."""

    def __init__(self, work, parallel, seconds):
        self.work, self.seconds = work, seconds
        self.slots = queue.Queue()
        for i in range(parallel):
            os.makedirs(os.path.join(work, "w%d" % i, "appdata"), exist_ok=True)
            self.slots.put(i)
        self.ex = concurrent.futures.ThreadPoolExecutor(parallel)

    def _one(self, job):
        slot = self.slots.get()
        try:
            d = os.path.join(self.work, "w%d" % slot)
            out = os.path.join(d, "out.json")
            if os.path.exists(out):
                os.remove(out)
            for name in [n for n in SIDES if n in job]:
                with open(os.path.join(d, name + ".json"), "w") as f:
                    json.dump(job[name], f)
            with open(os.path.join(d, "level.json"), "w") as f:
                json.dump(job.get("level_set", {}), f)
            rng = random.Random(job["seed"])
            cmd = [GODOT, "--headless", "--path", REPO, "--fixed-fps", "60", "res://tools/bots/train_scrapyard.tscn", "--",
                   "--port=%d" % (BASE_PORT + slot), "--seconds=%d" % self.seconds, "--wave=%d" % rng.choice([2, 3, 3, 4, 5]),
                   "--bots=%d" % rng.choice([2, 3, 3, 4]), "--seed=%d" % job["seed"], "--out=" + out,
                   "--level=" + job.get("level", "normal"), "--level-set=" + os.path.join(d, "level.json")]
            cmd += [flag + os.path.join(d, n + ".json") for n, flag in (("robots", "--robots="), ("bots", "--bot-tactics=")) if n in job]
            env = dict(os.environ, APPDATA=os.path.join(d, "appdata"))
            flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
            p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, creationflags=flags)
            try:
                p.wait(timeout=180)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
                return None
            with open(out) as f:
                r = json.load(f)
            return r if r.get("ok") else None
        except Exception:
            return None
        finally:
            self.slots.put(slot)

    def play(self, jobs):
        return list(self.ex.map(self._one, jobs))


def mean_se(v):
    m = sum(v) / max(1, len(v))
    return m, (sum((x - m) ** 2 for x in v) / max(1, len(v) - 1) / max(1, len(v))) ** 0.5


def versus(pool, side, new, old, other, runs, seed0):
    """Plays `new` and `old` on the same seeds against `other`. Returns the numbers to report."""
    o = "bots" if side == "robots" else "robots"
    jobs = []
    for i in range(runs):
        for v in (new, old):
            jobs.append({side: v, o: other, "seed": seed0 + i})
    got = pool.play(jobs)
    pairs = [(a, b) for a, b in zip(got[0::2], got[1::2]) if a and b]
    diff, se = mean_se([score(side, a) - score(side, b) for a, b in pairs])
    out = {"pairs": len(pairs), "diff": diff, "se": se}
    for name, i in (("new", 0), ("old", 1)):
        rs = [p[i] for p in pairs]
        n = max(1, len(rs))
        out[name] = {"time": sum(r["time"] for r in rs) / n, "kills": sum(r["kills"] for r in rs) / n, "bot_hp": sum(r["bot_hp"] for r in rs) / n,
                     "robot_hp": sum(r["robot_hp"] for r in rs) / n, "wiped": sum(bool(r["wiped"]) for r in rs) / n,
                     "hurt_per_1000": 1000.0 * sum(r["bot_hp"] for r in rs) / max(1.0, sum(r["robot_hp"] for r in rs))}
    return out


def train(a, pool, say):
    state_path = os.path.join(a.work, "state.json")
    sides = {s: read_side(s) for s in SIDES}
    if os.path.exists(state_path):
        st = json.load(open(state_path))
        say("going on from generation %d" % st["gen"])
    else:
        st = {"gen": 0, "runs": 0, "spent": {}, "sd": {}, "checks": []}
        for s, (b, start) in sides.items():
            st[s] = {"unit": to_unit(start, b), "avg": {k: 0.0 for k in b}}
    h, m = map(int, a.until.split(":"))
    now = time.localtime()
    end = time.mktime((now.tm_year, now.tm_mon, now.tm_mday, h, m, 0, 0, 0, -1))
    plan = [(p.split(":")[0], float(p.split(":")[1]) * 60) for p in a.plan.split(",")]
    rng = random.Random()
    for pi, (side, want) in enumerate(plan):
        bounds, start = sides[side]
        key = "%d:%s" % (pi, side)
        other = "bots" if side == "robots" else "robots"
        while st["spent"].get(key, 0.0) < want and time.time() + 100 < end:
            t0 = time.time()
            unit, avg = st[side]["unit"], st[side]["avg"]
            cur_other = to_values(st[other]["unit"], sides[other][0])
            eps, jobs = [], []
            for p in range(a.parallel):
                e = {k: rng.gauss(0, 1) for k in bounds}
                eps.append(e)
                seed = rng.randrange(1, 10 ** 8)
                for sign in (1, -1):
                    jobs.append({side: to_values({k: unit[k] + sign * SIGMA * e[k] for k in bounds}, bounds), other: cur_other, "seed": seed})
            got = pool.play(jobs)
            st["runs"] += len(jobs)
            d = [(score(side, got[2 * i]) - score(side, got[2 * i + 1]), eps[i]) for i in range(len(eps)) if got[2 * i] and got[2 * i + 1]]
            ok = [r for r in got if r]
            st["gen"] += 1
            if len(d) >= 4:
                sd = (sum(x * x for x, _ in d) / len(d)) ** 0.5
                st["sd"][side] = 0.9 * st["sd"].get(side, sd) + 0.1 * sd
                for k in bounds:
                    g = sum(x * e[k] for x, e in d) / len(d) / max(st["sd"][side], 1e-6)
                    avg[k] = MOMENTUM * avg[k] + (1 - MOMENTUM) * g
                    unit[k] = min(1.0, max(0.0, unit[k] + RATE * avg[k]))
            else:
                say("  only %d pairs finished; nothing learned" % len(d))
                time.sleep(5)
            if ok:
                say("gen %d %s: %d of %d runs, mean %.0f s, %.1f kills, score %.3f" % (st["gen"], side, len(ok), len(jobs),
                    sum(r["time"] for r in ok) / len(ok), sum(r["kills"] for r in ok) / len(ok), sum(score(side, r) for r in ok) / len(ok)))
            if st["gen"] % 12 == 0 and time.time() + 200 < end:
                v = versus(pool, side, to_values(unit, bounds), start, cur_other, a.parallel * 2, rng.randrange(10 ** 8, 2 * 10 ** 8))
                st["runs"] += a.parallel * 4
                st["checks"].append(dict(v, gen=st["gen"], side=side))
                say("  %s now vs the start: %+.3f (se %.3f), time %.0f vs %.0f s, kills %.1f vs %.1f" % (side, v["diff"], v["se"], v["new"]["time"], v["old"]["time"], v["new"]["kills"], v["old"]["kills"]))
            st["spent"][key] = st["spent"].get(key, 0.0) + time.time() - t0
            for s in SIDES:
                json.dump(to_values(st[s]["unit"], sides[s][0]), open(os.path.join(a.work, s + "_now.json"), "w"), indent=1)
            with open(state_path + ".new", "w") as f:
                json.dump(st, f)
            os.replace(state_path + ".new", state_path)
        json.dump(to_values(st[side]["unit"], bounds), open(os.path.join(a.work, "%s_phase%d.json" % (side, pi)), "w"), indent=1)
        say("phase %s over" % key)
    say("done: %d generations, %d runs" % (st["gen"], st["runs"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["train", "versus", "levels", "apply"])
    ap.add_argument("--work", default=os.path.join(REPO, ".superpowers", "scrapyard_training"))
    ap.add_argument("--parallel", type=int, default=14)
    ap.add_argument("--seconds", type=int, default=90)
    ap.add_argument("--until", default="08:15")
    ap.add_argument("--plan", default="bots:60,robots:90,bots:30,robots:30")
    ap.add_argument("--side", choices=list(SIDES))
    ap.add_argument("--file")
    ap.add_argument("--base")
    ap.add_argument("--against")
    ap.add_argument("--runs", type=int, default=100)
    ap.add_argument("--to")
    a = ap.parse_args()
    if a.what == "apply":
        src, cls = SIDES[a.side]
        v = json.load(open(a.file))
        lines = ['[gd_resource type="Resource" script_class="%s" load_steps=2 format=3]' % cls, "",
                 '[ext_resource type="Script" path="res://%s" id="1"]' % src, "", "[resource]", 'script = ExtResource("1")']
        lines += ["%s = %s" % (k, round(float(x), 3)) for k, x in v.items()]
        open(a.to, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
        return
    os.makedirs(a.work, exist_ok=True)
    log = open(os.path.join(a.work, "log.txt"), "a", encoding="utf-8")

    def say(t):
        log.write(time.strftime("%H:%M:%S ") + t + "\n")
        log.flush()
        print(t, flush=True)

    pool = Pool(a.work, a.parallel, a.seconds)
    if a.what == "train":
        train(a, pool, say)
    elif a.what == "levels":
        names = ["easy", "normal", "hard", "nightmare"]
        got = pool.play([{"level": n, "seed": 4 * 10 ** 8 + i} for i in range(a.runs) for n in names])
        with open(os.path.join(a.work, "levels.json"), "w") as f:
            json.dump(got, f)
        for j, n in enumerate(names):
            rs = [got[i * 4 + j] for i in range(a.runs) if all(got[i * 4:i * 4 + 4])]
            k = max(1, len(rs))
            say("%-9s %d runs: lasted %.0f s, %.1f kills, wiped %.0f%%, health lost per 1000 taken off robots %.0f, score %.2f (se %.2f)" % ((n, len(rs),
                sum(r["time"] for r in rs) / k, sum(r["kills"] for r in rs) / k, 100.0 * sum(bool(r["wiped"]) for r in rs) / k,
                1000.0 * sum(r["bot_hp"] for r in rs) / max(1.0, sum(r["robot_hp"] for r in rs))) + mean_se([score("robots", r) for r in rs])))
    else:
        o = "bots" if a.side == "robots" else "robots"
        load = lambda f, s: json.load(open(f)) if f else read_side(s)[1]
        say("versus " + json.dumps(versus(pool, a.side, load(a.file, a.side), load(a.base, a.side), load(a.against, o), a.runs, 3 * 10 ** 8)))


if __name__ == "__main__":
    main()
