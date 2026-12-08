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


# p2 is obviously gonna be 219834729348 gazillion times the size of p1

# im guessing its like
# f(n) = n*(n+1)/2
# length  = <seed length> + f(n)
# find n where length > password start + password length
# with n you know how many iterations it took
# then with n you can do a reverse search, starting with a high index and reversing 
# it to the previous index, untill the index lands on the original character, which has
# to happen for all of password length

# abcde
# step 1
# abcdea
# .    .

# step 2
# abcdeacb
#  []   []

# step 3
# abcdeacbedc
#   [ ]   [ ]


# too lazy to solve it mathemetically
def g(seed, start, length):
    minimum = start+length
    curr = 0
    prev = 0
    n = 0
    while curr + len(seed) <= minimum:
        n += 1
        prev = curr
        curr += n
    return prev, curr, n

print(seed, start, length)

new_idx_min, c, n = g(seed, start, length)

print()
print(n)
x = n*(n+1)//2
print(x)
# if x is known (like the idx youre looking for)
# n(n+1)/2 = x
# n^2 + n = 2x
# n^2 + n - 2x = 0
# familiar ;D
a = 1
b = 1
c = -2*x
# print((-b - sqrt(b**2-4*a*c)) // 2*a)
n = (-b + sqrt(b**2-4*a*c)) // 2*a
print(n)

def get(base_length: int, idx: int):
    x = idx - base_length
    a = 1
    b = 1
    c = -2*x
    n = (-b + sqrt(b**2-4*a*c)) / 2*a
    return n

print(get(len(seed), 60+8))

# 01234023432204341204
# 00000122333444455555666666 # output of get
# [   ].[][ ][  ][   ][    ]
# abcdeacbedccaedebcaecdebca
# 00000000001111111111222222 # idx
# 01234567890123456789012345
print()

# print(get(len(seed), 12))
# print(get(len(seed), 8))
# idx = 26
# new_idx_min = int(get(len(seed), idx))
# f = lambda n: n*(n+1) // 2
# # l = f(new_idx_min - 1)-1
# old_length = new_idx_min + 1
# old_idx_min = f(new_idx_min+1)
# print(new_idx_min, old_length, old_idx_min)
# # rev_idx = 
# old_idx_diff = old_length - (old_idx_min + len(seed) - idx)
# print(old_idx_diff)
# # new_length = get(len(seed), new_idx_min+len(seed)) // 1
# new_idx = int(new_idx_min + (old_length - 1 - old_idx_diff))
# print(new_idx)

def get_new_idx(idx: int):
    new_idx_min = int(get(len(seed), idx))
    f = lambda n: n*(n+1) // 2
    # l = f(new_idx_min - 1)-1
    old_length = new_idx_min + 1
    old_idx_min = f(new_idx_min+1)
    # print(new_idx_min, old_length, old_idx_min)
    # rev_idx = 
    old_idx_diff = old_length - (old_idx_min + len(seed) - idx)
    # print(old_idx_diff)
    # new_length = get(len(seed), new_idx_min+len(seed)) // 1
    new_idx = int(new_idx_min + (old_length - 1 - old_idx_diff))
    # print(new_idx)
    return new_idx

password = ""
for i in range(length):
    idx = start-1+i+100000000000000
    while len(seed) <= (idx:=get_new_idx(idx)):
        ...
    print(idx, seed[idx])
    password += seed[idx]

print(password)