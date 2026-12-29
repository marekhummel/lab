import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation

ENTS = 20

locations = np.random.rand(ENTS, 2)

fig, ax = plt.subplots()
scatter = ax.scatter(locations[:, 0], locations[:, 1])
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_axis_off()
fig.subplots_adjust(left=0, right=1, top=1, bottom=0)


def update_points(_frame):
    locations[:, 0] = (locations[:, 0] + 0.01) % 1
    scatter.set_offsets(locations)


animation = FuncAnimation(fig, update_points, interval=30, cache_frame_data=False)
plt.show()
