#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

from collections import Counter
from copy import deepcopy
from functools import reduce

from p1 import DOWN, LEFT, RIGHT, ST, UP, board

print(Counter(board.values()))

# prolly make like a graph of every restored trace, because now there are many really long restored traces
# or more like a node, where theres a start and end coord
# then choose a random trace to start at
# then make a queue and go through every possible way to finish the trace into one big loop
# then quit early of something illegal is tried
# and backtrack if a branch ended up being wrong
#
# which reminds me is kinda like a sudoku solver
# maybe plan ahead and make it return all possible solutions, just incase there are multiple
type Coord = tuple[int, int]


def get_surrounding(y: int, x: int) -> list[Coord]:
    return [
        (y+dy, x+dx)
        for dy, dx in (DOWN, LEFT, RIGHT, UP)
    ]

def get_regions():
    empty_coords = {
        coord
        for coord, char in board.items()
        if char == "."
    }
    regions: list[set[Coord]] = []
    while empty_coords:
        region = {empty_coords.pop(),}
        queue = [*region]
        for coord in queue:
            for other in get_surrounding(*coord):
                if other in empty_coords:
                    empty_coords.remove(other)
                    region.add(other)
                    queue.append(other)
        regions.append(region)
    return regions

OK = {
    UP: {"|", "7", "F"},
    DOWN: {"|", "J", "L"},
    RIGHT: {"-", "J", "7"},
    LEFT: {"-", "F", "L"}
}

CONVERT = {
    ST(UP, DOWN): "|",
    ST(RIGHT, LEFT): "-",
    ST(UP, RIGHT): "L",
    ST(UP, LEFT): "J",
    ST(DOWN, RIGHT): "F",
    ST(DOWN, LEFT): "7"
}

def get_connections(region: set[Coord]) -> tuple[tuple[Coord, Coord], ...]:
    connections = set()
    for y, x in region:
        for dy, dx in (UP, DOWN, RIGHT, LEFT):
            coord = y+dy, x+dx
            if coord in board and board[coord] in OK[dy, dx]:
                connections.add((coord, (dy, dx)))
    return ST(connections) # type: ignore

def get_chars(region: set[Coord], connections: set[tuple[Coord, Coord]], present: dict[Coord, str], coord: Coord):
    must = []
    legal = []
    y, x = coord
    for dy, dx in (UP, DOWN, LEFT, RIGHT):
        new_coord = y+dy, x+dx
        if ((new_coord, (dy, dx)) in connections) or (present.get(new_coord, None) in OK[dy, dx]):
            must.append((dy, dx))
        elif new_coord in region and new_coord not in present:
            legal.append((dy, dx))

    if len(must) > 2:
        return None
    elif len(must) == 2:
        return CONVERT[ST(must)]
    elif must:
        return "".join(
            CONVERT[ST(d1, d2)]
            for d1 in must
            for d2 in legal
        )
    else:
        return "".join({
            CONVERT[ST(d1, d2)]
            for d1 in legal
            for d2 in legal
            if d1 != d2
        })

def translate(char, dy, dx):
    match char:
        case "|" | "-":
            return dy, dx
        case "F" | "J":
            return -dx, -dy
        case "L" | "7":
            return dx, dy
        case _:
            assert 0, char

       

def solve(region: set[Coord], connections, present: dict[Coord, str], empty, empty_idx):
    ret: list[dict[Coord, str]] = []
    coord = empty[empty_idx]
    if empty_idx == len(empty) - 1: # the last one
        if (c:=get_chars(region, connections, present, coord)):
            assert len(c) == 1
            present[coord] = c
            ret.append(deepcopy(present))
            present.pop(coord)
    else:
        if (chars:=get_chars(region, connections, present, coord)):
            for c in chars:
                present[coord] = c
                rec = solve(region, connections, present, empty, empty_idx + 1)
                ret.extend(rec)
            present.pop(coord)
    return ret



def solve_region(region: set[Coord]):
    region = {*region}
    empty: list[Coord] = sorted(region)
    connections = set(get_connections(region))
    present = {}

    return solve(region, connections, present, empty, 0)

type Node = tuple[Coord, Coord]
type Edge = tuple[Node, Node]

