"""callstat.py rec step..: which blocks a list calls, how often, which of them are in force at a rigid draw"""
from lists import *
rec = sys.argv[1]; m, R, g = lists(rec)
for st in map(int, sys.argv[2:]):
    L = max(R, key=lambda L: L['steps'].get(st, 0)); fmt = 0; last = None; C = collections.Counter(); U = collections.Counter(); nd = nr = 0; nw = collections.Counter(); cmdn = 0
    for s, b in L['spans']:
        W = m.arr(s, b // 4, '>u4'); i = 0
        while i < len(W):
            w = int(W[i])
            if w == 0: i += 1; nw['zero'] += 1; continue
            if w & 3 == 2: a = w & 0x1ffffffc; C[a] += 1; last = a; i += 1; nw['call'] += 1; continue
            if w & 0xa0030003: i += 1; continue
            n = w >> 18 & 0x7ff; r = w & 0x1ffc; cmdn += 1; nw['%x' % r] += 1 + n
            if r == 0x1740: fmt = int(W[i + 1])
            if r <= 0x1740 < r + 4 * n and not w >> 30: fmt = int(W[i + 1 + (0x1740 - r) // 4])
            if w == 0x41714 and i + 8 < len(W) and W[i + 2] == 0x8181c:
                nd += 1
                if fmt in (0x10845, 0x11042): nr += 1; U[last] += 1
            i += 1 + n
    print(rec, 'step', st, 'draws', nd, 'rigid', nr, 'commands', cmdn, 'calls', sum(C.values()), 'different', len(C), 'different in force at rigid draws', len(U), 'rigid draws per block', U.most_common(8)); print('   words:', nw.most_common(16))
