# Puts a generator built on lib.py on the style kit (docs/art/style-kit.md). Exec it right after
# lib.py; kit.py (furniture) and street_zfix.py do, and detail.py, props.py and signs.py
# come through kit.py:
#   exec(open(ROOT + "assets/source/style/use_kit.py").read())
# The kit runs in its own namespace, STYLE, sharing lib.py's COLORS / EMIT tables: style_kit.py's
# column() and join() would replace the generators' own.
#   roles({role: swatch name})   colors for COLORS.update / EMIT.update
#   flatten_colors(o)            the last step for a finished, joined mesh: its flat bk_* colors
#                                become painted, shaded vertex colors (style_kit.py paint)
STYLE = {"ROOT": ROOT, "COLORS": COLORS, "EMIT": EMIT, "EMIT_STRENGTH": EMIT_STRENGTH}
exec(open(ROOT + "assets/source/style/style_kit.py").read(), STYLE)
_BACKS = {}   # its own namespace too: the generators reuse short helper names
exec(open(ROOT + "assets/source/style/close_backs.py").read(), _BACKS)
close_backs = _BACKS["close_backs"]
settle_fronts = _BACKS["settle_fronts"]
_SHOTS = {}
exec(open(ROOT + "assets/source/style/shot_shapes.py").read(), _SHOTS)
shot_shapes = _SHOTS["shot_shapes"]
fit_bodies = _SHOTS["fit_bodies"]
STYLE["use_palette"]()
roles = STYLE["roles"]
COLORS.update(roles(STYLE["LIB_ROLES"]))


def flatten_colors(o, ground_z=0.0):
    """ground_z: where the darker foot starts (None: the mesh's lowest point, for what hangs on a
    wall). Returns how many materials it merged."""
    return STYLE["paint"](o, ground_z)
