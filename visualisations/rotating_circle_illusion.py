from itertools import accumulate, pairwise
from math import cos, radians, sin, tau
from pathlib import Path

from py5 import Sketch

DISK_RADIUS = 340
BALL_RADIUS = 14
FIRST_SPAWN = 1.0
SPAWN_INTERVAL = 1.125
FIRST_LAUNCH = FIRST_SPAWN + 0.25
ROUND_TRIP_SECONDS = 4.0

COLOURS = (
    (255, 195, 91),
    (87, 208, 255),
    (255, 118, 137),
    (136, 232, 153),
    (194, 149, 255),
    (255, 146, 72),
    (92, 238, 216),
    (255, 158, 220),
)

# Start with perpendicular tracks, add the diagonals, then bisect the gaps.
TRACK_DEGREES = (0, 90, 45, 135, 67.5, 157.5, 112.5, 22.5)
ANGLES = [radians(angle) for angle in TRACK_DEGREES]
ANGULAR_SPEED = tau / ROUND_TRIP_SECONDS

# Each diameter crosses the centre twice per cycle, so angles repeat after 180 degrees.
GAPS = [(b - a) % 180 / 360 * ROUND_TRIP_SECONDS for a, b in pairwise(TRACK_DEGREES)]
LAUNCH_TIMES = list(accumulate(GAPS, initial=FIRST_LAUNCH))


def ball_positions(seconds: float) -> list[tuple[float, float]]:
    """Return ball centres relative to the centre of the disk."""
    positions = []
    phase = ANGULAR_SPEED * (seconds - FIRST_LAUNCH)
    for i, (angle, launch) in enumerate(zip(ANGLES, LAUNCH_TIMES, strict=True)):
        if seconds < FIRST_SPAWN + i * SPAWN_INTERVAL:
            break
        if seconds < launch:
            positions.append((0.0, 0.0))
            continue

        # The shared phase determines which way each ball crosses the centre.
        distance = (DISK_RADIUS - BALL_RADIUS) * sin(phase - angle)
        positions.append((distance * cos(angle), distance * sin(angle)))

    return positions


class RotatingCircleIllusion(Sketch):
    def settings(self):
        self.size(800, 800)

    def setup(self):
        self.frame_rate(60)
        self.no_stroke()
        self.start_ms = self.millis()

    def draw(self):
        self.background(10, 15, 23)
        self.translate(self.width / 2, self.height / 2)
        self.fill(31, 44, 58)
        self.circle(0, 0, 2 * DISK_RADIUS)

        elapsed = (self.millis() - self.start_ms) / 1000
        if elapsed >= LAUNCH_TIMES[-1] + 1:
            self.draw_tracks()

        # The newest ball waits underneath any ball crossing the centre.
        positions = ball_positions(elapsed)
        for i in reversed(range(len(positions))):
            x, y = positions[i]
            opacity = 100 if elapsed < LAUNCH_TIMES[i] else 255
            self.fill(*COLOURS[i], opacity)
            self.circle(x, y, 2 * BALL_RADIUS)

    def draw_tracks(self):
        self.stroke_weight(2)
        for angle, colour in zip(ANGLES, COLOURS, strict=True):
            x = DISK_RADIUS * cos(angle)
            y = DISK_RADIUS * sin(angle)
            self.stroke(*colour, 85)
            self.line(-x, -y, x, y)
        self.no_stroke()

    def key_typed(self, e):
        if e.get_key() == "e":
            image_dir = Path(__file__).resolve().parent / "_images"
            image_dir.mkdir(exist_ok=True)
            self.save(image_dir / "rotating_circle_illusion.jpg")


if __name__ == "__main__":
    sketch = RotatingCircleIllusion()
    sketch.run_sketch()
