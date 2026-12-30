from functools import cache
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.artist import Artist
from matplotlib.backend_bases import KeyEvent, MouseButton, MouseEvent
from matplotlib.offsetbox import AnchoredOffsetbox, HPacker, TextArea, VPacker
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.widgets import Button, RadioButtons

COLOURS = ("#006b70", "#c64a21", "#445abb", "#9d3b71", "#498021", "#926012", "#237fa5", "#783da7")


def grey_codes(bits: int) -> list[int]:
    return [i ^ (i >> 1) for i in range(1 << bits)]


def solve(cells: list[str], cnf: bool = False) -> tuple[str, ...]:
    """Cover the ones for DNF or the zeros for CNF with minimum cost."""
    if len(cells) not in (4, 8, 16) or any(c not in ("0", "1", "X") for c in cells):
        raise ValueError("Expected 4, 8 or 16 cells containing 0, 1 or X.")

    variables = len(cells).bit_length() - 1
    target = "0" if cnf else "1"
    required = frozenset(i for i, value in enumerate(cells) if value == target)
    if not required:
        return ()

    # Each position is a fixed bit or a wildcard. This includes wraparound groups.
    groups = {}
    for bits in product("01-", repeat=variables):
        pattern = "".join(bits)
        group = members(pattern)
        if group & required and all(cells[i] in (target, "X") for i in group):
            groups[pattern] = group

    # A group contained in a larger valid group can always be expanded.
    primes = {
        pattern: group & required
        for pattern, group in groups.items()
        if not any(group < other for other in groups.values())
    }

    def cost(terms: tuple[str, ...]):
        return len(terms), sum(variables - term.count("-") for term in terms)

    @cache
    def cover(remaining: frozenset[int]) -> tuple[str, ...]:
        if not remaining:
            return ()
        first = min(remaining)
        return min(
            (
                (term, *cover(remaining - group))
                for term, group in primes.items()
                if first in group
            ),
            key=cost,
        )

    return cover(required)


def members(pattern: str) -> set[int]:
    choices = ["01" if bit == "-" else bit for bit in pattern]
    return {int("".join(bits), 2) for bits in product(*choices)}


def expression(pattern: str, cnf: bool = False) -> str:
    operator = " ∨ " if cnf else " ∧ "
    negated_bit = "1" if cnf else "0"
    literals = (
        ("¬" if bit == negated_bit else "") + name
        for name, bit in zip("ABCD", pattern)
        if bit != "-"
    )
    return operator.join(literals) or ("0" if cnf else "1")


def spans(indices: set[int], size: int) -> list[tuple[float, float]]:
    # Extend split groups beyond the two edges where the map wraps.
    if indices == {0, size - 1} and size == 4:
        return [(-0.4, 1), (size - 1, size + 0.4)]
    return [(min(indices), max(indices) + 1)]


