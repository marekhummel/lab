from argparse import ArgumentParser
from fractions import Fraction
from math import gcd
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.backend_bases import KeyEvent, MouseButton, MouseEvent
from matplotlib.patches import Circle
from matplotlib.widgets import Button, CheckButtons, TextBox


def parse_fraction(value: str) -> Fraction:
    try:
        target = Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError("Enter a fraction between 0 and 1, e.g. 3/7.") from error
    if not 0 <= target <= 1:
        raise ValueError("Choose a fraction between 0 and 1.")
    return target


def ford_path(target: Fraction) -> list[Fraction]:
    left, right = Fraction(0), Fraction(1)
    if target in (left, right):
        return [target]
    path = [left, right]
    while len(path) < 500:
        # The mediant's circle touches both neighbouring circles.
        mediant = Fraction(left.numerator + right.numerator, left.denominator + right.denominator)
        path.append(mediant)
        if mediant == target:
            return path
        if mediant < target:
            left = mediant
        else:
            right = mediant
    raise ValueError("This path exceeds 500 circles. Try a simpler fraction.")


def farey_sequence(order: int) -> list[Fraction]:
    return sorted(
        Fraction(p, q) for q in range(1, order + 1) for p in range(q + 1) if gcd(p, q) == 1
    )


def ford_radius(fraction: Fraction) -> Fraction:
    return Fraction(1, 2 * fraction.denominator**2)


X_LIMITS = (-0.06, 1.06)
Y_LIMITS = (-0.04, 0.53)


def bounded_limits(view: tuple[float, float], bounds: tuple[float, float]) -> tuple[float, float]:
    low, high = view
    minimum, maximum = bounds
    if high - low >= maximum - minimum:
        return bounds
    if low < minimum:
        return minimum, minimum + (high - low)
    if high > maximum:
        return maximum - (high - low), maximum
    return view


def setup_navigation(ax: Axes, entry: TextBox, reset: Button):
    canvas = ax.figure.canvas
    anchor = None

    def set_view(x_limits, y_limits):
        ax.set_xlim(bounded_limits(x_limits, X_LIMITS))
        ax.set_ylim(bounded_limits(y_limits, Y_LIMITS))
        canvas.draw_idle()

    def zoom(event: MouseEvent):
        if event.inaxes is not ax or not event.step:
            return
        scale = 1.2 ** (-event.step)
        width = ax.get_xlim()[1] - ax.get_xlim()[0]
        if width * scale < 1e-8:
            return
        x, y = event.xdata, event.ydata
        assert x is not None and y is not None
        left, right = ax.get_xlim()
        bottom, top = ax.get_ylim()
        set_view(
            (x + (left - x) * scale, x + (right - x) * scale),
            (y + (bottom - y) * scale, y + (top - y) * scale),
        )

    def start_pan(event: MouseEvent):
        nonlocal anchor
        if event.inaxes is ax and event.button == MouseButton.LEFT:
            assert event.xdata is not None and event.ydata is not None
            anchor = event.xdata, event.ydata

    def pan(event: MouseEvent):
        if anchor is None or event.inaxes is not ax:
            return
        assert anchor is not None and event.xdata is not None and event.ydata is not None
        dx, dy = anchor[0] - event.xdata, anchor[1] - event.ydata
        left, right = ax.get_xlim()
        bottom, top = ax.get_ylim()
        set_view((left + dx, right + dx), (bottom + dy, top + dy))

    def stop_pan(event: MouseEvent):
        nonlocal anchor
        anchor = None

    def export(event: KeyEvent):
        if event.key == "e" and not entry.capturekeystrokes:
            image_dir = Path(__file__).resolve().parent / "_images"
            image_dir.mkdir(exist_ok=True)
            canvas.figure.savefig(image_dir / "ford_circles.png", dpi=180)

    reset.on_clicked(lambda _: set_view(X_LIMITS, Y_LIMITS))
    canvas.mpl_connect("scroll_event", zoom)
    canvas.mpl_connect("button_press_event", start_pan)
    canvas.mpl_connect("motion_notify_event", pan)
    canvas.mpl_connect("button_release_event", stop_pan)
    canvas.mpl_connect("key_press_event", export)


