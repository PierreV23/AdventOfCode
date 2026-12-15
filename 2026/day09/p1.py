#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

from collections import Counter
import itertools
import sys

file = sys.argv[1]

with open(file) as f:
    board = {
        (y,x):char
        for y, line in enumerate(f)
        for x, char in enumerate(line.strip("\n"))
        if line.strip("\n")
    }

original_count = Counter(board.values())

H = max(y for y, _x in board) + 1
W = max(x for _y, x in board) + 1
assert W == H
S = H

UP = -1, 0
DOWN = 1, 0
RIGHT = 0, 1
LEFT = 0, -1

# print(S, board)

def as_string():
    return "\n".join(
        "".join(board[y, x] for x in range(W)).replace(".", "█")
        for y in range(H)
    )


def ST(it, *args):
    if args:
        # print(it, args)
        it = itertools.chain([it], args)
    return tuple(sorted(it))

def within(y, x):
    return (0 <= y < H) and (0 <= x < W)

def infer(y, x):
    ok = {
        UP: {"|", "7", "F"}, # up
        DOWN: {"|", "J", "L"}, # down
        RIGHT: {"-", "J", "7"}, # right
        LEFT: {"-", "F", "L"} # left
    }
    convert = {
        ST(UP, DOWN): "|",
        ST(RIGHT, LEFT): "-",
        ST(UP, RIGHT): "L",
        ST(UP, LEFT): "J",
        ST(DOWN, RIGHT): "F",
        ST(DOWN, LEFT): "7"
    }
    fit = []
    blocked = []
    for (dy, dx), s in ok.items():
        coord = y + dy, x + dx
        if (not within(*coord)) or board[coord] == "#":
            blocked.append((dy, dx))
        elif board[coord] in s:
            fit.append((dy, dx))
        elif board[coord] != ".":
            blocked.append((dy, dx)) # when theres something around which cant be connected


    assert len(fit) <= 2 # of more than two trace point into this coord then thats illegal
    if len(fit) == 2:
        # print(fit)
        return convert[ST(fit)]
    
    # if len(blocked) > 2:
    #     print(as_string())
    assert len(blocked) <= 2, (y, x, blocked, board)
    if len(blocked) == 2:
        # print(blocked)
        a, b = blocked
        if a.index(0) == b.index(0):
            # blocked UP DOWN should become from LEFT RIGHT; (1, 0), (-1, 0) -> (0, 1), (0, -1)
            blocked = [(dx, dy) for dy, dx in blocked]
        else:
            # blocked UP RIGHT should become from DOWN LEFT; (-1, 0), (0, 1) -> (1, 0), (0, -1)
            blocked = [(-dy, -dx) for dy, dx in blocked]
        return convert[ST(blocked)]

kg = True
while kg:
    kg = False
    empty = [c for c,char in board.items() if char=='.']
    for y, x in empty:
        if inferred:=infer(y, x):
            board[y, x] = inferred
            kg = True


print(as_string())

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