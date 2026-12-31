"""cmp3.py: as cmp2.py, without the empty words; and the placements (c376) in front of draws with bones"""
import collections, struct
from cmp2 import cmds
f = lambda x: struct.unpack('>f', struct.pack('>I', x))[0]
for L in (25, 26, 27, 28):
    A, B = ([c for c in cmds('dep/walk_%s_%d.txt' % (s, L)) if c[0] != 'nop'] for s in ('r20', 'fire')); same = [x[0] for x in A] == [x[0] for x in B]
    print('list', L, len(A), len(B), 'commands without empty words, the same order of methods', same); C = collections.Counter(); ex = {}
    for x, y in zip(A, B):
        if x[0] != y[0]: print('   order differs at %x / %x: %s %s' % (x[1], y[1], x[0], y[0])); break
        if x[2] != y[2]: k = x[0] if x[0] != '1efc' else '1efc c%d' % x[2][1]; C[k] += 1; ex.setdefault(k, []).append((x, y))
    print('   different:', dict(C))
    for k in ('call', '1efc c376', '1efc c392', '1efc c372', '8e4', '1a00', '1740'):
        for x, y in ex.get(k, [])[:3]: print('        %s %x: %s\n           %x: %s' % (k, x[1], ' '.join('%x' % v for v in x[2][:18]), y[1], ' '.join('%x' % v for v in y[2][:18])))
    # calls: which ones, and the last placement in front of a call of bones
    pool = 0x384d6500; last = None; n = 0
    for x in A:
        if x[0] == '1efc' and x[2][1] == 376: last = x
        if x[0] == 'call':
            t = 0x30000000 + (x[2][0] & 0x1ffffffc)
            if 0 <= t - pool < 0x402000: n += 1; print('        bones %x (pool + %x) called at %x, placement before it: %s' % (t, t - pool, x[1], ' '.join('%g' % f(v) for v in last[2][2:14]))) if n < 4 else None
    print('   calls', collections.Counter('%x' % (0x30000000 + (x[2][0] & 0x1ffffffc)) if not 0 <= 0x30000000 + (x[2][0] & 0x1ffffffc) - pool < 0x402000 else 'bones' for x in A if x[0] == 'call'))