class KarnaughMap:
    def __init__(self):
        with plt.rc_context({"toolbar": "None"}):
            self.fig, self.ax = plt.subplots(figsize=(9, 8))
        self.fig.subplots_adjust(left=0.12, right=0.92, bottom=0.23, top=0.84)
        self.fig.suptitle("Karnaugh map", fontsize=20, y=0.97)

        self.fig.text(0.06, 0.835, "Variables")
        self.selector = RadioButtons(
            self.fig.add_axes((0.06, 0.61, 0.12, 0.25), frameon=False),
            ["2", "3", "4"],
            active=2,
            label_props={"fontsize": [14]},
            radio_props={"s": [256]},
        )

        self.fig.text(0.06, 0.548, "Normal form")
        self.form = RadioButtons(
            self.fig.add_axes((0.06, 0.39, 0.12, 0.18), frameon=False),
            ["DNF", "CNF"],
            label_props={"fontsize": [14]},
            radio_props={"s": [256]},
        )
        for selector in (self.selector, self.form):
            for label in selector.labels:
                label.set_x(0.31)

        self.clear = Button(self.fig.add_axes((0.82, 0.87, 0.12, 0.05)), "Clear")
        self.fig.text(
            0.5,
            0.055,
            "Click to cycle  0 / 1 / X     Right-click to reverse     X = don't care",
            ha="center",
        )

        self.result = None
        self.cells = {n: ["0"] * (1 << n) for n in (2, 3, 4)}
        self.fig.canvas.mpl_connect("button_press_event", self.click)
        self.fig.canvas.mpl_connect("key_press_event", self.export)
        self.selector.on_clicked(self.draw)
        self.form.on_clicked(self.draw)
        self.clear.on_clicked(self.reset)
        self.draw()

    def export(self, event: KeyEvent):
        if event.key == "e":
            image_dir = Path(__file__).resolve().parent / "_images"
            image_dir.mkdir(exist_ok=True)
            self.fig.savefig(image_dir / "karnaugh_map.png", dpi=180)

    def reset(self, _event):
        self.cells[self.n] = ["0"] * (1 << self.n)
        self.draw()

    def click(self, event: MouseEvent):
        if event.inaxes is not self.ax or event.button not in (
            MouseButton.LEFT,
            MouseButton.RIGHT,
        ):
            return
        if event.xdata is None or event.ydata is None:
            return
        if not (0 <= event.xdata < len(self.cols) and 0 <= event.ydata < len(self.rows)):
            return

        index = self.index(int(event.ydata), int(event.xdata))
        cells = self.cells[self.n]
        direction = 1 if event.button == MouseButton.LEFT else -1
        cells[index] = "01X"[("01X".index(cells[index]) + direction) % 3]
        self.draw()

    def index(self, row: int, col: int) -> int:
        return self.rows[row] * len(self.cols) + self.cols[col]

    def draw(self, label=None):
        self.n = int(self.selector.value_selected)
        cnf = self.form.value_selected == "CNF"
        target = "0" if cnf else "1"

        row_bits = self.n // 2
        col_bits = self.n - row_bits
        self.rows = grey_codes(row_bits)
        self.cols = grey_codes(col_bits)

        ax = self.ax
        ax.clear()
        ax.set_aspect("equal")
        ax.set_axis_off()
        ax.set_xlim(-1.2, len(self.cols) + 0.1)
        ax.set_ylim(len(self.rows) + 0.1, -1.2)

        self.draw_headers(self.cols, "ABCD"[row_bits : self.n], vertical=False)
        self.draw_headers(self.rows, "ABCD"[:row_bits], vertical=True)
        self.draw_cells(target)

        terms = solve(self.cells[self.n], cnf)

        for i, term in enumerate(terms):
            self.draw_group(term, i)

        self.draw_expression(terms, cnf)
        self.fig.canvas.draw_idle()

    def draw_cells(self, target: str):
        ax = self.ax
        cells = self.cells[self.n]
        for row in range(len(self.rows)):
            for col in range(len(self.cols)):
                index = self.index(row, col)
                ax.add_patch(Rectangle((col, row), 1, 1, fc="white", ec="#cad4da"))
                ax.text(
                    col + 0.5,
                    row + 0.5,
                    cells[index],
                    ha="center",
                    va="center",
                    fontsize=23,
                    color="#152d3a" if cells[index] == target else "#75858e",
                )
                ax.text(col + 0.13, row + 0.18, str(index), fontsize=8, color="#75858e")

    def draw_headers(self, codes: list[int], names: str, *, vertical: bool):
        def point(position: float, offset: float):
            return (-offset, position) if vertical else (position, -offset)

        for i, code in enumerate(codes):
            self.ax.text(
                *point(i + 0.5, 0.17),
                f"{code:0{len(names)}b}",
                ha="center",
                va="center",
                color="#586974",
            )

        for i, name in enumerate(names):
            mask = 1 << (len(names) - i - 1)
            active = [j for j, code in enumerate(codes) if code & mask]
            start, end = min(active) + 0.04, max(active) + 0.96
            middle = (start + end) / 2
            offset = 0.37 + i * 0.46

            positions = [start, start, end, end]
            offsets = [offset - 0.09, offset, offset, offset - 0.09]
            x, y = zip(*(point(pos, dist) for pos, dist in zip(positions, offsets)))
            self.ax.plot(x, y, color="#152d3a", linewidth=1.5)
            self.ax.text(
                *point(middle, offset + 0.21),
                name,
                ha="center",
                va="center",
                fontsize=12,
                weight="bold",
            )

    def draw_expression(self, terms: tuple[str, ...], cnf: bool):
        if self.result is not None:
            self.result.remove()

        rows: list[Artist] = []
        prefix = "F = " if terms else f"F = {int(cnf)}"
        parts: list[Artist] = [TextArea(prefix, textprops={"size": 14})]

        for i, term in enumerate(terms):
            if i and i % 3 == 0:
                rows.append(HPacker(children=parts, align="baseline", sep=3))
                parts = []

            if i:
                parts.append(TextArea(" ∧ " if cnf else " ∨ ", textprops={"size": 14}))

            label = expression(term, cnf)
            if len(terms) > 1 and term.count("-") < len(term) - 1:
                label = f"({label})"
            parts.append(TextArea(label, textprops={"color": COLOURS[i], "size": 14}))
        rows.append(HPacker(children=parts, align="baseline", sep=3))

        self.result = AnchoredOffsetbox(
            loc="center",
            child=VPacker(children=rows, align="center", sep=4),
            bbox_to_anchor=(0.5, 0.15),
            bbox_transform=self.fig.transFigure,
            frameon=False,
        )
        self.fig.add_artist(self.result)

    def draw_group(self, term: str, i: int):
        positions = [divmod(index, len(self.cols)) for index in members(term)]
        rows = {self.rows.index(row) for row, _ in positions}
        cols = {self.cols.index(col) for _, col in positions}

        colour = COLOURS[i]
        inset = 0.05 + i * 0.018

        for left, right in spans(cols, len(self.cols)):
            for top, bottom in spans(rows, len(self.rows)):
                patch = FancyBboxPatch(
                    (left + inset, top + inset),
                    right - left - 2 * inset,
                    bottom - top - 2 * inset,
                    boxstyle="round,pad=0,rounding_size=0.16",
                    edgecolor=colour,
                    facecolor=colour + "18",
                    linewidth=2,
                    zorder=2,
                )
                self.ax.add_patch(patch)

                # Clip the outlines to the grid on all four sides, excluding the headers.
                patch.set_clip_path(
                    Rectangle((0, 0), len(self.cols), len(self.rows), transform=self.ax.transData)
                )


if __name__ == "__main__":
    chart = KarnaughMap()
    plt.show()
