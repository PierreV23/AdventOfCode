#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = ["sympy"]
# ///

from p1 import solutions_x, solutions_y, symbols

print("\npart 2")
symbol_x = symbols["X"]
print(solutions_y[symbol_x], solutions_x[symbol_x])