#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///


from copy import deepcopy

from p1 import corners, distances, nodes, side_node_count

_ = distances
_ = corners

S = int(side_node_count / 4 + 2)

print(S, side_node_count / 4 + 2)

neighbour = {}

for c1 in corners:
    neighbour[c1] = [
        c2
        for c2 in corners
        if c1 != c2 and distances[c1, c2] < S
    ]

print(neighbour)
lu = corners[0]
ru = neighbour[lu][0]
ld = neighbour[lu][1]
# rd = next(c for c in corners if c not in (lu, ru, ld))

print(lu, ru, ld)

coords = {}

def coord_calc(node):
    y = (S - distances[ld, node] + distances[lu, node] - 1) // 2
    x = (S - distances[ru, node] + distances[lu, node] - 1) // 2
    return y, x

for node in nodes:
    coords[node] = coord_calc(node)

# print(coords)

assert len(set(coords.values())) == len([*coords.values()])

print(max(coords.values()))

test = {
    "1": (11,20),
    "2": (10,22),
    "3": (12,20)
}

def t(coords: dict[str, tuple[int, int]], real: dict[str, tuple[int, int]]):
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
        node:(S-y-1,x)
        for node, (y, x) in C.items()
    }

def flip_x(C):
    return {
        node:(y,S-x-1)
        for node, (y, x) in C.items()
    }

flip_both = lambda C: flip_x(flip_y(C))

nothing = lambda C: C

def rotate(C):
    return {
        node:(x, y)
        for node, (y, x) in C.items()
    }

real = {
    "1": (47,30),
    "2": (29,59),
    "3": (56,35)
}

for f1 in [flip_y, flip_x, flip_both, nothing]:
    for f2 in [rotate, nothing]:
        C = f1(f2(deepcopy(coords)))
        if ret := t(C, real):
            print(f1, f2)
            print(ret["2026"])



