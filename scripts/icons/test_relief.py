"""Run on the icon authoring Mac with the same environment as relief.py."""

import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import herbarium as h
import numpy as np
from PIL import Image
from relief import tile_edge


class ReliefTests(unittest.TestCase):
    def test_launcher_contours_close_over_the_original_mark(self):
        # The upper sheet and the crescent meet the same left/right keylines.
        (layers,) = h.load("Slopapp").tools
        for points in (layers.front, layers.back):
            xs, ys = zip(*points)
            self.assertAlmostEqual(min(xs), -383, delta=2)
            self.assertAlmostEqual(max(xs), 383, delta=2)
            self.assertGreater(len(set(points)), 64)
            self.assertGreater(max(ys), min(ys))
        self.assertLess(max(y for x, y in layers.back), 0)

    def test_tool_placement_invalidates_the_photograph(self):
        spec = h.load("Paper")
        (pen,) = spec.tools
        shifted = replace(spec, tools=(replace(pen, x=pen.x + 32),))
        self.assertNotEqual(h.relief_key(spec), h.relief_key(shifted))
        with self.assertRaisesRegex(ValueError, "stale Day.png"):
            h.icon_files(shifted)

    def test_tool_validation_without_blender(self):
        spec = h.load("Devkit")
        self.assertFalse(h.check(spec)[0])
        bad = replace(spec, tools=(h.Tool("typo", 0, 0, float("nan")),), relief=None)
        errors, _ = h.check(bad)
        self.assertIn("unknown tool model 'typo'", errors)
        self.assertIn("typo: expected finite coordinates and angle", errors)
        self.assertIn("3D tools require a relief recipe", errors)

    def test_mask_and_tooling(self):
        # Average alpha coverage across the eight symmetric half-corners. Each
        # column's missing coverage gives the subpixel position of the outline.
        with TemporaryDirectory() as tmp:
            proof = str(Path(tmp) / "mask.png")
            h.ictool(h.icon_doc("Slopapp"), proof, "Default", 1024, 2)
            with Image.open(proof) as image:
                self.assertEqual(image.size, (2048, 2048))
                a = np.asarray(image.getchannel("A"), dtype=float) / 255
        covered = (a + a[::-1] + a[:, ::-1] + a[::-1, ::-1]) / 4
        x = (np.arange(1024) + 0.5) / 2
        y = (1 - (covered + covered.T)[:1024, :1024] / 2).sum(axis=0) / 2
        half = x >= y
        x, y = x[half], y[half]
        slope = np.gradient(y, x)
        for distance in (0, 46, 60):
            offset = distance / np.hypot(slope, 1)
            measured = tile_edge(x - slope * offset, y + offset)
            np.testing.assert_allclose(measured, distance, atol=0.35)

    def test_build_preserves_photographs(self):
        spec = h.load("Tidy")
        with TemporaryDirectory() as tmp:
            doc = h.icon_doc("Tidy", tmp)
            self.assertTrue(h.write_icon(spec, doc))
            self.assertFalse(h.write_icon(spec, doc))
            self.assertEqual(h.read_tree(doc), h.read_tree(h.icon_doc("Tidy")))

    def test_swapped_or_truncated_photographs_fail(self):
        spec = h.load("Tidy")
        day = (Path(h.icon_doc("Tidy")) / "Assets/Day.png").read_bytes()
        for dark in (day, day[:1024], b""):
            with self.assertRaisesRegex(ValueError, "Dark.png"):
                h.icon_files(spec, {"Day.png": day, "Dark.png": dark})

    def test_stale_recipe_never_replaces_the_document(self):
        spec = h.load("Gauge")
        changed = replace(spec, relief={**spec.relief, "face": ("ceramic", 80, 32)})
        with TemporaryDirectory() as tmp:
            doc = h.icon_doc(spec.name, tmp)
            h.write_icon(spec, doc)
            original = h.read_tree(doc)
            with self.assertRaisesRegex(ValueError, "stale"):
                h.write_icon(changed, doc)
            self.assertEqual(h.read_tree(doc), original)


if __name__ == "__main__":
    unittest.main()
