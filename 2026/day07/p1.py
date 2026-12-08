#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = ["sympy"]
# ///

import re
import sys

from sympy import Eq, Symbol, linsolve, sympify

file = sys.argv[1]


symbols = {}
funcs = {"Bet": lambda m, n: (m + n) / 2, "Del": lambda m, d: m + d}


def add_symbols(it):
    for i in it:
        symbols[i] = Symbol(i)


def parse(s):
    return sympify(s, locals={**funcs, **symbols})


y_equations = []
x_equations = []

with open(file) as f:
    for line in f.read().strip().split("\n"):
        if m := re.fullmatch(r"(.+) is at ([0-9]+),([0-9]+)", line):
            node, y, x = m.groups()
            add_symbols((node,))
            y_equations.append(Eq(parse(node), parse(y)))
            x_equations.append(Eq(parse(node), parse(x)))
        elif m := re.fullmatch(r"(.+) is \+?(-?[0-9]+),\+?(-?[0-9]+) from (.+)", line):
            node, dy, dx, other = m.groups()
            add_symbols((node, other))
            y_equations.append(Eq(parse(node), parse(f"Del({other}, {dy})")))
            x_equations.append(Eq(parse(node), parse(f"Del({other}, {dx})")))
        elif m := re.fullmatch(r"(.+) is between (.+) and (.+)", line):
            node, a, c = m.groups()
            add_symbols((node, a, c))
            y_equations.append(Eq(parse(node), parse(f"Bet({a}, {c})")))
            x_equations.append(Eq(parse(node), parse(f"Bet({a}, {c})")))
        else:
            assert 0, line

syms = list(symbols.values())
solutions_y = dict(zip(syms, *linsolve(y_equations, syms)))
solutions_x = dict(zip(syms, *linsolve(x_equations, syms)))

symbol_shovel = symbols["SHOVEL"]
print("part 1")
print(solutions_y[symbol_shovel], solutions_x[symbol_shovel])
