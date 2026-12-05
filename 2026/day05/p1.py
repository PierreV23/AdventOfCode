#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import re
import sys


def do(operator: str, curr: int) -> int:
    if "->" in operator:
        (a, b) = operator.strip("[]").split("->")
        return int(str(curr).replace(a, b))

    m = re.fullmatch(pattern=r"\[([^0-9]*)([0-9]*)\]", string=operator)
    assert m, operator
    op, other = m.groups()

    match op:
        case "":
            return curr * 10 + int(other)
        case "*":
            return curr * int(other)
        case "/":
            return curr // int(other)
        case "oct":
            return int(f"{curr:o}")
        case "bksp":
            return curr // 10
        case _:
            assert 0


file = sys.argv[1]
with open(file) as f:
    instructions = f.readline().strip().split()

if __name__ == '__main__':
    q = [(0, 3)]
    done = set()
    for v, left in q:
        for op in instructions:
            new = do(op, v)
            if new in done or left == 0:
                continue
            else:
                q.append((new, left - 1))
                done.add(new)

    # print(done)
    print(sum(done))
