#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import re

do_cache = {}

def do(operator: str, curr: int) -> int:
    if operator in do_cache: # not as efficient as preprocessing but whatever
        op, other = do_cache[operator]
    elif "->" in operator:
        do_cache[operator] = ("->", operator.strip("[]").split("->"))
        op, other = do_cache[operator]
    else:
        g = re.match(pattern=r"\[([^0-9]*)([0-9]*)\]", string=operator)
        assert g, (g, operator)
        op, other = g.groups()
        do_cache[operator] = op, other
    # print(op, "-", other)
    # print()
    match op:
        case "":
            return curr * 10 + int(other)
        case "*":
            return curr * int(other)
        case "/":
            return curr // int(other)
        case "->":
            return int(str(curr).replace(other[0], other[1]))
        case "oct":
            return int(f"{curr:o}")
        case "bksp":
            return curr // 10
        case _:
            assert 0

# honestly likely p2 will be 120938290354 gazillion instructions and i'll just implement caching, less copying and preprocessed ops
def r(instructions: list[str], curr: int, ins_left: int) -> set[int]:
    if ins_left == 0:
        return {curr,}
    ret = set()
    for ins in instructions:
        if ins == "noop":
            ret.add(curr)
            continue
        new = do(ins, curr)
        ret.update(r(instructions, new, ins_left-1))
    return ret
    assert 0



import sys

file = sys.argv[1]
with open(file) as f:
    instructions = f.readline().strip().split()
print(instructions)
instructions.append("noop")
result = r(instructions, 0, 3)
print(result)
print(sum(result))