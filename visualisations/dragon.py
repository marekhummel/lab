from itertools import pairwise, tee

from py5 import Sketch

START = "f"
RULES = {"f": "f+g", "g": "f-g"}
LEVEL = 10
TARGET = 500

LINE = 15
CIRCLE = LINE // 6
CURVE = LINE // 5

CACHE: dict[tuple[str, int], str] = {}


def expand(string, depth=0):
    if (string, depth) not in CACHE:
        final = ""
        for char in string:
            if char in RULES and depth < LEVEL:
                sbs1, sbs2 = tee(expand(RULES[char], depth + 1), 2)
                final += "".join(sbs1)
                yield from sbs2
            else:
                final += char
                yield char
        CACHE[(string, depth)] = final
    else:
        yield from CACHE[(string, depth)]


def dragon_path():
    # Screen coordinates start upwards. A quarter turn to the right maps (x, y) to (-y, x).
    x, y = 0, 0
    dx, dy = 0, -1
    points = [(x, y)]
    steps = 0
    marker = None
    for character in expand(START):
        if character in ("+", "-", "R", "L"):
            turn = 1 if character in ("+", "R") else -1
            next_dx, next_dy = -turn * dy, turn * dx
            # Bevel the corner by travelling along both headings in a single line.
            x += CURVE * (dx + next_dx)
            y += CURVE * (dy + next_dy)
            dx, dy = next_dx, next_dy
        elif character in ("f", "g", "F"):
            x += dx * (LINE - 2 * CURVE)
            y += dy * (LINE - 2 * CURVE)
            steps += 1
            if steps == TARGET:
                marker = (len(points), x + dx * CURVE, y + dy * CURVE)
        points.append((x, y))
    return points, marker


class Dragon(Sketch):
    def settings(self):
        self.size(800, 600)

    def draw(self):
        self.no_loop()
        self.background(255)
        points, marker = dragon_path()
        xs, ys = zip(*points)
        self.translate(
            (self.width - min(xs) - max(xs)) / 2,
            (self.height - min(ys) - max(ys)) / 2,
        )
        self.stroke(255, 0, 0)
        for i, ((x, y), (end_x, end_y)) in enumerate(pairwise(points), start=1):
            self.line(x, y, end_x, end_y)
            if marker and i == marker[0]:
                self.fill(255, 0, 0)
                self.circle(marker[1], marker[2], 2 * CIRCLE)
                self.stroke(0)


if __name__ == "__main__":
    Dragon().run_sketch()
