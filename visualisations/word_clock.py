from argparse import ArgumentParser
from datetime import datetime, time
from pathlib import Path

from py5 import Sketch

FACE = (
    "ESKISTAFÜNF",
    "ZEHNZWANZIG",
    "DREIVIERTEL",
    "VORFUNKNACH",
    "HALBAELFÜNF",
    "EINSXAMZWEI",
    "DREIPMJVIER",
    "SECHSNLACHT",
    "SIEBENZWÖLF",
    "ZEHNEUNKUHR",
)
HOURS = (
    "ZWÖLF",
    "EINS",
    "ZWEI",
    "DREI",
    "VIER",
    "FÜNF",
    "SECHS",
    "SIEBEN",
    "ACHT",
    "NEUN",
    "ZEHN",
    "ELF",
)
PHRASES = (
    "",
    "FÜNF NACH",
    "ZEHN NACH",
    "VIERTEL NACH",
    "ZWANZIG NACH",
    "FÜNF VOR HALB",
    "HALB",
    "FÜNF NACH HALB",
    "ZWANZIG VOR",
    "VIERTEL VOR",
    "ZEHN VOR",
    "FÜNF VOR",
)


def illuminated(hour: int, minute: int) -> set[tuple[int, int]]:
    step = minute // 5
    name = HOURS[(hour + int(step >= 5)) % 12]
    if step == 0 and name == "EINS":
        name = "EIN"

    cells: set[tuple[int, int]] = set()
    for word in PHRASES[step].split():
        for row in range(5):
            start = FACE[row].find(word)
            if start >= 0:
                cells.update((row, start + i) for i in range(len(word)))
                break

    # ELF shares its last letter with the hour FÜNF.
    for word in [name] if step else [name, "UHR"]:
        row = next(r for r in range(4, 10) if word in FACE[r])
        start = FACE[row].index(word)
        cells.update((row, start + i) for i in range(len(word)))
    return cells


class WordClock(Sketch):
    def __init__(self, fixed_time: time | None = None):
        super().__init__()
        self.fixed_time = fixed_time
        self.font_name = "Lato Light"  # "SansSerif"

    def settings(self):
        self.size(720, 720)

    def setup(self):
        self.frame_rate(2)
        self.text_font(self.create_font(self.font_name, 34))
        self.text_align(self.CENTER, self.CENTER)
        self.no_stroke()

    def draw(self):
        now = self.fixed_time or datetime.now().time()
        lit = illuminated(now.hour, now.minute)
        self.background(12, 16, 21)
        for row, letters in enumerate(FACE):
            for col, letter in enumerate(letters):
                self.fill(255 if (row, col) in lit else 69)
                self.text(letter, 130 + col * 46, 126 + row * 52)
        for i, (x, y) in enumerate(((60, 60), (660, 60), (660, 660), (60, 660))):
            self.fill(255 if i < now.minute % 5 else 35)
            self.circle(x, y, 7)

    def key_typed(self, e):
        if e.get_key() == "e":
            image_dir = Path(__file__).resolve().parent / "_images"
            self.save(image_dir / "word_clock.jpg")


if __name__ == "__main__":
    parser = ArgumentParser(description="Display a German word clock.")
    parser.add_argument("time", nargs="?", type=time.fromisoformat, metavar="HH:MM")
    sketch = WordClock(parser.parse_args().time)
    sketch.run_sketch()
