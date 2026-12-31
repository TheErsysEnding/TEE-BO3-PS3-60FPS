"""spuconst.py prog: constants that an SPE program builds with ilhu+iohl / ila (main memory addresses, jump tables) and the places"""
import sys, collections; from sl import load
T = load(sys.argv[1]); A = sorted(T); hi = {}; out = collections.defaultdict(list)
for a in A:
    op, arg = T[a][:2]; x = arg.split(',')
    if op == 'ilhu': hi[x[0]] = (int(x[1], 0) & 0xffff, a)
    elif op == 'iohl':
        if x[0] in hi: out[hi[x[0]][0] << 16 | int(x[1], 0) & 0xffff].append(a)
    elif op == 'ila':
        v = int(x[1], 0)
        if v >= 0x40000 or v < 0x4000: out[v].append(a)
    if op not in ('ilhu', 'iohl') and x[0] in hi and op[:2] != 'st': hi.pop(x[0], 0)
for v, a in sorted(out.items()): print('%08x' % v, len(a), ' '.join('%x' % y for y in a[:8]))
