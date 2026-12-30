import re
from pathlib import Path

from dragon_curve import DragonCurve
from fractal_plant import FractalPlant

# ruff: noqa: F401
from fractal_tree import FractalTree
from hexagonal_gosper import HexagonalGosper
from koch_curve import KochCurve
from lsystem import LSystem
from penrose_tiling import PenroseTiling
from py5 import Sketch
from sierpinski_curve import SierpinskiCurve
from sierpinski_triangle import SierpinskiTriangle


class LSystems(Sketch):
    ls: LSystem

    def settings(self):
        self.size(500, 500)

    def setup(self):
        # self.ls = FractalTree()
        # self.ls = KochCurve()
        # self.ls = SierpinskiTriangle()
        self.ls = SierpinskiCurve()
        # self.ls = DragonCurve()
        # self.ls = FractalPlant()
        # self.ls = HexagonalGosper()
        # self.ls = PenroseTiling()

        self.frame_rate(1)

    def draw(self):
        self.background(0)
        print(self.ls.n)

        self.stroke(255, 100)

        self.ls.set_matrix(self)

        for i in range(len(self.ls.current_state)):
            self.ls.interpretate(self.ls.current_state[i], self)

        self.ls.produce()

    def key_typed(self, e):
        if e.get_key() == "s":
            name = re.sub(r"(?<!^)(?=[A-Z])", "_", type(self.ls).__name__).lower()
            image_dir = Path(__file__).resolve().parents[1] / "_images" / "l_systems"
            self.save(image_dir / f"{name}.jpg")


if __name__ == "__main__":
    sketch = LSystems()
    sketch.run_sketch()
