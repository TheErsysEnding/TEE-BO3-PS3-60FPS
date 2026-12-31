"""tallgc.py snaps: my parts inside the lead's whole build zm_talls: a picture with the original words of fxgc against the build as it is, all other parts around it"""
import sys, os, time; ARGS = sys.argv[:]; SRC = open('@BO3@/build/wf1/r2_waitdraw/early/test.py').read(); i = SRC.index("if __name__ == '__main__' and WT:"); sys.argv = ['x']; exec(SRC[:i]); sys.argv = ARGS
T35 = '@BO3@/build/patch/zm_talls.elf'; V0 = {'1': []}; OUT = [(0x28ee30, 0x4bff2881), (0x281e08, 0x33deffff)]; SP = (0x2cda720, 0x2cf32d0, 0x2cc34d8, 0x2d0b9f0)
def out(S):
    for a in SP: assert S.m.r32(a) == 0x35000000, hex(a); S.m.w32(a, 0x40f9a04f)
    for a, w in OUT: S.m.w32(a, w)
for sn in ARGS[1].split(','):
    t = time.time(); S1, a, o1, e1 = go(sn, 0, False, 'ret', [], V0, prep=out); S0, a0, o0, e0 = go(sn, 0, False, 'ret', [], V0, prep=out, fill=0xc3); g, _ = compare(S1, a, S0, a0); G0 = [(x & ~3, y + 3 & ~3) for x, y in g if not why(x)]; S0.m.close()
    S2, b, o2, e2 = go(sn, 0, False, 'ret', [], V0)
    print('==', sn, 'ends', e1, '|', e2, 'jobs', len(o1), len(o2), '%.0f s' % (time.time() - t)); d, tot = compare(S1, a, S2, b); C_ = collections.Counter(); rest = []
    for x, y in d:
        w = why(x)
        if w: C_[w] += 1
        elif inside(G0, x, y): C_['dirt of the stack'] += 1
        else: rest.append((x, y))
    print('   bytes compared %d, ranges that differ %d: explained %s, LEFT %d' % (tot, len(d), dict(C_), len(rest)))
    for x, y in rest[:40]: print('     %8x..%8x %5d  %s | %s' % (x, y, y - x, S1.m.read(x & ~3, 16).hex(' ', 4), S2.m.read(x & ~3, 16).hex(' ', 4)))
    S1.m.close(); S2.m.close()
