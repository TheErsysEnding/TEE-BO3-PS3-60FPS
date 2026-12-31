"""test.py snaps: whole picture up to the end of 41d668, effects collected by the last SPE job (original) against collected by fx_post_update in front of the sorting (gc.S + four words)"""
import sys, os; ARGS = sys.argv[:]; SRC = open('@BO3@/build/wf1/r2_waitdraw/early/test.py').read(); i = SRC.index("if __name__ == '__main__' and WT:"); sys.argv = ['x']; exec(SRC[:i]); sys.argv = ARGS
C = json.load(open(D + 'gc/live.json')); part()                                                      # part() only for the import of partlive
import partlive; partlive.O = D + 'gc/'; B, V, info = partlive.make(C); V0 = {'1': V['0']}
def spe(S):
    for a in (0x2cda720, 0x2cf32d0, 0x2cc34d8, 0x2d0b9f0): assert S.m.r32(a) == 0x40f9a04f; S.m.w32(a, 0x35000000)
def note(S):
    S.gc = []; S.m.hook(0x281d50, py=lambda m: (S.gc.append((m.regs.lr & 0xffffffff, m.r32(m.r32((m.regs.r[3] & 0xffffffff) + 0x9c8) + 0x18, 2), m.r32(m.r32((m.regs.r[3] & 0xffffffff) + 0x9c8) + 0x850))), 'original')[1])
if WT:
    for sn in ARGS[1].split(','):
        for n, q in (('original', dict(B=[], V=V0)), ('PPE collects', dict(B=B, V=V, prep=spe))): S1, a, o1, e1 = go(sn, 0, False, 'ret', **q); S1.m.close(); watched(S1, n)
    raise SystemExit
for sn in ARGS[1].split(','):
    S1, a, o1, e1 = go(sn, 0, False, 'ret', [], V0, prep=note); S0, a0, o0, e0 = go(sn, 0, False, 'ret', [], V0, fill=0xc3); g, _ = compare(S1, a, S0, a0); G0 = [(x & ~3, y + 3 & ~3) for x, y in g if not why(x)]; S0.m.close()
    S2, b, o2, e2 = go(sn, 0, False, 'ret', B, V, prep=lambda S: (spe(S), note(S)))
    print('==', sn, 'ends', e1, e2, 'jobs', len(o1), len(o2)); print('   PPE calls original', [('%x' % x, q[1] - q[0], n) for x, q, n in S1.gc], '\n   PPE calls new     ', [('%x' % x, q[1] - q[0], n) for x, q, n in S2.gc])
    d, tot = compare(S1, a, S2, b); C_ = collections.Counter(); rest = []
    for x, y in d:
        w = why(x)
        if w: C_[w] += 1
        elif inside(G0, x, y): C_['dirt of the stack'] += 1
        else: rest.append((x, y))
    print('   bytes compared %d, ranges that differ %d: explained %s, LEFT %d' % (tot, len(d), dict(C_), len(rest)))
    for x, y in rest[:60]: print('     %8x..%8x %5d  %s | %s' % (x, y, y - x, S1.m.read(x & ~3, 16).hex(' ', 4), S2.m.read(x & ~3, 16).hex(' ', 4)))
    S1.m.close(); S2.m.close()
