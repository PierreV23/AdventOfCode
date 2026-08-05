#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "numpy",
#   "scipy",
#   "scikit-image"
# ]
# ///
import numpy as np
import sys
import dataclasses

lines = [*sys.stdin]

@dataclasses.dataclass
class Point:
    x: int
    y: int

points = np.array([
    Point(*[int(n) for n in point.strip().split(',')])
    for point in lines
    if point.strip()
])

# print(len(points))
# print(max((
#     (point1, point2)
#     for point1 in points
#     for point2 in points
#     if point1!=point2
# ), key=lambda p1_p2: abs(p1_p2[0].x - p1_p2[1].x) * abs(p1_p2[0].y - p1_p2[1].y))
# )

# exit()

min_y = min(points, key=lambda point: point.y).y
min_x = min(points, key=lambda point: point.x).x
for point in points:
    point.x -= min_x - 1
    point.y -= min_y - 1

print(
    max(points, key=lambda point: point.y).y,
    max(points, key=lambda point: point.x).x
)



height = max(points, key=lambda point: point.y).y
width = max(points, key=lambda point: point.x).x

print("init grid")
grid = np.zeros((height + 2, width + 2), dtype=np.int8)
print("grid done")

# exit()
from pprint import pprint


def print_grid(grid: list[list[str]]):
    for row in grid:
        print(''.join((['.', '#', '@'][int(c)] for c in row)))

# print_grid(grid)

import numpy as np

prev_point = points[-1]

for curr_point in points:
    # print()
    # print(prev_point, curr_point)
    if prev_point.x == curr_point.x:
        y_min = min(prev_point.y, curr_point.y)
        y_max = max(prev_point.y, curr_point.y)
        grid[y_min:y_max+1, prev_point.x] = 1
    elif prev_point.y == curr_point.y:
        x_min = min(prev_point.x, curr_point.x)
        x_max = max(prev_point.x, curr_point.x)
        grid[prev_point.y, x_min:x_max+1] = 1
    else:
        assert 0
    prev_point = curr_point
# print_grid(grid)

from skimage.segmentation import flood_fill


print("fill")
grid = flood_fill(grid, (0, 0), 2, connectivity=1)

exit()
print("Writing 0.txt")
with open('0.txt', 'w') as f:
    for y in range(grid.shape[0]):
        x_coords = np.where(grid[y] == 0)[0]
        for x in x_coords:
            f.write(f'{x + min_x - 1},{y + min_y - 1}\n')

import gc
gc.collect()


print("Writing 1.txt")
with open('1.txt', 'w') as f:
    for y in range(grid.shape[0]):
        x_coords = np.where(grid[y] == 1)[0]
        for x in x_coords:
            f.write(f'{x + min_x - 1},{y + min_y - 1}\n')

del grid
gc.collect()

print("Done")
