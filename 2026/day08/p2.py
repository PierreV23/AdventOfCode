#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = []
# ///

from p1 import get_password, length, seed, start

print("\npart2")
print(get_password(seed, start + 100_000_000_000_000, length))