def trace(present: dict[Coord, str]) -> tuple[Edge, ...] | None:
    edges: set[tuple[Coord, Coord, Coord, Coord]] = set()
    for (y, x), char in present.items():
        if char == "#": continue
        dy, dx = {
            "-": (0, -1),
            "|": (-1, 0),
            "F": (-1, 0),
            "L": (1, 0),
            "J": (1, 0),
            "7": (-1, 0)
        }[char]
        visited = set()
        while True: # find the earliest spot
            if (y, x) in visited:
                return None
            visited.add((y, x),)
            ndy, ndx = translate(char, dy, dx)
            ny, nx = y + ndy, x + ndx
            if (ny, nx) not in present:
                pre_start = (ny, nx)
                break
            else:
                char = present[ny, nx]
                dy, dx = ndy, ndx
                y, x = ny, nx
        start = (y, x)
        end = None
        visited = {(y, x),}
        dy, dx = -dy, -dx
        B = True
        while True:
            if B:
                ndy, ndx = dy, dx
                B = False
            else:
                ndy, ndx = translate(char, dy, dx)
            ny, nx = y + ndy, x + ndx
            if (ny, nx) not in present: # done
                post_end = (ny, nx)
                end = y, x
                break
            elif (ny, nx) in visited:
                return
            else:
                char = present[ny, nx]
                dy, dx = ndy, ndx
                y, x = ny, nx
                visited.add((ny, nx))
        assert end is not None
        edges.add((pre_start, start, end, post_end))
    return ST({
        ST(ST(ps, s), ST(pe, e))
        for ps, s, e, pe in edges
    })

type Edges = tuple[Edge, ...]
type RegionEdges = set[Edges] # all possible edges for a region which were computed locally per region

regions = get_regions()
regions.sort(key=min)
regions_edges: list[RegionEdges] = []
regions_btw: dict[tuple[Edge, ...], list[dict[Coord, str]]] = {}
node_map_sols: dict[Node, int] = {}
for region in regions:
    solutions = solve_region(region) 
    edge_solutions: RegionEdges = set()
    for present in solutions: # each present was a way to fill up a region
        if t:=trace(present): # trace turns that into a collection (tuple) of edges
            regions_btw.setdefault(t, []).append(present) # keep the present so we can count how often each type of trace occurs later, because if more than 1 region setup created the same exact Edges thatd mean the final solution could have multiple different values
            edge_solutions.add(t)
    assert edge_solutions
    regions_edges.append(edge_solutions)
    node_map_sols.update({
        node:len(regions_edges) - 1
        for sol in edge_solutions
        for edge in sol
        for node in edge
    })
    # print(edge_solutions)

assert all(map(len, regions_btw.values()))

print(reduce(int.__mul__, map(len, regions_edges)))

board_region = {
    k:v
    for k,v in board.items()
    if v != "."
}
t = trace(board_region)
assert t
board_edges = t

# print(board_edges)

# a recursive function that tries more and more regions till it finds one that doesnt loop, get out early if it loops

type Field = dict[Node, set[Node]]



field = {}
for n1, n2 in board_edges:
    field.setdefault(n1, set()).add(n2)
    field.setdefault(n2, set()).add(n1)

def has_loop(field: Field) -> bool:
    for starting_node in field:
        visited = set()
        prev_node = starting_node
        curr_node = next(iter(field[prev_node]))
        while True:
            if curr_node in visited:
                return True
            visited.add(curr_node)
            next_node = field[curr_node] - {prev_node}
            if next_node:
                assert len(next_node) == 1, (field[curr_node], "-", curr_node, "-", next_node, len(next_node))
                prev_node = curr_node
                curr_node, = next_node
            else:
                break
    return False

assert not has_loop(field)

def is_one_big_loop(field: Field):
    start = next(iter(field))
    prev_node, curr_node = start, next(iter(field[start]))
    visited = {start}
    while curr_node != start:
        if curr_node in visited:
            return False
        visited.add(curr_node)
        next_node = field[curr_node] - {prev_node}
        if not next_node:
            return False
        prev_node, (curr_node,) = curr_node, next_node
    return len(visited) == len(field)


def rec(field: Field, idx: int) -> set[tuple[Edge, ...]] | None: # returns a list of region (1 region is a list of edges), that together formed a big looping board
    # regions_edges: list[RegionEdges] # a list of regions, each region has a set of solutions (a set of edges)
    # node_map_sols: dict[Node, int] # a mapping of a Node and to what region it belongs (index to list above)
    region_edges = regions_edges[idx]
    for edges in region_edges:
        if any(n2 in field.get(n1, ()) for n1, n2 in edges):
            continue
        for n1, n2 in edges:
            field.setdefault(n1, set()).add(n2)
            field.setdefault(n2, set()).add(n1)
        if has_loop(field):
            if (idx == len(regions_edges) - 1) and is_one_big_loop(field):
                return {edges}
            else:
                for n1, n2 in edges:
                    field.setdefault(n1, set()).remove(n2)
                    field.setdefault(n2, set()).remove(n1)
                continue
        if (idx < len(regions_edges) - 1) and (r:=rec(field, idx + 1)):
            r.add(edges)
            return r
        else:
            for n1, n2 in edges:
                field.setdefault(n1, set()).remove(n2)
                field.setdefault(n2, set()).remove(n1)


sol = rec(field, 0)
assert sol
for edges in sol:
    region_board = regions_btw[edges]
    assert len(region_board) == 1
    board.update(region_board[0])



costs = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13
}

def pf(y, x):
    return 1 + y + x*1000

s = sum(
    pf(*coord) * costs[char]
    for coord, char in board.items()
    if char in costs
)

print(s)
        
        



