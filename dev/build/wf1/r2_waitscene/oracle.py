"""oracle.py snap: upper limit for hints: at the start of each figure of the own list all lines that the NEXT figure will need (known from the log) are asked for; cost model old / own object / own + private lines / everything"""
import sys, json, collections, numpy as np; from pic import *
s = sys.argv[1]; costs = sys.argv[2] if len(sys.argv) > 2 else 'game'; A = np.load('figlines_%s.npy' % s); J = json.load(open('figlines_%s.json' % s)); F = J['F']; tab = J['tab']; cent = lambda n: tab + 1592 * n
by = collections.defaultdict(list); cnt = collections.Counter(A[:, 0].tolist())
for l, p, w in A.tolist(): by[p].append(l)
STUB, W, D = 0xd84e00, 0x2c9e400, 0x2ca8000
import subprocess
code = [0x3d600000 | (W >> 16) + (W >> 15 & 1), 0x818b0000 | W & 0xffff, 0x800c0000, 0x398c0004, 0x2c000000, 0x4182000c, 0x7c00022c, 0x4bfffff0 - 0 & 0xffffffff, 0x918b0000 | W & 0xffff, 0xf821ff91]
# 0 lis 11 | 1 lwz 12,W(11) | 2 lwz 0,0(12) | 3 addi 12,12,4 | 4 cmpwi 0,0 | 5 beq +12 -> 8 | 6 dcbt 0,0 | 7 b -> 2 | 8 stw 12 | 9 stdu r1,-112(r1) | 10 b e3488
code[7] = 0x48000000 | (2 - 7) * 4 & 0x3fffffc; code.append(0x48000000 | (0xe3488 - (STUB + 40)) & 0x3fffffc)
def run(mode, ahead=1):
    m = pic(s, nuge=1); m.hook(0xe506c, stop=True); r = go(m); m.unhook(0xe506c); m.keep(); R = r.regs.copy(); n = 0
    if mode:
        st = []
        for i in range(1, len(F) + 1):
            L = []
            if i + ahead <= len(F):
                e = F[i + ahead - 1][1]; own = cent(e)
                for l in sorted(set(by[i + ahead])):
                    a = l << 7; o = own - 128 < a < own + 1592
                    if mode == 1 and not o: continue
                    if mode == 2 and not (o or cnt[l] <= 2): continue
                    L.append(a)
            st += L + [0]; n += len(L)
        b = struct.pack('>%dI' % len(st), *st); m.map(D, len(b) + 4096 & ~4095); m.write(D, b); m.map(STUB, 128); m.write(STUB, struct.pack('>%dI' % len(code), *code)); m.w32(W, D); assert m.r32(0xe3484) == 0xf821ff91; m.w32(0xe3484, 0x48000000 | (STUB - 0xe3484) & 0x3fffffc)
    m.costs(costs); m.option('mode', 2); m.option('coldcache'); m.hook(0xe5088, stop=True); r = m.go(R, check=False); p = m.profile(); t = sum(float(x) for x in p.A['c']) / 3192e3; c = p.causes(); m.close(); return t, n, {k: round(v / 3192e3, 3) for k, v in list(c.items())[:9]}
b = None
for mode, name in ((0, 'as today'), (1, 'own object of the next figure'), (2, 'own object + lines of 1 or 2 figures'), (3, 'everything')):
    t, n, c = run(mode); b = b or t; print('%-40s %5d hints  %.3f ms  %+.3f  %s' % (name, n, t, t - b, c))
