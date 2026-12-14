# Runs a generator against THIS checkout (a git worktree too), in headless Blender. The generators
# name the main folder (~/Documents/creation) in their paths; a thread works in its own worktree and
# must never write into the main folder, so this points those paths at the checkout this file is in.
#   python .claude/skills/blender-core/scripts/run_in_blender.py tools/blender/gen_here.py -- \
#       assets/source/buildings/blockout_py/signs.py "build('panel')"
# Arguments after --: the generator (repo-relative), then Python to run once it is loaded. A
# snippet starting with "pre:" runs before the generator instead (e.g. "pre:DETAIL=False").
import os, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/")
MAIN = "~/Documents/creation"
_expanduser = os.path.expanduser


def _here(p):
    if isinstance(p, str) and p.startswith(MAIN):
        return HERE + p[len(MAIN):]
    return _expanduser(p)


os.path.expanduser = _here
args = sys.argv[sys.argv.index("--") + 1:]
ns = {"__name__": "__gen__"}
for code in args[1:]:
    if code.startswith("pre:"):
        exec(code[4:], ns)
exec(compile(open(os.path.join(HERE, args[0]), encoding="utf-8").read(), args[0], "exec"), ns)
for code in args[1:]:
    if not code.startswith("pre:"):
        exec(code, ns)
print("@@JSON@@ {\"ok\": true, \"root\": \"%s\"}" % HERE)
