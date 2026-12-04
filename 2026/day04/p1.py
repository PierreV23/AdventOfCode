#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.14.*"
# dependencies = ["numpy"]
# ///
import numpy as np

# maak de minst mogelijk instructies I
# zodat de barcode B in de output O van de instructies past

# mijn idee:
# zet B om naar een array
# slice de array naar S, met chunks van N
# for Ni in range(1, N)
#   S = B.split_chunks(N)
#   if S[-1] niet dezelfde lengte als S[0], suffix S[-1] dan met '?' tot dezelfde lengte
#   Si = iter(S)
#   Ic = next(Si)
#   for s in Si:
#     c = Ic == s # boolean array indicating if Ic and s matches
#     fn = (Ic == '?') | (s == '?') # spots that were free now
#     fl = (Ic == '?') & (s == '?') # spots that are still free later
#     if all(c | fn): # if everything matched
#       Ic[s != '?'] = s[s != '?']
#     else:
#       break # go to next Ni
#   else:
#     return Ic
# geen repetitie

def split(a, size):
    return np.split(a, range(size, len(a), size))

def get_instruction(barcode: str):
    B = np.array([*barcode])
    for N in range(1, len(barcode) + 1):
        S = split(B.copy(), N)
        # print(S)
        S[-1] = np.pad(S[-1], (0, len(S[0]) - len(S[-1])), constant_values='?')
        Si = iter(S)
        Ic = next(Si)
        for s in Si:
            c = Ic == s
            fn = (Ic == '?') | (s == '?')
            if all(c | fn): # if everything matched
                Ic[s != '?'] = s[s != '?']
            else:
                break
        else:   
            return Ic
    raise Exception("huh??")




import sys

file = sys.argv[1]
with open(file) as f:
    barcodes = f.read().split()

# print(get_instruction("?rv"))
# sys.exit()
print(barcodes)
som = 0
for barcode in barcodes:
    i = get_instruction(barcode)
    # print(f"{barcode=} = {i=} = {len(i)=}")
    som += len(i)

print(som)
