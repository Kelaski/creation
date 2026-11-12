"""Checks compare_net.py on made-up logs: what it explains (and only reports) and what still fails.

    python -I tests/tools/test_compare_net.py

* The join window (before the joiner's clock sync settles) is reported, not judged: a big
  correction or a view_tick far behind in it is INFO.
* A tick the host never simulated for the client (all copies of its input lost) is listed as INFO,
  and an AMMO mismatch right after it is marked as such, but still fails (that explanation was not
  confirmed on a real failing run).
* A bad view_tick after the clock settled still fails.
* The hit-rate gate counts only shots fired after the clock settled; the join window's own hit
  rate is INFO. If the clock never settles the run fails (nothing silently becomes INFO).
Prints PASS/FAIL lines and TEST PASS / TEST FAIL; exits 0 on a pass.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
COMPARE = os.path.join(HERE, "compare_net.py")
TICKS = range(100, 700)
JOIN_END = 160  # the clock is off until here
SKIP = 400  # the host never simulated this tick for the client
RTT = 0.15

failed = 0


def check(ok, what):
    global failed
    print(("PASS " if ok else "FAIL ") + what)
    failed += 0 if ok else 1


def logs(extra_ammo_bad=(), late_vt_bad=(), skip_ammo_bad=False, join_shots_miss=False, settled_miss=False, never_settle=False):
    host, client = ["HOSTPOS 0 0 0 0 0 0"], ["AUTH ok"]
    for t in TICKS:
        joining = t < JOIN_END and not never_settle  # never_settle: only the clock stays off
        cz = 0.3 if joining else 0.0  # the join window: a 0.3 m correction
        client.append("POS %d 0 0 %.3f" % (t, cz))
        client.append("CLK %d %.4f %.3f" % (t, 0.05 if t < JOIN_END or never_settle else 0.001, RTT))
        if t != SKIP:
            host.append("POS %d 0 0 0" % t)
        ammo = 20 - (t // 10) % 20
        ca = ammo + (1 if (skip_ammo_bad and SKIP < t <= SKIP + 4) or t in extra_ammo_bad else 0)
        client.append("AMMO %d %d" % (t, ca))
        if t != SKIP:
            host.append("AMMO %d %d" % (t, ammo))
        vt = t - 50 if joining or t in late_vt_bad else t - 2
        client.append("VT %d %d" % (t, vt))
        host.append("VT %d %d" % (t, vt))
        host.append("TPOS %d %.4f 0" % (t, (t % 50) * 0.2))
        if t % 10 == 0:
            client.append("SHOT %d 0 0 0" % t)
            host.append("HSHOT %d %d %d false" % (t, t, vt))
            if not (join_shots_miss and joining) and not (settled_miss and t % 20 == 0 and not joining):
                host.append("HIT %d %d 10" % (t, t))
    client.append("CONFIRMS 60")
    return host, client


def run(host, client):
    d = tempfile.mkdtemp()
    hp, cp = os.path.join(d, "host.log"), os.path.join(d, "client.log")
    for path, lines in ((hp, host), (cp, client)):
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    r = subprocess.run([sys.executable, "-I", COMPARE, hp, cp, "--max-corr", "0.25", "--max-rate", "1.0",
                        "--combat", "--min-hit", "0.95", "--max-view-lag", "24"], capture_output=True, text=True)
    return r.returncode, r.stdout


def lines_with(out, prefix, word):
    return [l for l in out.splitlines() if l.startswith(prefix) and word in l]


code, out = run(*logs())
check(code == 0, "join window and a host-skipped tick alone: the run passes (exit %d)\n%s" % (code, out))
check(lines_with(out, "INFO", "join window"), "the join window is reported as INFO")
check(lines_with(out, "INFO", str(SKIP)), "the host-skipped tick %d is reported as INFO" % SKIP)
check(not lines_with(out, "FAIL", ""), "nothing fails")

code, out = run(*logs(skip_ammo_bad=True))
check(code != 0 and lines_with(out, "FAIL", "4 of them within one round trip"), "ammo off right after a host-skipped tick: marked, and still fails\n%s" % out)

code, out = run(*logs(extra_ammo_bad=(600,)))
check(code != 0 and lines_with(out, "FAIL", "ammo"), "an ammo mismatch not after a skipped tick still fails\n%s" % out)

code, out = run(*logs(late_vt_bad=(500,)))
check(code != 0 and lines_with(out, "FAIL", "view_tick"), "a bad view_tick after the clock settled still fails\n%s" % out)

code, out = run(*logs(join_shots_miss=True))
check(code == 0 and not lines_with(out, "FAIL", ""), "every join-window shot missing: the run still passes\n%s" % out)
check(lines_with(out, "INFO", "join window hit rate"), "the join window's hit rate is reported as INFO\n%s" % out)

code, out = run(*logs(settled_miss=True))
check(code != 0 and lines_with(out, "FAIL", "hit rate"), "misses after the clock settled still fail the hit rate\n%s" % out)

code, out = run(*logs(never_settle=True))
check(code != 0 and lines_with(out, "FAIL", "settle"), "a clock that never settles fails the run\n%s" % out)

print("TEST PASS" if failed == 0 else "TEST FAIL (%d)" % failed)
sys.exit(1 if failed else 0)
