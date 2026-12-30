from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from py5 import Sketch

COUNT = 250
INITIAL_ANGLES = (130.0, 170.0)  # Upper and lower arms, degrees from the downward vertical.
ANGLE_STEP = 0.0001  # Degrees between neighbouring lower arms.

PLAYBACK_SPEED = 0.75
FPS = 60
SUBSTEPS = 4

State = NDArray[np.float64]


def initial_state() -> State:
    """Angles from the downward vertical, followed by angular velocities."""
    state = np.empty((4, COUNT))
    state[:] = np.radians([*INITIAL_ANGLES, 0, 0])[:, None]
    offsets = (np.arange(COUNT) - (COUNT - 1) / 2) * ANGLE_STEP
    state[1] += np.radians(offsets)
    return state


class DoublePendulum(Sketch):
    ARM_LENGTH = 200  # Pixels per metre
    GRAVITY = 9.81
    DT = PLAYBACK_SPEED / (FPS * SUBSTEPS)
    BACKGROUND = (9, 14, 23)
    TRAIL_COLOURS = (
        (255, 180, 62),
        (255, 209, 94),
        (246, 232, 122),
        (202, 241, 144),
        (141, 239, 177),
        (84, 232, 201),
        (77, 212, 219),
        (117, 187, 240),
        (156, 162, 255),
        (185, 133, 255),
        (211, 109, 246),
    )

    def settings(self):
        self.size(900, 900)

    def setup(self):
        self.frame_rate(FPS)
        self.trails = self.create_graphics(self.width, self.height)
        self.reset_simulation()

    def reset_simulation(self):
        self.state = initial_state()
        self.trails.begin_draw()
        self.trails.background(*self.BACKGROUND)
        self.trails.end_draw()

    def derivatives(self, state: State) -> State:
        """Coupled equations for two equal point masses on massless one-metre rods."""
        a, b, speed_a, speed_b = state
        sine = np.sin(a - b)
        cosine = np.cos(a - b)

        # Solve 2*a'' + cos(a-b)*b'' = upper and cos(a-b)*a'' + b'' = lower.
        upper = -2 * self.GRAVITY * np.sin(a) - sine * speed_b**2
        lower = -self.GRAVITY * np.sin(b) + sine * speed_a**2
        acceleration_a = (upper - cosine * lower) / (2 - cosine**2)
        acceleration_b = lower - cosine * acceleration_a
        return np.array([speed_a, speed_b, acceleration_a, acceleration_b])

    def advance(self, state: State, dt: float) -> State:
        """One fixed fourth-order Runge-Kutta step for the entire ensemble."""
        k1 = self.derivatives(state)
        k2 = self.derivatives(state + dt * k1 / 2)
        k3 = self.derivatives(state + dt * k2 / 2)
        k4 = self.derivatives(state + dt * k3)
        return state + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6

    def positions(self) -> tuple[State, State]:
        angles = self.state[:2]
        offsets = self.ARM_LENGTH * np.stack((np.sin(angles), np.cos(angles)), axis=-1)
        joints = offsets[0] + (self.width / 2, self.height / 2)
        return joints, joints + offsets[1]

    def draw(self):
        _, previous = self.positions()
        for _ in range(SUBSTEPS):
            self.state = self.advance(self.state, self.DT)
        joints, tips = self.positions()

        # Only the endpoints leave trails. Fade old paths on a separate layer.
        self.trails.begin_draw()
        self.trails.no_stroke()
        self.trails.fill(*self.BACKGROUND, 4 * PLAYBACK_SPEED)
        self.trails.rect(0, 0, self.width, self.height)
        self.trails.stroke_weight(1.5)
        segments = np.column_stack((previous, tips))
        batches = np.array_split(segments, len(self.TRAIL_COLOURS))
        for colour, batch in zip(self.TRAIL_COLOURS, batches, strict=True):
            self.trails.stroke(*colour, 65)
            self.trails.lines(batch)
        self.trails.end_draw()
        self.image(self.trails, 0, 0)

        self.stroke_weight(1)
        self.stroke(210, 230, 250, 12)
        origins = np.broadcast_to((self.width / 2, self.height / 2), joints.shape)
        self.lines(np.column_stack((origins, joints)))
        self.lines(np.column_stack((joints, tips)))

    def key_typed(self, e):
        if e.get_key() == "r":
            self.reset_simulation()
        elif e.get_key() == "e":
            image_dir = Path(__file__).resolve().parent / "_images"
            image_dir.mkdir(exist_ok=True)
            self.save(image_dir / "double_pendulum.jpg")


if __name__ == "__main__":
    sketch = DoublePendulum()
    sketch.run_sketch()
