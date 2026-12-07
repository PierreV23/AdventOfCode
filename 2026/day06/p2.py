#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///


from copy import deepcopy

from p1 import corners, distances, file, nodes

with open(file) as f:
    IS_REAL = len(f.readlines()) > 10


SIZE = int(max(distances.values()) / 2 + 1)

neighbour = {}

for c1 in corners:
    neighbour[c1] = [
        c2
        for c2 in corners
        if c1 != c2 and distances[c1, c2] < SIZE
    ]

lu = corners[0]
ru = neighbour[lu][0]
ld = neighbour[lu][1]

def coord_calc(node):
    y = (SIZE - distances[ld, node] + distances[lu, node] - 1) // 2
    x = (SIZE - distances[ru, node] + distances[lu, node] - 1) // 2
    return y, x


coords = {
    node:coord_calc(node)
    for node in nodes
}


def check(coords: dict[str, tuple[int, int]], real: dict[str, tuple[int, int]]):
    coords = deepcopy(coords)
    id1 = real["1"]
    cy, cx = coords["1"]
    ry, rx = id1
    oy, ox = ry - cy, rx - cx
    for node, (cy, cx) in [*coords.items()]:
        coords[node] = cy + oy, cx + ox
    if all(
        real[id]==coords[id]
        for id in real
    ):
        return coords

def flip_y(C):
    return {
        node:(SIZE-y-1,x)
        for node, (y, x) in C.items()
    }

def flip_x(C):
    return {
        node:(y,SIZE-x-1)
        for node, (y, x) in C.items()
    }

flip_both = lambda C: flip_x(flip_y(C))

nothing = lambda C: C

def rotate(C):
    return {
        node:(x, y)
        for node, (y, x) in C.items()
    }

test = {
    "1": (11,20),
    "2": (10,22),
    "3": (12,20)
}

real = {
    "1": (47,30),
    "2": (29,59),
    "3": (56,35)
}

REAL = (test, real)[IS_REAL]
GOAL = ("7", "2026")[IS_REAL]

for f1 in [flip_y, flip_x, flip_both, nothing]:
    for f2 in [rotate, nothing]:
        C = f1(f2(deepcopy(coords)))
        if adjusted := check(C, REAL):
            print(f1, f2)
            print(adjusted[GOAL])



