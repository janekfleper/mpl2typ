import tempfile
import unittest
from pathlib import Path

import matplotlib.figure
import matplotlib.patches

from mpl2typ import Figure


class AxisTransformTests(unittest.TestCase):
    def setUp(self):
        self.figure = matplotlib.figure.Figure()
        self.ax = self.figure.subplots()
        self.ax.set(xlim=(12, 36), ylim=(-8, -2))

    def render(self):
        with tempfile.TemporaryDirectory() as directory:
            Figure(self.figure).render(directory)
            return (Path(directory) / "figure.typ").read_text(encoding="utf-8")

    def test_horizontal_artists_keep_relative_x(self):
        self.ax.axhline(-5, xmin=0.15, xmax=0.65, color="red")
        self.ax.axhspan(-7, -6, xmin=0.1, xmax=0.4)
        source = self.render()
        self.assertEqual(source.count("transform: transform.with(relative-x: true)"), 2)

    def test_vertical_artists_keep_relative_y(self):
        self.ax.axvline(22, ymin=0.35, ymax=0.9, color="red")
        self.ax.axvspan(28, 32, ymin=0.2, ymax=0.75)
        source = self.render()
        self.assertEqual(source.count("transform: transform.with(relative-y: true)"), 2)

    def test_regular_lines_and_rectangles_keep_data_coordinates(self):
        self.ax.plot([16, 31], [-7, -3])
        self.ax.add_patch(matplotlib.patches.Rectangle((13, -7), 3, 2))
        self.assertEqual(self.render().count("transform: transform)"), 2)

    def test_axis_lines_accept_the_default_cycle_color(self):
        self.ax.axhline(-5)
        self.ax.axvline(22)
        self.assertIn("let stroke-line-0", self.render())