def draw_chart(ax: Axes, target: Fraction, full: bool = False):
    order = target.denominator
    if full and order > 16:
        raise ValueError("Full view supports reduced denominators up to 16.")
    path = set(ford_path(target))
    fractions = farey_sequence(order) if full else sorted(path)
    ax.clear()
    ax.set_aspect("equal")
    ax.set_xlim(X_LIMITS)
    ax.set_ylim(Y_LIMITS)
    ax.set_axis_off()
    ax.axhline(0, color="#263e4a", linewidth=1)
    # Give close neighbours separate rows beneath their tangent points.
    row_ends: list[float] = []
    for fraction in fractions:
        x = float(fraction)
        radius = float(ford_radius(fraction))
        selected = fraction == target
        colour = "#206c73" if fraction in path else "#899ba6"
        if selected:
            colour = "#c84921"
        ax.add_patch(Circle((x, radius), radius, facecolor=colour + "28", edgecolor=colour))
        label = f"{fraction.numerator}/{fraction.denominator}"
        for row, end in enumerate(row_ends):
            if x > end:
                break
        else:
            row = len(row_ends)
            row_ends.append(0)
        row_ends[row] = x + 0.012 * len(label)
        ax.annotate(
            label,
            (x, 0),
            xytext=(0, -9 - 15 * row),
            textcoords="offset points",
            ha="center",
            va="top",
            color=colour,
            weight="bold" if selected else "normal",
            arrowprops={"arrowstyle": "-", "color": colour, "lw": 0.5} if row else None,
        )
    title = f"Ford circles for {target}"
    if full:
        title += f"\nFarey order {order}"
    ax.set_title(title, fontsize=15, loc="left")
    p, q = target.numerator, target.denominator
    radius_frac = ford_radius(target)
    ax.text(
        0.97,
        0.025,
        rf"Radius  $r = 1/(2q^2) = 1/(2 \cdot {q}^2) = {radius_frac}$"
        "\n"
        rf"Centre  $(p/q, r) = ({p}/{q}, {radius_frac})$",
        transform=ax.figure.transFigure,
        ha="right",
        va="bottom",
        linespacing=1.6,
        color="#263e4a",
        bbox={"boxstyle": "round,pad=0.7", "fc": "#f2f7f7", "ec": "#bfd5d6"},
    )


def show_chart(target: Fraction):
    with plt.rc_context({"toolbar": "None"}):
        fig, ax = plt.subplots(figsize=(11, 7))
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.22, top=0.89)
    entry = TextBox(fig.add_axes((0.13, 0.04, 0.12, 0.05)), "Fraction  ", initial=str(target))
    toggle = CheckButtons(
        fig.add_axes((0.28, 0.025, 0.26, 0.08), frameon=False),
        ["Full Farey sequence"],
        label_props={"fontsize": [12]},
        frame_props={"s": [225]},
        check_props={"s": [144]},
    )
    status = fig.text(0.13, 0.112, "", color="#c84921")
    reset = Button(fig.add_axes((0.55, 0.04, 0.09, 0.05)), "Reset View")
    setup_navigation(ax, entry, reset)

    def update(value: str):
        full = toggle.get_status()[0]
        try:
            fraction = parse_fraction(value)
            draw_chart(ax, fraction, full)
        except ValueError as error:
            status.set_text(str(error))
        else:
            status.set_text("")
            bottom = 0.35 if full and fraction.denominator > 12 else 0.22
            fig.subplots_adjust(bottom=bottom)
        fig.canvas.draw_idle()

    entry.on_submit(update)
    toggle.on_clicked(lambda _: update(entry.text))
    update(str(target))

    plt.show()


if __name__ == "__main__":
    parser = ArgumentParser(description="Trace the Ford circles leading to a fraction.")
    parser.add_argument("fraction", nargs="?", default="3/7")
    args = parser.parse_args()
    try:
        target = parse_fraction(args.fraction)
    except (ValueError, ZeroDivisionError) as error:
        parser.error(str(error))
    show_chart(target)
