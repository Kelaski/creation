# Builds one gun from any checkout (a thread worktree too), headless:
#   blender -b --factory-startup --python build_gun.py -- <worktree> <gun> [--bias=x] [--out=dir]
import sys, os
a = sys.argv[sys.argv.index("--")+1:]
root, gun = a[0].replace("\\","/").rstrip("/")+"/", a[1]
opt = dict(x[2:].split("=",1) for x in a[2:] if "=" in x)
src = open(root+"assets/source/weapons/weapons_py/weapons.py",encoding="utf-8").read()
src = src.replace('os.path.expanduser("~/Documents/creation/', '("'+root)
src = src.replace('OUT = ROOT + ', 'ROOT = "%s"\nOUT = ROOT + ' % root)
g = {"NO_BUILD": True, "__name__": "gunbuild"}
exec(compile(src,"weapons.py","exec"), g)
g["GUN_STATS"] = "stats" in a
g["WEAR_BIAS"] = float(opt.get("bias", 0))
if "out" in opt:
    g["OUT"] = opt["out"].replace("\\","/")+"/"
    blend_root = opt["out"].replace("\\","/")+"/"
    os.makedirs(blend_root+"assets/source/weapons", exist_ok=True)
    g["ROOT"] = blend_root
g["build"](gun)
