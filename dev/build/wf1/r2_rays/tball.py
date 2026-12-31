"""tball.py snap client|server number seed: every call of .balls in random rays: the exact answer of the original test (function .hs_mask of the part hit, the same decision as the original bit by bit) must be inside of the balls that are touched; how much larger is the list"""
import sys, random, subprocess; A0 = sys.argv[1:]; sys.argv = [sys.argv[0], A0[0], A0[1], '0', A0[3], 'fig']
exec(open('@BO3@/build/wf1/r2_rays/trand.py', encoding='utf8').read().split('stk = lim')[0])
from cap import own
import json; J = json.load(open(NEWELF[:-4] + '.parts.json'))['parts']['attack_fire_hit']['sym']; HS = int(J['.hs_mask'], 16)
N = int(A0[2]); f0 = S['fig:fg_test']; B = S['fig:balls']; code = m.r32(f0, 0x900 // 4); ret = [f0 + 4 * i + 4 for i, w in enumerate(code) if w >> 26 == 18 and w & 1 and f0 + 4 * i + ((w & 0x3fffffc) - (0x4000000 if w & 0x2000000 else 0)) == B]; assert len(ret) == 1, ret
cur = {}; Q = [0, 0, 0, 0, 0, 0]; TMP = 0x7d000000; m.map(TMP, 0x1000); m.keep()
def h0(mm): cur['o'] = mm.regs.r[3] & 0xffffffff; cur['m'] = mm.regs.r[10]; return 'original'
def h1(mm): r = mm.regs.r; cur['a'] = [r[i] & 0xffffffff for i in range(3, 9)]; return 'original'
def h2(mm):
    s, e, sk, l, o, n = cur['a']; out = mm.r32(o, 8 * n); off = [struct.unpack('>8H', mm.read(l + 20 * i, 16)) for i in range(n)]; off = [x >> 5 for v in off for x in v]; k = {off[i] for i in range(8 * n) if not out[i]}; any_ = mm.regs.r[3] & 0xffffffff
    z = mm.call(HS, cur['o'], s, e, TMP); ex = {i for i, x in enumerate(mm.read(TMP, 192)) if x}; ex = ex if z.r3 & 1 and cur['m'] & 2 else set(); lo = {i for i in ex if not radius(cur['o'], i) >= 4.0}; small[0] += len(lo); ex -= lo
    Q[0] += 1; Q[1] += len(ex); Q[2] += len(k); Q[3] += not ex <= k; Q[4] += bool(ex); Q[5] += bool(any_)
    if not ex <= k: print('MISSING', '%x' % cur['o'], ex - k, mm.rf(s, 3), mm.rf(e, 3), [round(radius(cur['o'], i), 3) for i in ex - k])
    assert bool(any_) == bool(k); return 'original'
RAD = {}
def radius(o, b):                                                          # radius squared of the hit location as the original reads it at 6305c8..6305e0 (0 = none): it leaves out everything below 4.0
    if (o, b) not in RAD:
        n = m.read(o + 154, 1)[0]; ms = m.r32(m.r32(o + 8), n) if n > 1 else (m.r32(m.r32(o + 8)),); g = 0; RAD[o, b] = -1.0
        for x in ms:
            nb = m.read(x + 188, 1)[0]
            if b < g + nb: RAD[o, b] = m.rf(m.r32(x + 88) + 44 * (b - g) + 36); break
            g += nb
    return RAD[o, b]
small = [0]
m.hook(f0, py=h0, args=0); m.hook(B, py=h1, args=0); m.hook(ret[0], py=h2, args=0)
for i in range(N): x = one(*ray(), 1); assert x.stop == 'ret', m.where(x); m.reset()
print('%s %s: %d figures tested, %d touched by the exact test, %d by the balls; bones: exact %d, balls %d; exact bones missing: %d; left out because their radius is below 2 (the original leaves them out too): %d' % (snap, side, Q[0], Q[4], Q[5], Q[1], Q[2], Q[3], small[0])); m.close()
