#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///


import sys
from pathlib import Path

file = (sys.argv[1:] or [Path(__file__).parent / "test"])[0]
print(file)
with open(file) as f:
    man = [
        (line.split('-')[0], line.split('-')[1].split(','))
        for line in f.read().strip().split()
    ]

nodes = {}

for node, others in man:
    nodes.setdefault(node, []).extend(others)
    for other in others:
        nodes.setdefault(other, []).append(node)

# idrk what the real input looks like but im guessing its a grid of many squared and theyre all perfectly connected?
assert sum(
    len(attached) == 2 # corners
    for _node, attached in nodes.items()
) == 4 # 4 corners

side_node_count = sum(
    len(attached) == 3 # sides
    for _node, attached in nodes.items()
)

assert side_node_count % 4 == 0 # divisible by 4

internal_node_count = sum(
    len(attached) == 4 # internal in grid
    for _node, attached in nodes.items()
)

assert internal_node_count == (side_node_count / 4)**2

# seems like it really is a perfect grid

# ig easiest is to just walk from every place to each corner

corners = [
    node
    for node, attached in nodes.items()
    if len(attached) == 2 # corners
]

distances = {
    (corner, corner): 0
    for corner in corners
}

for corner in corners:
    step = 0
    visited = {corner,}
    q = [(corner, 0)]
    for node, dist in q:
        for other in nodes[node]:
            if other in visited:
                continue
            assert (corner, other) not in distances # sanity check
            distances[corner, other] = dist + 1
            q.append((other, dist+1))
            visited.add(other)

# print(distances)

# max_distance = max(distances.values())

# pairs = [
#     k
#     for k,v in distances.items()
#     if v == max_distance
# ]

# print(pairs)

for node in nodes:
    dists = {
        distances[corner, node]
        for corner in corners
        if corner != node
    }
    if len(dists) == 1:
        print(dists, node)