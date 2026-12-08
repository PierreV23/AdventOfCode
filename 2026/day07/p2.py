#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = ["sympy"]
# ///

import re
import sys
from copy import deepcopy
from dataclasses import dataclass
from typing import TypeIs

file = sys.argv[1]

type Coords = tuple[int, int]

def ST(x):
    return tuple(sorted(x))

@dataclass(unsafe_hash=True)
class At:
    coord: Coords

@dataclass(unsafe_hash=True)
class Delta:
    delta: Coords
    from_: str

@dataclass()
class Between:
    a: str
    c: str

    def __post_init__(self):
        self.normalize()

    def normalize(self):
        self.a, self.c = ST((self.a, self.c))

    def _key(self):
        return ST((self.a, self.c))

    def __eq__(self, other):
        return isinstance(other, Between) and self._key() == other._key()

    def __hash__(self):
        return hash(self._key())


type T = At | Delta | Between

origin_relations: list[tuple[str, T]] = []

all_symbols = set()

with open(file) as f:
    for line in f.read().strip().split('\n'):
        if (m:=re.fullmatch(r"(.+) is at ([0-9]+),([0-9]+)", line)):
            node, y, x = m.groups()
            origin_relations.append((node, At((int(y), int(x)))))
        elif (m:=re.fullmatch(r"(.+) is \+?(-?[0-9]+),\+?(-?[0-9]+) from (.+)", line)):
            node, dy, dx, other = m.groups()
            all_symbols.update({node, other})
            origin_relations.append((node, Delta((int(dy), int(dx)), other)))
        elif (m:=re.fullmatch(r"(.+) is between (.+) and (.+)", line)):
            node, a, c = m.groups()
            all_symbols.update({node, a, c})
            origin_relations.append((node, Between(a, c)))
        else:
            assert 0, line



def is_at(t: T) -> TypeIs[At]:
    return isinstance(t, At)

def is_delta(t: T) -> TypeIs[Delta]:
    return isinstance(t, Delta)

def is_between(t: T) -> TypeIs[Between]:
    return isinstance(t, Between)


# checking if any nodes live on same coord
d = {}

for node, rel in origin_relations:
    if is_at(rel):
        d.setdefault(rel.coord, []).append(node)
    
assert all(len(v)==1 for v in d.values())

def dupe_pairs_to_multi(dupe_pairs: list[tuple[str, str]]):
    multi_dupes = []
    all_multi_dupes = set()

    for l1 in dupe_pairs:
        for l2 in dupe_pairs:
            if l1 == l2:
                continue
            s1 = set(l1)
            s2 = set(l2)
            if s1 & s2:
                multi_dupes.append(s1 | s2)
                all_multi_dupes |= s1
                all_multi_dupes |= s2

    new = [
        dupe_pair
        for dupe_pair in dupe_pairs
        if not any(
            i in all_multi_dupes
            for i in dupe_pair
        )
    ]
    new.extend(
        ST(multi_dupe)
        for multi_dupe in multi_dupes
    )
    
    return set(new)


# finding if any Between share the same 2
def between_equal(relations):
    d = {}

    for node, rel in relations:
        if is_between(rel):
            d.setdefault(ST((rel.a, rel.c)), []).append(node)

    dupe_pairs = [
        ST(v)
        for k, v in d.items()
        if len(v) > 1
    ]

    return dupe_pairs_to_multi(dupe_pairs)


dupes = between_equal(origin_relations)

# many that share the same between relation, and thus are equal

# print(dupes)

# assert len(dupes) * 2 == {inner for dupe in dupes for inner in dupe} # not true


def replace_dupes(relations, dupes):
    relations = deepcopy(relations)
    for group in dupes:
        new_name, *to_replace = sorted(group, key=lambda n: (len(n), n))
        for idx, (node, rel) in enumerate(relations):
            if node in to_replace:
                relations[idx] = new_name, rel
            if is_between(rel):
                if rel.a in to_replace:
                    rel.a = new_name
                if rel.c in to_replace:
                    rel.c = new_name
                rel.normalize()
            elif is_delta(rel):
                if rel.from_ in to_replace:
                    rel.from_ = new_name
            else:
                assert is_at(rel), rel
    return relations


relations = replace_dupes(origin_relations, dupes)
relations = [*set(relations)]
print()

assert not between_equal(relations)


d = {}
for node, rel in relations:
    if not is_between(rel): continue
    d.setdefault((node, rel.a), []).append(rel.c)

print(ST([
    (k,v)
    for k,v in d.items()
    if len(v) > 1
]))

