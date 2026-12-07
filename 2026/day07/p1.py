#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import re
import sys
from dataclasses import dataclass

file = sys.argv[1]


type Loc = tuple[int, int]
type Delta = Loc

@dataclass
class At:
    loc: Loc

@dataclass
class Bet:
    a: str
    b: str

@dataclass
class Del:
    delta: Delta
    from_: str

instructions: dict[str, At | Bet | Del] = {}
with open(file) as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        node = line.split()[0]
        if "is at" in line:
            loc = line.split("is at ")[1]
            loc = tuple(map(int, loc.split(',')))
            instructions[node] = At(loc) # type: ignore
        elif "from" in  line:
            # print(line)
            m = re.fullmatch(r".+ is \+?(-?[0-9]+),\+?(-?[0-9]+) from (.+)", line)
            assert m, (m, line)
            y, x, from_ = m.groups()
            instructions[node] = Del((int(y), int(x)), from_)
        elif "between" in line:
            m = re.fullmatch(r".+ between (.+) and (.+)", line)
            assert m
            instructions[node] = Bet(*m.groups())
        else:
            assert 0
            
print(instructions)

def solv(node: str) -> Loc:
    ins = instructions[node]
    if isinstance(ins, At):
        return ins.loc
    elif isinstance(ins, Bet):
        ya, xa = solv(ins.a)
        yb, xb = solv(ins.b)
        return (ya + yb) // 2, (xa + xb) // 2
    elif isinstance(ins, Del):
        y, x = solv(ins.from_)
        yo, xo = ins.delta
        return y+yo, x+xo
    else:
        assert 0


print(solv("SHOVEL"))