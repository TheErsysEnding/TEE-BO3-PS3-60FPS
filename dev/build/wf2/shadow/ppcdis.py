"""ppcdis.py start end [start end ...]: prints ranges of the game's main program from build/dis12.txt (one pass)"""
import re, sys
A = [int(x, 16) for x in sys.argv[1:]]; R = list(zip(A[::2], A[1::2])); out = {r: [] for r in R}; hi = max(e for _, e in R)
for ln in open('@BO3@/build/dis12.txt', encoding='utf8', errors='replace'):
    m = re.match(r'\s*([0-9a-f]+): (.*)', ln)
    if not m: continue
    a = int(m[1], 16)
    if a >= hi: break
    for r in R:
        if r[0] <= a < r[1]: out[r].append('%x: %s' % (a, m[2].strip()))
for r in R:
    print('---- %x' % r[0]); L = out[r]
    for i in range(0, len(L), 4): print(' | '.join('%-38s' % x for x in L[i:i + 4]))
