"""Check the six combinations independently on a unit-cell occupancy grid."""
import unittest
from pathlib import Path
from xml.etree import ElementTree

from draw import comparison
from floorplan import BANK, CORES, plan


class LayoutTests(unittest.TestCase):
    def test_fixed_capacity(self):
        for case in CORES:
            for n in BANK:
                self.assertEqual(plan(case, n)["words_per_bank"] * n * 4, 8192)

    def test_slot_counts(self):
        for case, expected in {"open": (6, 8), "channels": (0, 8), "compact": (4, 4)}.items():
            for n, slots in zip((4, 8), expected):
                p = plan(case, n)
                self.assertEqual(p["slots"], slots)
                self.assertEqual(len(p["boxes"]), n if n <= slots else 0)

    def test_clearances(self):
        for case, (width, height, channels) in CORES.items():
            for banks in BANK:
                free = {(x, y) for x in range(width) for y in range(height)
                        if not any(a <= x < b for a, b in channels)}
                for x, y, w, h in plan(case, banks)["boxes"]:
                    self.assertEqual((w, h), BANK[banks])
                    halo = {(u, v) for u in range(x-1, x+w+1) for v in range(y-1, y+h+1)}
                    self.assertTrue(halo <= free, (case, banks, x, y))
                    free -= halo

    def test_figure_matches_code(self):
        svg = comparison([plan(c, n) for c in CORES for n in BANK])
        ElementTree.fromstring(svg)
        self.assertEqual(svg, Path(__file__).with_name("comparison.svg").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
