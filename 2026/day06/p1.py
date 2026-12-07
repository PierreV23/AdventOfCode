#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///


import sys

file = sys.argv[1]

with open(file) as f:
    man = [
        (line.split('-')[0], line.split('-')[1].split(','))
        for line in f.read().strip().split()
    ]

nodes = {}

for node, neighbours in man:
    nodes.setdefault(node, []).extend(neighbours)
    for neighbour in neighbours:
        nodes.setdefault(neighbour, []).append(node)

corners = [
    node
    for node, attached in nodes.items()
    if len(attached) == 2
]

distances = {
    (corner, corner): 0
    for corner in corners
}

for corner in corners:
    visited = {corner,}
    queue = [(corner, 0)]
    for node, dist in queue:
        for neighbour in nodes[node]:
            if neighbour in visited:
                continue
            distances[corner, neighbour] = dist + 1
            queue.append((neighbour, dist+1))
            visited.add(neighbour)


if __name__ == "__main__":
    for node in nodes:
        dists = {
            distances[corner, node]
            for corner in corners
            if corner != node
        }
        if len(dists) == 1:
            print(dists, node)