from colorsys import hsv_to_rgb
from pathlib import Path

import numpy as np
from py5 import Sketch
from scipy.ndimage import distance_transform_edt, maximum_filter, minimum_filter

SPEED = 110  # Pixels per second

WIDTH = 900
HEIGHT = 700
BACKGROUND = (13, 20, 29)
BUTTON_WIDTH = 112
START_X = WIDTH - BUTTON_WIDTH - 24
CLEAR_X = START_X - BUTTON_WIDTH - 16


def site_colour(index: int) -> tuple[int, ...]:
    # The golden angle keeps consecutive sites distinct.
    rgb = hsv_to_rgb((index * 0.618034 + 0.47) % 1, 0.62, 0.88)
    return tuple(round(channel * 255) for channel in rgb)


def voronoi(sites: list[tuple[int, int]]):
    """Find each pixel's arrival distance and the colour of the first front to reach it."""
    # Supersample the static diagram once so diagonal boundaries have smooth edges.
    scale = 3
    empty = np.ones((HEIGHT * scale, WIDTH * scale), dtype=bool)
    for x, y in sites:
        empty[y * scale + 1, x * scale + 1] = False

    distance, (rows, cols) = distance_transform_edt(empty, return_indices=True)
    centres = np.s_[1::scale, 1::scale]
    arrival = (distance[centres] / scale).astype(np.float32)
    colours = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    for i, (x, y) in enumerate(sites):
        colours[y, x] = site_colour(i)
    pixels = colours[rows[centres] // scale, cols[centres] // scale]

    # A neighbourhood containing more than one owner straddles a cell boundary.
    owners = rows * empty.shape[1] + cols
    boundary = maximum_filter(owners, size=9) != minimum_filter(owners, size=9)
    coverage = boundary.reshape(HEIGHT, scale, WIDTH, scale).mean(axis=(1, 3))
    pixels[:] = pixels + (255 - pixels) * coverage[:, :, None]
    return arrival, pixels


class Voronoi(Sketch):
    def settings(self):
        self.size(WIDTH, HEIGHT + 76)
        self.pixel_density(1)
        self.smooth(4)

    def setup(self):
        self.frame_rate(60)
        self.text_align(self.CENTER, self.CENTER)
        self.text_size(16)
        self.sites = []
        self.started = None

    def start_fill(self):
        self.distance, self.colours = voronoi(self.sites)
        self.last_arrival = self.distance.max()
        self.started = self.millis()

    def draw(self):
        self.background(*BACKGROUND)
        if self.started is not None:
            radius = (self.millis() - self.started) * SPEED / 1000
            self.draw_fronts(radius)

        self.no_stroke()
        for i, (x, y) in enumerate(self.sites):
            if self.started is None:
                self.fill(*site_colour(i))
            else:
                self.fill(255)
            self.circle(x + 0.5, y + 0.5, 9)

        self.draw_controls()

    def draw_fronts(self, radius: float):
        self.load_np_pixels()
        canvas = self.np_pixels[:HEIGHT, :, 1:]
        if radius >= self.last_arrival:
            canvas[:] = self.colours
        else:
            # At equal speed, the nearest site's distance determines when a pixel fills.
            depth = radius - self.distance
            np.copyto(canvas, self.colours, where=(depth >= 3.5)[:, :, None])

            # Blend the inner and outer edges of the white front over one pixel.
            front = (depth > -0.5) & (depth < 3.5)
            d = depth[front, None]
            outer = np.clip(d + 0.5, 0, 1)
            inner = np.clip(d - 2.5, 0, 1)
            canvas[front] = (
                BACKGROUND
                + (255 - np.array(BACKGROUND)) * outer
                - (255 - self.colours[front]) * inner
            )
        self.update_np_pixels()

    def draw_controls(self):
        self.no_stroke()
        self.fill(24, 34, 46)
        self.rect(0, HEIGHT, WIDTH, 76)
        self.fill(213, 226, 235)
        self.text_align(self.LEFT, self.CENTER)
        if self.started is None:
            message = "Click to place points"
        else:
            message = "Click to add a point and edit the layout"
        self.text(message, 24, HEIGHT + 38)
        self.text_align(self.CENTER, self.CENTER)

        label = "Restart" if self.started is not None else "Start"
        self.draw_button(CLEAR_X, "Clear", (53, 69, 84))
        self.draw_button(START_X, label, (34, 115, 113) if self.sites else (53, 69, 84))

    def draw_button(self, x, label, colour):
        self.fill(*colour)
        self.rect(x, HEIGHT + 16, BUTTON_WIDTH, 44, 8)
        self.fill(255)
        self.text(label, x + BUTTON_WIDTH / 2, HEIGHT + 38)

    def mouse_pressed(self):
        x, y = self.mouse_x, self.mouse_y
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            if (x, y) not in self.sites:
                self.sites.append((x, y))
                self.started = None
        elif HEIGHT + 16 <= y < HEIGHT + 60:
            if CLEAR_X <= x < CLEAR_X + BUTTON_WIDTH:
                self.sites.clear()
                self.started = None
            elif START_X <= x < START_X + BUTTON_WIDTH and self.sites:
                self.start_fill()

    def key_typed(self, e):
        if e.get_key() == "e":
            image_dir = Path(__file__).resolve().parent / "_images"
            image_dir.mkdir(exist_ok=True)
            self.save(image_dir / "voronoi.jpg")


if __name__ == "__main__":
    sketch = Voronoi()
    sketch.run_sketch()
