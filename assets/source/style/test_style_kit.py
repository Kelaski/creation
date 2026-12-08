# Plain-Python checks of the style kit's data and math (no Blender needed):
#   python3 -m unittest assets/source/style/test_style_kit.py
# The Blender-side functions (paint, shade, the detail helpers) are checked by building the sample
# sheet (style_sample.py) and tests/headless/style_kit_check on its export.
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))


def load_kit():
    g = {"ROOT": REPO + os.sep, "__name__": "style_kit"}
    with open(os.path.join(HERE, "style_kit.py")) as f:
        exec(compile(f.read(), "style_kit.py", "exec"), g)
    return g


def lib_colors():
    """Every name -> color literal in lib.py (COLORS and EMIT), parsed as text."""
    txt = open(os.path.join(REPO, "assets/source/buildings/blockout_py/lib.py")).read()
    pat = re.compile(r'"([a-z0-9_]+)":\s*\(\s*([0-9.]+),\s*([0-9.]+),\s*([0-9.]+)\s*\)')
    return {m.group(1): tuple(float(x) for x in m.groups()[1:]) for m in pat.finditer(txt)}


class PaletteTest(unittest.TestCase):
    def setUp(self):
        self.k = load_kit()

    def test_size_and_families(self):
        sw = self.k["PALETTE"]
        self.assertTrue(40 <= len(sw) <= 80, len(sw))
        fams = {s["family"] for s in sw.values()}
        for f in ("wall", "masonry", "trim", "roof_ground", "wood", "metal", "neutral", "accent", "glow"):
            self.assertIn(f, fams)

    def test_colors_in_range(self):
        for name, c in self.k["SWATCH"].items():
            self.assertEqual(len(c), 3, name)
            for v in c:
                self.assertTrue(0.0 <= v <= 1.0, name)

    def test_same_name_same_value_as_lib(self):
        lib = lib_colors()
        for name, c in self.k["SWATCH"].items():
            if name in lib:
                for a, b in zip(c, lib[name]):
                    self.assertAlmostEqual(a, b, places=3, msg=name)

    def test_trim_contrast(self):
        k = self.k
        for name, s in k["PALETTE"].items():
            if s["family"] in ("wall", "masonry") and "trim" in s:
                self.assertIn(s["trim"], k["SWATCH"], name)
                self.assertGreaterEqual(k["contrast"](k["swatch"](name), k["swatch"](s["trim"])),
                                        k["MIN_TRIM_CONTRAST"], name)

    def test_swatch_unknown_name(self):
        with self.assertRaises(KeyError):
            self.k["swatch"]("no_such_color")

    def test_on_palette(self):
        k = self.k
        self.assertTrue(k["on_palette"](k["swatch"]("brick")))
        # A shaded swatch (gray multiplier) still counts.
        self.assertTrue(k["on_palette"](tuple(v * 0.7 for v in k["swatch"]("brick"))))
        self.assertFalse(k["on_palette"]((0.13, 0.77, 0.21)))


class BevelTest(unittest.TestCase):
    def setUp(self):
        self.k = load_kit()

    def test_classes(self):
        for cls in ("building", "prop", "character", "weapon", "weapon_cut", "ability"):
            self.assertIn(cls, self.k["BEVEL"])

    def test_quarter_clamp(self):
        bw = self.k["bevel_width"]
        self.assertAlmostEqual(bw("building", (2.0, 3.0, 1.0)), 0.03)
        self.assertAlmostEqual(bw("building", (2.0, 0.04, 1.0)), 0.01)


class ShadeTest(unittest.TestCase):
    def setUp(self):
        self.sv = load_kit()["shade_value"]

    def test_foot_darker_than_top(self):
        self.assertLess(self.sv(0.0, 0.0, 0.0, 0.0), self.sv(2.0, 1.0, 0.0, 0.0))

    def test_crease_darker_edge_lighter(self):
        flat = self.sv(2.0, 0.5, 0.0, 0.0)
        self.assertLess(self.sv(2.0, 0.5, 0.6, 0.0), flat)
        self.assertGreater(self.sv(2.0, 0.5, -0.6, 0.0), flat)

    def test_underside_darker(self):
        self.assertLess(self.sv(2.0, 0.5, 0.0, -1.0), self.sv(2.0, 0.5, 0.0, 1.0))

    def test_range(self):
        for f in (0.0, 0.3, 5.0):
            for r in (0.0, 0.5, 1.0):
                for c in (-1.0, 0.0, 1.0):
                    for n in (-1.0, 0.0, 1.0):
                        v = self.sv(f, r, c, n)
                        self.assertTrue(0.45 <= v <= 1.05, (f, r, c, n, v))


class SpacingTest(unittest.TestCase):
    def test_spaced(self):
        sp = load_kit()["spaced"]
        xs = sp(0.0, 4.0, 1.0)
        self.assertEqual(len(xs), 5)
        self.assertAlmostEqual(xs[0], 0.0)
        self.assertAlmostEqual(xs[-1], 4.0)
        pts = sp((0.0, 0.0, 0.0), (3.0, 0.0, 4.0), 1.7)  # 5 m: 3 gaps of 1.67
        self.assertEqual(len(pts), 4)
        self.assertAlmostEqual(pts[1][2], 4.0 / 3.0)


class OverlapTest(unittest.TestCase):
    def setUp(self):
        self.area = load_kit()["overlap_area"]
        self.t = [(0, 0), (1, 0), (0, 1)]

    def test_same_triangle_either_winding(self):
        self.assertAlmostEqual(self.area(self.t, self.t), 0.5)
        self.assertAlmostEqual(self.area(self.t, self.t[::-1]), 0.5)

    def test_partial(self):
        self.assertAlmostEqual(self.area(self.t, [(0.5, 0), (1.5, 0), (0.5, 1)]), 0.125)

    def test_shared_edge_and_apart(self):
        self.assertAlmostEqual(self.area(self.t, [(1, 0), (1, 1), (0, 1)]), 0.0)
        self.assertAlmostEqual(self.area(self.t, [(5, 5), (6, 5), (5, 6)]), 0.0)


if __name__ == "__main__":
    unittest.main()
