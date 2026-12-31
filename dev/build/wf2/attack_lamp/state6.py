"""state6.py: as state4/state5, but for EVERY choice of left-out lists: a key (register, number, program word) counts as different as soon as the value before the lists and the last values of the four lists are not all the same.
Real use by a draw: registers of streams and picture units that are on, numbers and program words that the program of the draw reads, a78 / a7c only with the depth offset on, branch bits only with a branch in the program."""
import sys, collections; from state4 import *
def run(rec):
    m = M(rec); base = m.h[14]; ng = len(NAMES); best = max(frame_start(m), key=lambda s: sum(1 for x in ev(m, s))); A = St(); JW = (0x30011328, 0x3001132c, 0x30011330, 0x30011334); cur = None; n = 0; vals = collections.defaultdict(set); wr = set(); D = set(); nd = 0; use = collections.OrderedDict(); step = -1; nz = collections.Counter()
    for a, me, V in ev(m, best):
        if me == 'j':
            if a in JW: cur = a; wr = set()
            elif cur and V == cur + 4:
                cur = None; n += 1
                for k in wr: vals[k].add(A.get(k))
                if n == 4: D = {k for k, v in vals.items() if len(v) > 1}; print('%s: written by the lists %d keys, not the same everywhere: %d registers, %d numbers, %d program words' % ((rec, len(vals)) + tuple(sum(k[0] == t for k in D) for t in 'rcp')))
            continue
        q = me & 0xffff
        if q == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base
            if 0 <= k < 8 * ng: step = (k % (2 * ng)) >> 1 if not k & 1 else -1
        if cur:
            o = {}                                      # values before the first list that writes the key
            r0, c0, p0 = A.r, A.c, A.p; pre = {}
            if me & 0xffff == 0x1efc: ks = [('c', V[0] + k // 4, k & 3) for k in range(len(V) - 1)]
            elif q == 0xb80: ks = [('p', A.ld + k) for k in range(len(V))]
            elif q == 0x1e9c: ks = []
            else: ks = [('r', q if me >> 16 else q + 4 * k) for k in range(len(V))]
            for k in ks:
                if k not in vals: vals[k].add(A.get(k))
            wr |= {k for k in A.do(me, V)}; continue
        K = A.do(me, V)
        if n < 4: continue
        for k in K: D.discard(k)
        if q == 0x1d94 or (q == 0x1808 and V[0]):
            if q == 0x1d94:
                X = {k for k in D if k[0] == 'r' and k[1] in (0x1d8c, 0x1d90, 0x200, 0x204, 0x208, 0x20c, 0x210, 0x214, 0x8c0, 0x8c4, 0x324, 0xa70, 0x220, 0x22c)}
            else:
                nd += 1; C, P, rel, whole = used(A); en = [i for i in range(16) if A.r.get(0x1740 + 4 * i, 0) >> 4 & 15]; tx = [i for i in range(16) if A.r.get(0x1a0c + 32 * i, 0) >> 31]; pc = A.r.get(0x1ea0, 0) & 0x1ff; br = False
                for i in range(512):
                    W = [A.p.get(4 * (pc + i) + k, 0) for k in range(4)]; br |= (W[1] >> 27 & 31) in (9, 10, 11, 12, 15, 16)
                    if W[3] & 1: break
                X = set()
                for k in D:
                    if k[0] == 'c': ok = k[1] in C or (rel and k[1] < 372)
                    elif k[0] == 'p': ok = k[1] in P
                    elif 0x1680 <= k[1] < 0x16c0: ok = (k[1] - 0x1680) // 4 in en
                    elif 0x1a00 <= k[1] < 0x1c00: ok = (k[1] - 0x1a00) // 32 in tx
                    elif k[1] in (0xa78, 0xa7c): ok = A.r.get(0xa68, 0) or A.r.get(0xa64, 0) or A.r.get(0xa60, 0)
                    elif k[1] == 0x1ff8: ok = br
                    else: ok = True
                    if ok: X.add(k)
            for k in X: use.setdefault((k[0], k[1]), []).append((step, a, q))
    print('   %d draws behind the lists; keys of the lists that a later draw or clear uses before they are written again: %d' % (nd, len(use)), [(k[0], '%x' % k[1], len(v), 'first in step', v[0][0], '%x' % v[0][1], '%x' % v[0][2]) for k, v in list(use.items())[:12]])
for r in sys.argv[1:] or ('frame2', 'frame3', 'frame1'): run(r)
