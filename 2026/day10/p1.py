#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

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

def solv(region: Region, start: Coord) -> tuple[Coord, int]:
    visited = {start}
    queue = [(start, 0)]
    for (y, x), dist in queue:
        for dy, dx in deltas:
            n = ny, nx = y+dy, x+dx
            if n not in region or n in visited or region[n] == "#":
                continue
            if region[n] == "S":
                return n, dist + 1
            queue.append((n, dist+1))
            visited.add(n)
    assert 0

get_starts = lambda region: (coord for coord, char in region.items() if char == "@")

s = reduce(int.__mul__, (
        sum(
            solv(region, start)[1]
            for start in get_starts(region)
        )
        for region in regions
    ))

print(s)