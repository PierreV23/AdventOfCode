#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import sys

file = sys.argv[1]
with open(file) as f:
    barcodes = f.read().split()

def solve(barcode: str) -> int:
    for N in range(1, len(barcode) + 1):
        if all(
            len(set(barcode[i::N]) - {"?"}) <= 1 # only 1 color or all '?'
            for i in range(N)
            ):
            return N
    assert 0

if __name__ == '__main__':
    print(sum(map(solve, barcodes)))