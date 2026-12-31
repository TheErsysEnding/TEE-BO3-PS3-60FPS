"""pol2.py snap: two banks: P = the places that read the pool under lock 111, emptied when that lock is taken; M = all others, emptied at every other atomic operation except lock 111 and lock 136"""
import sys, collections; from dma import read, fn; from patch_sites import SITES
PL = {0x12688, 0x12750, 0x12928, 0x1296c, 0x12a5c, 0x12d68, 0x12d80, 0x12d98, 0x12e28, 0x1304c}
def sim(J, NM, NP, allsites=SITES, more=()):
    w = miss = 0; per = []; S = collections.Counter()
    for n, h, L in J:
        M = [0] * NM; P = [0] * NP; pend = 0; w0 = w
        for c, l, ea, k, pc, r0, r1, cy in L:
            r0 &= 0x3ffff
            if c == 0xfff0:
                if pend: w += 1
                pend = 0; continue
            if c == 0x40 and (r0 in allsites or r0 in more):
                B, N = (P, NP) if r0 in PL else (M, NM)
                for x in range(ea >> 7, ((ea + k - 1) >> 7) + 1):
                    if B[x % N] != x: B[x % N] = x; miss += 1; w += 1; S[r0] += 1
                continue
            if c in (0x20, 0x21, 0xb4):
                if c != 0xb4: pend = 1
                else: k = 4
                for x in range(ea >> 7, ((ea + k - 1) >> 7) + 1):
                    if M[x % NM] == x: M[x % NM] = 0
                    if P[x % NP] == x: P[x % NP] = 0
                if c == 0xb4 and fn(pc) == 0x20ba8:
                    if ea >> 7 == 0x2612d80 >> 7: P = [0] * NP
                    elif ea >> 7 != 0x2612e00 >> 7: M = [0] * NM; P = [0] * NP
                elif c == 0xb4 and fn(pc) not in (0x20958, 0x218d8): M = [0] * NM; P = [0] * NP
            elif c == 0x40: pend = 1
        per.append(w - w0)
    return w, miss, per, S
if __name__ == '__main__':
    for s in sys.argv[1:]:
        J = read(s)
        for a, b in ((64, 64), (128, 64), (128, 128), (256, 64), (256, 128), (256, 256), (512, 256)): w, m, per, S = sim(J, a, b); print(s, 'M', a, 'P', b, 'waits', w, 'lines', m, flush=True)
        print('per job', per); print([('%x' % k, v) for k, v in S.most_common(30)])
        # who reads the pool outside the lock?
        hold = None; o = collections.Counter(); pool = collections.Counter()
        for n, h, L in J:
            hold = None
            for c, l, ea, k, pc, r0, r1, cy in L:
                r0 &= 0x3ffff
                if c == 0xb4 and fn(pc) == 0x20ba8: hold = ea >> 7
                elif c == 0x20 and ea >> 7 in (0x2612d80 >> 7, 0x2612e00 >> 7): hold = None
                elif c == 0x40 and r0 in PL and hold != 0x2612d80 >> 7: o['%x' % r0] += 1
                elif c == 0x40 and r0 not in PL and 0xf00000 <= ea < 0xf20000 and r0 != 0x6d48: pool[('%x' % r0, hold is not None, '%x' % (ea >> 8 << 8))] += 1
        print('pool places without the lock', dict(o), '| other places that read f0/f1:', pool.most_common(12))
