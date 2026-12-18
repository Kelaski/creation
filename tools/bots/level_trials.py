"""What makes a Scrapyard level harder: plays Normal with one setting changed at a time.

    python tools/bots/level_trials.py      about 700 matches, 13 at a time; results print at the end

Open question in docs/decisions/2026-12-12-scrapyard-training.md."""
import json
import os
import statistics as s
import sys

R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(R, "tools", "bots"))
import train_scrapyard as t
V={"normal":{}, "damage 1.4":{"damage":1.4}, "damage 2":{"damage":2.0}, "health 1.3":{"health":1.3}, "health 1.7":{"health":1.7}, "tricks from 1":{"tricks_from":1}, "dmg 1.7 hp 1.5":{"damage":1.7,"health":1.5}}
N=100
p=t.Pool(R+"/.superpowers/ablate",13,180)
got=p.play([{"level":"normal","level_set":v,"seed":5*10**8+i} for i in range(N) for v in V.values()])
json.dump(got,open(R+"/.superpowers/ablate/res.json","w"))
for j,n in enumerate(V):
    rs=[r for r in got[j::len(V)] if r]; k=len(rs)
    print("%-15s %d runs: lasted %.0f (se %.0f) kills %.1f (se %.1f) wiped %.0f%%"%(n,k,*t.mean_se([r["time"] for r in rs]),*t.mean_se([r["kills"] for r in rs]),100*s.mean(r["wiped"] for r in rs)),flush=True)
