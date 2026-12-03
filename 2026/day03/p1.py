#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import sys
from itertools import combinations

file = sys.argv[1]

type Coord = tuple[int, int]

rows: list[set[Coord]] = []
all_trees: set[Coord] = set()

with open(file, 'r') as f:
    for row_idx, row in enumerate(f.readlines()):
        coords = {(row_idx, col_idx) for col_idx, char in enumerate(row) if char == "#"}
        rows.append(coords)
        all_trees.update(coords)

print(rows)


def dist(t1: Coord, t2: Coord):
    assert len({*t1, *t2}) < 4
    return abs(t1[0] - t2[0]) + abs(t1[1] - t2[1])

def infer(t1: Coord, t2: Coord) -> set[Coord]:
    d = dist(t1, t2)
    t3 = t1[0] + d, t1[1]
    t4 = t2[0] + d, t2[1]
    return {t3, t4}

squares = 0

for row in rows:
    for t1, t2 in combinations(row, 2):
        other = infer(t1, t2)
        if all_trees.issuperset(other):
            squares += 1

print(squares)