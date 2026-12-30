from argparse import ArgumentParser
from pathlib import Path
from typing import NamedTuple

from py5 import Sketch

STEP_MS = 220
LIT_BORDER = (255, 179, 105)
LIGHT_ON = (255, 66, 24)
LIGHT_DIM = (94, 32, 18)
LABEL_ON = (255, 255, 255)
CURRENT_LETTER = (255, 87, 42)

# Parent, centre and label offset on the circuit board.
BOARD = {
    "*": ("", 350, 180, 0, 0),
    "T": ("*", 280, 180, 0, -46),
    "M": ("T", 180, 180, 0, -46),
    "O": ("M", 80, 180, 0, -46),
    "G": ("M", 180, 280, 48, 0),
    "Q": ("G", 80, 280, 0, 44),
    "Z": ("G", 180, 380, 48, 0),
    "N": ("T", 280, 480, 43, -24),
    "K": ("N", 180, 480, 0, -46),
    "Y": ("K", 80, 480, 0, -46),
    "C": ("K", 180, 580, 44, -22),
    "D": ("N", 280, 680, 43, -24),
    "X": ("D", 180, 680, -54, 0),
    "B": ("D", 280, 780, -44, 0),
    "E": ("*", 410, 180, 0, -46),
    "I": ("E", 485, 180, 0, -46),
    "S": ("I", 560, 180, 0, -46),
    "H": ("S", 635, 180, 0, -46),
    "U": ("I", 485, 280, -44, 0),
    "V": ("S", 560, 280, 44, 0),
    "F": ("U", 485, 380, 44, 0),
    "A": ("E", 410, 480, -44, 24),
    "R": ("A", 485, 480, 0, 46),
    "L": ("R", 560, 480, 44, 0),
    "W": ("A", 410, 680, -44, 24),
    "P": ("W", 485, 680, 44, 0),
    "J": ("W", 410, 780, 40, 0),
}
DASHES = "TMOQKYXUAVWJ"


class Step(NamedTuple):
    idx: int
    code: str
    trail: str
    active: str = ""


def build_sequence(message: str) -> list[Step]:
    sequence = []
    for index, letter in enumerate(message):
        if letter == " ":
            sequence.extend([Step(-1, "", "")] * 4)  # 7 total for a space
            continue

        if letter not in BOARD or letter == "*":
            raise ValueError(f"Expected A-Z, got {letter!r}")

        # Convert letter to path in board and morse code representation
        path = ""
        while letter != "*":
            path = letter + path
            letter = BOARD[letter][0]
        code = "".join("-" if node in DASHES else "." for node in path)

        # Add steps and final 3 steps for pause between letters
        for i, node in enumerate(path):
            units = 3 if node in DASHES else 1
            sequence.extend([Step(index, code, path[:i], node)] * units)
            if i + 1 < len(path):
                sequence.append(Step(index, code, path[: i + 1]))
        sequence.extend([Step(index, code, path)] * 3)

    if not sequence:
        raise ValueError("Enter at least one letter")
    sequence.extend([Step(-1, "", "")] * 4)
    return sequence


class MorseCode(Sketch):
    def __init__(self, message: str):
        super().__init__()
        self.message = " ".join(message.upper().split())
        self.sequence = build_sequence(self.message)

    def settings(self):
        self.size(700, 930)

    def setup(self):
        self.frame_rate(30)
        self.rect_mode(self.CENTER)
        self.text_align(self.CENTER, self.CENTER)
        self.text_font(self.create_font("Lato Light", 36))

    def draw(self):
        step_index = (self.millis() // STEP_MS) % len(self.sequence)
        step = self.sequence[step_index]

        self.background(11, 14, 25)
        self.draw_title()
        self.draw_wires()
        self.draw_lights(step)
        self.draw_message(step)

    def draw_title(self):
        self.no_stroke()
        self.fill(178, 181, 193)
        self.text_size(56)
        self.text("MORSE", 170, 56)
        self.text("CODE", 515, 56)

    def draw_wires(self):
        self.stroke(155, 154, 164)
        self.stroke_weight(5)
        for parent, x, y, _, _ in BOARD.values():
            if parent:
                self.line(*BOARD[parent][1:3], x, y)
        self.stroke(255, 187, 66)
        self.no_fill()
        self.line(350, 180, 350, 80)
        self.triangle(316, 80, 384, 80, 350, 124)

    def draw_lights(self, step: Step):
        self.text_size(36)
        self.stroke_weight(3)
        for letter, (parent, x, y, dx, dy) in BOARD.items():
            if not parent:
                continue
            lit = letter == step.active
            self.stroke(*(LIT_BORDER if lit else (155, 154, 164)))
            if lit:
                self.fill(*LIGHT_ON)
            elif letter in step.trail:
                self.fill(*LIGHT_DIM)
            else:
                self.fill(42, 33, 25)
            if letter in DASHES:
                parent_x = BOARD[parent][1]
                width, height = (34, 66) if parent_x == x else (66, 34)
                self.rect(x, y, width, height, 3)
            else:
                self.circle(x, y, 48)
            self.fill(*(LABEL_ON if lit else (160, 160, 160)))
            self.text(letter, x + dx, y + dy)

    def draw_message(self, step: Step):
        self.text_size(30)
        x = (self.width - self.text_width(self.message)) / 2
        for index, letter in enumerate(self.message):
            width = self.text_width(letter)
            if index == step.idx:
                self.fill(*CURRENT_LETTER)
            else:
                self.fill(255, 187, 66)
            self.text(letter, x + width / 2, 852)
            x += width
        self.fill(255, 187, 66)
        self.text(" ".join(step.code), self.width / 2, 895)

    def key_typed(self, e):
        if e.get_key() == "e":
            image_dir = Path(__file__).resolve().parent / "_images"
            image_dir.mkdir(exist_ok=True)
            self.save(image_dir / "morse_code.jpg")


if __name__ == "__main__":
    parser = ArgumentParser(description="Simulate a Morse code circuit board.")
    parser.add_argument("message", nargs="?", type=str, default="SOS")
    sketch = MorseCode(parser.parse_args().message)
    sketch.run_sketch()
