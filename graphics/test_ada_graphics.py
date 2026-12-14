"""Exact-count tests: a visual that fails its count fails the build."""
import math
import re
import unittest

from ada_graphics import (
    base_ten_blocks,
    dot_array,
    fraction_bar,
    number_line,
    plot_function,
    ten_frame,
)


class TestExactCounts(unittest.TestCase):
    def test_ten_frame_counts(self):
        for n in (0, 1, 5, 10, 11, 19, 20):
            self.assertEqual(ten_frame(n).count('class="dot"'), n, n)

    def test_dot_array_counts(self):
        for n in (0, 1, 11, 13, 37):
            self.assertEqual(dot_array(n).count('class="dot"'), n, n)

    def test_fraction_bar_equal_parts(self):
        svg = fraction_bar(2, 3)
        self.assertEqual(svg.count('class="part'), 3)
        self.assertEqual(svg.count('class="part shaded"'), 2)
        widths = [float(w) for w in re.findall(r'class="part[^>]*width="([\d.]+)"', svg)]
        self.assertEqual(len(widths), 3)
        self.assertAlmostEqual(max(widths) - min(widths), 0.0, places=3)

    def test_number_line_ticks(self):
        self.assertEqual(number_line(0, 10).count('class="tick"'), 11)
        self.assertEqual(number_line(0, 1, 0.25).count('class="tick"'), 5)
        self.assertIn('class="mark"', number_line(0, 10, 1, mark=7))

    def test_base_ten_units(self):
        for n in (0, 7, 42, 305, 999):
            self.assertEqual(base_ten_blocks(n).count('class="unit"'), n, n)

    def test_plot_function_points(self):
        svg = plot_function(lambda x: x * x, -3, 3, 0, 9, samples=60)
        points = re.search(r'class="curve" points="([^"]*)"', svg).group(1).split()
        self.assertEqual(len(points), 61)
        svg = plot_function(math.sin, -math.pi, math.pi, -1.5, 1.5, samples=100)
        points = re.search(r'class="curve" points="([^"]*)"', svg).group(1).split()
        self.assertEqual(len(points), 101)

    def test_invalid_inputs_raise(self):
        for call in (
            lambda: ten_frame(21),
            lambda: dot_array(-1),
            lambda: fraction_bar(4, 3),
            lambda: number_line(0, 10, 3),
            lambda: base_ten_blocks(1000),
        ):
            with self.assertRaises(ValueError):
                call()

    def test_every_svg_has_description(self):
        for svg in (
            ten_frame(11), dot_array(3), number_line(0, 5),
            fraction_bar(1, 4), base_ten_blocks(12),
            plot_function(lambda x: x),
        ):
            self.assertIn("<desc>", svg)


if __name__ == "__main__":
    unittest.main()
