# https://www.youtube.com/watch?v=UiX4CFIiegM

from pathlib import Path

from knighting import Knighting
from pieces import Colour, Piece, PieceType
from py5 import Sketch
from spiral import Spiral

N = 3200000
SIZE = 1200
DRAW_SPIRAL = False
STEPS_PER_FRAME = N // 20
SQUARE_SIZE_FACTOR = 1.0


# fmt: off
# PIECES = [Piece(PieceType.Knight, Colour.Blue)]
# PIECES = [Piece(PieceType.Knight, Colour.Black), Piece(PieceType.Knight, Colour.Red)]
# PIECES = [Piece(PieceType.Knight, c) for c in [Colour.Black, Colour.Red, Colour.Cyan]]
# PIECES = [Piece(PieceType.Knight, c) for c in [Colour.Black, Colour.Red, Colour.Cyan, Colour.Pink]] # noqa: E501
# PIECES = [Piece(PieceType.Alfil, Colour.Black), Piece(PieceType.Dromedary, Colour.Yellow)]
# PIECES = [Piece(PieceType.Knight, Colour.Black), Piece(PieceType.Antelope, Colour.Cyan)]
# PIECES = [Piece(PieceType.Knight, Colour.Black), Piece(PieceType.Dabbaba, Colour.Red), Piece(PieceType.Wazir, Colour.Cyan), Piece(PieceType.Wazir, Colour.Purple)] # noqa: E501
# PIECES = [Piece(PieceType.Knight, Colour.Black), Piece(PieceType.Zebra, Colour.Red)]
# PIECES = [Piece(PieceType.Wazir, Colour.Black), Piece(PieceType.Ferz, Colour.Red), Piece(PieceType.Wazir, Colour.Cyan), Piece(PieceType.Ferz, Colour.Purple)] # noqa: E501
PIECES = [Piece(PieceType.Camel, Colour.Black), Piece(PieceType.Knight, Colour.Yellow)]
# fmt: on


class RedBlackKnights(Sketch):
    spiral: Spiral
    knighting: Knighting

    def settings(self):
        self.size(SIZE, SIZE)

    def setup(self):
        self.spiral = Spiral(N)
        self.knighting = Knighting(self.spiral, PIECES)

        self.background(245)
        if DRAW_SPIRAL:
            self.spiral.draw(self)

    def draw(self):
        advanced = False
        for _ in range(STEPS_PER_FRAME):
            if not self.knighting.step():
                break
            advanced = True
        self.knighting.draw(self, SQUARE_SIZE_FACTOR)
        if not advanced:
            self.no_loop()

    def key_typed(self, e):
        if e.get_key() == "s":
            pieces = [p.ptype.abbrev().lower() for p in PIECES]
            image_dir = Path(__file__).resolve().parents[1] / "_images" / "red_black_knights"
            self.save(image_dir / f"chess_{''.join(pieces)}_{N}.jpg")


if __name__ == "__main__":
    sketch = RedBlackKnights()
    sketch.run_sketch()
