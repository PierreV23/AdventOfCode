#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import heapq
import sys
from functools import reduce

file = sys.argv[1]

with open(file) as f:
    regions_raw = f.read().strip().split("\n\n")

type Coord = tuple[int, int]
type Region = dict[Coord, str]

regions: list[Region] = [
    {
        (y, x): char
        for y, line in enumerate(region.split("\n"))
        for x, char in enumerate(line)
    }
    for region in regions_raw
]

deltas = [
    (dy, dx)
    for dy in range(-1, 2)
    for dx in range(-1, 2)
    if abs(dy) + abs(dx) == 1
]

def dists(region: Region):
    Ss = [coord for coord, char in region.items() if char == "S"]
    d: dict[Coord, int] = {
        s:0
        for s in Ss
    }
    queue = [*Ss]
    for c in queue:
        y, x = c
        for dy, dx in deltas:
            n = ny, nx = y+dy, x+dx
            if (n in d) or region[n] == "#":
                continue
            d[n] = d[c] + 1
            queue.append(n)
    return d



def solv(region: Region, start_nodes: tuple[Coord, ...]) -> tuple[tuple[Coord, ...], int]:
    distances = dists(region)
    visited = set()
    queue = [(max(distances[n] for n in start_nodes), start_nodes, 0)]
    heapq.heapify(queue)
    while queue:
        _curr_max_dist, coords, dist = heapq.heappop(queue)
        if coords in visited:
            continue
        visited.add(coords)
        for dy, dx in deltas:
            new: tuple[Coord, ...] = tuple(
                n if region[(n:=(y+dy, x+dx))]!="#" else (y, x)
                for y, x in coords
            )
            if new in visited:
                continue
            nd = dist + 1
            if all(region[n] == "S" for n in new):
                print(new, nd)
                return new, nd
            heapq.heappush(queue, (nd+max(distances[n] for n in new), new, nd))
    assert 0

get_starts = lambda region: (coord for coord, char in region.items() if char == "@")

s = reduce(int.__mul__, (
        solv(region, tuple(get_starts(region)))[1]
        for region in regions
    ))

print(s)