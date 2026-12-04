#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

from p1 import barcodes, solve

print(solve("".join(barcodes)))