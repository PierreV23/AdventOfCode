#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import re
import sys

file = sys.argv[1]

acc = 2026

with open(file) as f:
    for line in f.read().strip().split('\n'):
        m = re.fullmatch(r"acc = (-?[0-9]+|acc) ([-+]) (-?[0-9]+|acc)(?: if acc ([><]) (-?[0-9]+))?", line)
        assert m, line
        n1, op, n2, log, comparand = m.groups()
        assert (n1, n2)["+-".index(op)] == "acc"
        if (not log) or {">": int.__gt__, "<": int.__lt__}[log](acc, int(comparand)):
            if op == "-":
                acc = int(n1) - acc
            else:
                acc += int(n2)

print(acc)

