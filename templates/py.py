#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

import sys

file = sys.argv[1]

with open(file) as f:
    ...