#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import sys
from math import sqrt

file = sys.argv[1]

with open(file) as f:
    seed = f.readline().strip().split()[-1]
    start = int(f.readline().strip().split()[-1])
    length = int(f.readline().strip().split()[-1])

def get_size_at_idx(base_length: int, idx: int):
    x = idx - base_length
    a = 1
    b = 1
    c = -2*x
    n = (-b + sqrt(b**2-4*a*c)) / 2*a
    return n

def sum_to(n):
    return n*(n+1) // 2

def get_new_idx(curr_idx: int):
    prev_idx_min = int(get_size_at_idx(len(seed), curr_idx))

    curr_length = prev_idx_min + 1
    curr_idx_min = sum_to(curr_length)
    curr_idx_diff = (curr_idx_min + len(seed) - curr_idx)
    reverse_offset = curr_length - curr_idx_diff

    new_idx_diff = (curr_length - 1 - reverse_offset)
    new_idx = int(prev_idx_min + new_idx_diff)

    return new_idx

def get_password(seed: str, start: int, length: int):
    password = []
    for i in range(length):
        idx = start-1+i
        while len(seed) <= (idx:=get_new_idx(idx)):
            ...
        password.append(seed[idx])

    return "".join(password)

print("part1")
print(get_password(seed, start, length))