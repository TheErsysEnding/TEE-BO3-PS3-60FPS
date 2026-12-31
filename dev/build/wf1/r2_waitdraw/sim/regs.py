"""regs.py pkl phase kind(r|w) [name]: which memory does a phase read / write, by region"""
import sys, pickle
SEG, sp = pickle.load(open(sys.argv[1], 'rb')); ph = int(sys.argv[2]); k = 2 if sys.argv[3] == 'r' else 3; want = sys.argv[4] if len(sys.argv) > 4 else None; G = 256; P = {}
for s in SEG:
    if s[0] == ph and (not want or s[1] == want): P.setdefault(s[1], []).extend(s[k])
for n, L in P.items():
    L.sort(); o = []
    for a, b in L:
        if o and a - o[-1][1] <= G: o[-1][1] = max(o[-1][1], b); o[-1][2] += b - a
        else: o.append([a, b, b - a])
    print('==', n, len(o)); print('  ', ' '.join('%x..%x' % (a, b) for a, b, c in o)[:3000])
