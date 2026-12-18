#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import re
import sys

file = sys.argv[1]
lines = []
with open(file) as f:
    for line in f.read().strip().split('\n'):
        m = re.fullmatch(r"acc = (-?[0-9]+|acc) ([-+]) (-?[0-9]+|acc)(?: if acc ([><]) (-?[0-9]+))?", line)
        assert m, line
        g = n1, op, n2, log, comparand = m.groups()
        assert (n1, n2)["+-".index(op)] == "acc"
        lines.append(g)

nr = 0
q = {(2026, 2026)}
for n1, op, n2, log, comparand in lines[::-1]:
    nr += 1
    nq = set()
    for lo_new, hi_new in q:
        f = {">": int.__gt__, "<": int.__lt__}[log] if log else None
        if op == "-":
            # new = n1 - old
            # rewritten as
            # old = n1 - new
            # but swap lo and hi
            hi_old = int(n1) - lo_new
            lo_old = int(n1) - hi_new
        else:
            # new = old + n2
            # rewritten as
            # old = new - n2
            hi_old = hi_new - int(n2)
            lo_old = lo_new - int(n2)

        if not f:
            nq.add((lo_old, hi_old))
        else:
            c = int(comparand)
            if log == ">":
                lo, hi = max(lo_old, c+1), hi_old
            else:
                lo, hi = lo_old, min(hi_old, c-1)
            if lo <= hi:
                nq.add((lo, hi))

            if log == ">":
                lo, hi = lo_new, min(hi_new, c)
            else:
                lo, hi = max(lo_new, c), hi_new
            if lo <= hi:
                nq.add((lo, hi))

    nq = sorted(nq)
    fq = [nq[0]]
    for o in nq[1:]:
        ol, oh = o
        cl, ch = fq[-1]
        if ol <= ch + 1:
            fq[-1] = (cl, max(ch, oh))
        else:
            fq.append(o)
        
            
    print(nr, len(lines), len(fq))
    q = fq


# print(q)

print(q)
print(sum(
    hi-lo+1
    for lo, hi in q
))