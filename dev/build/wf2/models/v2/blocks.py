"""blocks.py rec step..: what the called blocks begin with; do words of draws share 16 bytes with the words of a pixel program?"""
from lists import *
rec = sys.argv[1]; m, R, g = lists(rec); pool = min(L['head'] for L in R)
for st in map(int, sys.argv[2:]):
    L = max(R, key=lambda L: L['steps'].get(st, 0)); A = collections.Counter(); share = 0; fw = collections.Counter(); inpool = 0; q8 = set(); qd = set(); kinds = collections.Counter()
    for s, b in L['spans']:
        W = m.arr(s, b // 4, '>u4'); i = 0
        while i < len(W):
            w = int(W[i])
            if w == 0: i += 1; continue
            if w & 3 == 2: A[(w & 0x1ffffffc) + 0x30000000] += 1; i += 1; continue
            if w & 0xa0030003: i += 1; continue
            n = w >> 18 & 0x7ff; r = w & 0x1ffc; a = s + 4 * i
            if r == 0x8e4: assert a % 16 == 0; q8 |= {a >> 4, (a >> 4) + 1}; kinds[tuple(hex(int(x)) for x in W[i:i + 8:2])] += 1
            if w == 0x41714 and i + 8 < len(W) and W[i + 2] == 0x8181c: e = i + 10 + (int(W[i + 7]) >> 18 & 0x7ff); qd |= set(range(a >> 4, (s + 4 * e + 15) >> 4)); i = e; continue
            i += 1 + n
    for a in A:
        z = m.arr(a, 32, '>u4'); k = 0
        while not z[k]: k += 1
        fw['%08x' % int(z[k]) + ('' if k == 0 else ' after %d zero' % k)] += 1; inpool += pool <= a < pool + 0x400000
    print(rec, 'step', st, 'blocks', len(A), 'in the command memory', inpool, 'first words', dict(fw)); print('   quadwords of programs', len(q8), 'of draws', len(qd), 'shared', len(q8 & qd), 'kinds', dict(kinds))
    for a in list(A)[:400]:
        z = m.arr(a, 64, '>u4'); f = '%08x' % int(z[0])
        if not f.endswith('1e9c'): print('   %x x%d: %s' % (a, A[a], ' '.join('%x' % int(x) for x in z[:24])))
