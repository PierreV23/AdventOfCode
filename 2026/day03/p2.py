#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import sys
from itertools import combinations

file = sys.argv[1]

type Coord = tuple[int, int]

all_trees: set[Coord] = set()
all_trees_list: list[Coord] = []

with open(file, 'r') as f:
    for row_idx, row in enumerate(f.readlines()):
        coords = [(row_idx, col_idx) for col_idx, char in enumerate(row) if char == "#"]
        all_trees.update(coords)
        all_trees_list.extend(coords)

squares = 0

def dist(t1: Coord, t2: Coord):
    return t2[0] - t1[0], t2[1] - t1[1]

def abs_dist(t1: Coord, t2: Coord):
    d1, d2 = dist(t1, t2)
    return abs(d1), abs(d2)


def infer(t1: Coord, t2: Coord) -> list[set[Coord]]:
    dr, dc = abs_dist(t1, t2)
    if 0 == dr:
        t3 = t1[0] + dc, t1[1]
        t4 = t2[0] + dc, t2[1]
        return [{t3, t4}]
    elif 0 == dc:
        return [set()]
    else:
        dr, dc = dist(t1, t2)
        assert dr > 0
        ls = [
            {(t1[0]+dc*delta, t1[1]-dr*delta), (t2[0]+dc*delta, t2[1]-dr*delta)}
            for delta in (1, -1)
        ]
        return ls

        



    
found: set[tuple[Coord, Coord, Coord, Coord]] = set()

for t1, t2 in combinations(all_trees_list, 2):
    for trees in infer(t1, t2):
        if trees and all_trees.issuperset(trees):
            trees = tuple(trees)
            v = (t1, t2, trees[0], trees[1])
            v = tuple(sorted(v))
            found.add(v)

# def display(trees: tuple[Coord, Coord, Coord, Coord]):
#     WIDTH = 7
#     HEIGHT = 7
#     for ridx in range(HEIGHT):
#         print("".join(".#"[(ridx, cidx) in trees] for cidx in range(WIDTH)))

# for f in found:
#     print()
#     display(f)
# print(found)

print(len(found))