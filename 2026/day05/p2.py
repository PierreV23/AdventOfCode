#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

from p1 import do, instructions

q = [0]
done = set()
for v in q:
    for op in instructions:
        new = do(op, v)
        if new in done or new > 9999:
            continue
        else:
            q.append(new)
            done.add(new)

# print(done)
print(sum(done))