def between_equal2(relations):
    dupe_pairs = []

    d = {}
    for node, rel in relations:
        if not is_between(rel): continue
        d.setdefault((node, rel.a), []).append(rel.c)

    dp1 = [
        ST(v)
        for v in d.values()
        if len(v) > 1
    ]
    print(dp1)
    dupe_pairs.extend(dp1)

    print()
    
    d = {}
    for node, rel in relations:
        if not is_between(rel): continue
        d.setdefault((node, rel.c), []).append(rel.a)

    dp2 = [
        ST(v)
        for v in d.values()
        if len(v) > 1
    ]
    print(dp2)

    dupe_pairs.extend(dp2)

    return dupe_pairs_to_multi(dupe_pairs)

print()

dupes = between_equal2(relations)

relations = replace_dupes(relations, dupes)
relations = [*set(relations)]
print("EXTRA")
assert not between_equal2(relations)
assert not between_equal(relations)

def delta_equal(relations):
    d = {}
    for node, rel in relations:
        if not is_delta(rel): continue
        d.setdefault((node, rel.delta), []).append(rel.from_)
        d.setdefault((rel.from_, tuple(-n for n in rel.delta)), []).append(node)

    dp = [
        ST(v)
        for v in d.values()
        if len(v) > 1
    ]

    return dupe_pairs_to_multi(dp)

print()
dupes = delta_equal(relations)
relations = replace_dupes(relations, dupes)
relations = [*set(relations)]

# lmao the bruteforcing
dupes = between_equal2(relations)
relations = replace_dupes(relations, dupes)
relations = [*set(relations)]

assert not between_equal2(relations)
assert not between_equal(relations)

dupes = delta_equal(relations)
relations = replace_dupes(relations, dupes)
relations = [*set(relations)]
assert not between_equal2(relations)
assert not between_equal(relations)
assert not delta_equal(relations)

# sys.exit()

instructions = {}
for node, rel in relations:
    instructions.setdefault(node, []).append(rel)

# print([
#     (k,v)
#     for k,v in instructions.items()
#     if len(v) > 1
# ])
solved_ = {}

def solved(node: str, coord: Coords):
    assert solved_.get(node, coord) == coord
    solved_[node] = coord

def solv(node: str) -> Coords | None:
    found = None
    if node in solved_:
        return solved_[node]
    if node not in instructions:
        return None
    for ins in instructions[node]:
        if isinstance(ins, At):
            found = ins.coord
        elif isinstance(ins, Between):
            if( a:=solv(ins.a)) and (c:=solv(ins.c)):
                ya, xa = a
                yc, xc = c
                found = (ya + yc) // 2, (xa + xc) // 2
        elif isinstance(ins, Delta):
            if r:=solv(ins.from_):
                y, x = r
                yo, xo = ins.delta
                found = y+yo, x+xo
        else:
            assert 0, ins
    if found:
        solved(node, found)
        return found
    return None

for node in instructions:
    solv(node)

print(solv("SHOVEL"))
print(solv("X"))

# honestly idk if much of the above even mattered

strings = [[], []]

from sympy import Eq, Symbol, solve, sympify

symbols = {
    symbol: Symbol(symbol)
    for symbol in all_symbols
}
funcs = {"Bet": lambda m, n: (m+n) / 2, "Del": lambda m, d: m+d}

def parse(s):
    return sympify(s, locals={**funcs, **symbols})


equations = [[], []]

for idx in 0, 1:
    print(); print()
    print("functions")
    print("Bet(m, n) = (m+n) / 2")
    print("Del(m, d) = m + d")
    print()
    for node in sorted(instructions):
        for ins in instructions[node]:
            if is_delta(ins):
                strings[idx].append(f"{node} = Del({ins.from_}, {ins.delta[idx]})")
                equations[idx].append(Eq(parse(node), parse(f"Del({ins.from_}, {ins.delta[idx]})")))
            elif is_between(ins):
                a = solved_.get(ins.a, None)
                a = a[idx] if a else ins.a
                c = solved_.get(ins.c, None)
                c = c[idx] if c else ins.c
                strings[idx].append(f"{node} = Bet({a}, {c})")
                try:
                    equations[idx].append(Eq(parse(node), parse(f"Bet({a}, {c})")))
                except:
                    print(a, c)
                    raise
            else:
                assert is_at(ins)
                strings[idx].append(f"{node} = {ins.coord[idx]}")
                equations[idx].append(Eq(parse(node), parse(f"{ins.coord[idx]}")))
                # assert 0, (node, ins)
    # print("\n".join(strings[idx]))
    print(solve(equations[idx]))