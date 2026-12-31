"""state4.py recording: what do the finished lists of the lamps leave behind in the chip, and does any later command see it?
Two states run through the recorded picture: A with the lists, B without them (all four / one).  Behind the lists all commands are the same for both, so a difference only disappears when the register is written again.
At every later draw, clear, report and copy the registers that still differ are noted; constants only when the program of the draw reads them, program words only when it runs through them, corner streams only when they are switched on, texture units only when they are on."""
import os, sys, struct, collections; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path[:0] = ['@BO3@/build/wf2/shadow', '@BO3@/src', '@BO3@/build/wf2/sim']; sys.dont_write_bytecode = True
from sm import M, frame_start, NAMES
def ev(m, start, maxn=9000000):
    """like sm.walk, but also yields the jumps"""
    a = start; ret = []; U = m.u
    for _ in range(maxn):
        w = U(a)
        if w is None: return
        if w & 0xe0000003 == 0x20000000:
            t = m.base + (w & 0x1ffffffc)
            if t == a: return
            yield a, 'j', t; a = t; continue
        if w & 3 == 1: t = m.base + (w & 0xfffffffc); yield a, 'j', t; a = t; continue
        if w & 3 == 2: ret.append(a + 4); a = m.base + (w & 0x1ffffffc); continue
        if w == 0x20000: a = ret.pop(); continue
        c = w >> 18 & 0x7ff
        if not c: a += 4; continue
        d, o = m.loc(a + 4, 4 * c); yield a, w & 0xfffc | (0x10000 if w & 0x40000000 else 0), struct.unpack_from('>%dI' % c, d, o); a += 4 + 4 * c
ACT = {0x1808, 0x1814, 0x1824, 0x1820, 0x1818, 0x1d94, 0x1800, 0x110, 0x1710, 0x1714, 0x1716, 0x1fd8, 0x1fd0, 0x1fd4, 0x100, 0xb80, 0x1efc, 0x1e9c, 0x17c8, 0x181c - 4}
class St:
    def __init__(s): s.r = {}; s.ld = 0; s.c = {}; s.p = {}
    def do(s, me, V):
        if me & 0xffff == 0x1efc:
            for k, v in enumerate(V[1:]): s.c[(V[0] + k // 4, k & 3)] = v
            return [('c', V[0] + k // 4, k & 3) for k in range(len(V) - 1)]
        if me & 0xffff == 0x1e9c: s.ld = 4 * V[0]; return []
        if me & 0xffff == 0xb80:
            o = s.ld
            for k, v in enumerate(V): s.p[o + k] = v
            s.ld += len(V); return [('p', o + k) for k in range(len(V))]
        ks = [('r', (me & 0xffff) if me >> 16 else (me & 0xffff) + 4 * k) for k in range(len(V))]
        for k, v in zip(ks, V): s.r[k[1]] = v
        return [k for k in ks if k[1] not in ACT]
    def get(s, k): return s.r.get(k[1]) if k[0] == 'r' else s.c.get(k[1:]) if k[0] == 'c' else s.p.get(k[1])
def used(s):
    """what the present draw reads: constants, program words"""
    pc = s.r.get(0x1ea0, 0) & 0x1ff; C = set(); P = set(); rel = False
    for i in range(512):
        q = 4 * (pc + i); W = [s.p.get(q + k) for k in range(4)]; P |= {q + k for k in range(4)}
        if None in W: return C, P, rel, False
        src = ((W[1] & 0xff) << 9 | W[2] >> 23, W[2] >> 6 & 0x1ffff, (W[2] & 0x3f) << 11 | W[3] >> 21)
        if any(t & 3 == 3 for t in src):
            if W[3] & 2: rel = True
            else: C.add(W[1] >> 12 & 0x1ff)
        if W[3] & 1: return C, P, rel, True
    return C, P, rel, False
def main(rec, only=None):
    m = M(rec); base = m.h[14]; ng = len(NAMES); best = max(frame_start(m), key=lambda s: sum(1 for x in ev(m, s)))
    # 1 the jump words of the lists
    st = {}; J = []; cur = None
    for a, me, V in ev(m, best):
        if me == 'j':
            if cur and V == cur[0] + 4: J.append((cur[0], cur[1], a, cur[2])); cur = None
            elif not cur and V & 127 == 0 and m.u(V) == 0x20000000 | (V + 128 - 0x30000000): cur = [a, V, None]
            continue
        if not me >> 16 and me <= 0x214 < me + 4 * len(V): st['z'] = V[(0x214 - me) // 4]
        if me & 0xffff == 0x1d94 and cur and 0x17b0000 <= st.get('z', 0) < 0x1bb0000: cur[2] = st['z']
    L = [x for x in J if x[3]]; print('== %s: %d finished lists, lists of the lamps: %s' % (rec, len(J), ' '.join('%x->%x map %x' % (x[0], x[1], x[3]) for x in L)))
    if only is not None: L = L[only:only + 1]
    JW = {x[0]: x for x in L}; A, B = St(), St(); inl = None; seen = 0; D = {}; R = collections.OrderedDict(); step = -1; nd = 0; last = None; hist = []
    acts = collections.Counter(); after = 0
    for a, me, V in ev(m, best):
        if me == 'j':
            if a in JW and V == JW[a][1]: inl = JW[a]
            elif inl and V == inl[0] + 4:
                inl = None; seen += 1
                if seen == len(L):
                    for k in {('r', x) for x in A.r if x not in ACT} | {('c',) + x for x in A.c} | {('p', x) for x in A.p}:
                        if A.get(k) != B.get(k): D[k] = (A.get(k), B.get(k))
                    print('   behind the last list %d registers, %d numbers and %d program words differ' % tuple(sum(k[0] == t for k in D) for t in 'rcp'))
            continue
        q = me & 0xffff
        if q == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base
            if 0 <= k < 8 * ng: step = (k % (2 * ng)) >> 1 if not k & 1 else -1
        K = A.do(me, V)
        if inl:
            if q in ACT and q not in (0x1808, 0x1824, 0xb80, 0x1efc, 0x1e9c, 0x1d94): acts[('%x' % q, '%x' % V[0])] += 1
            continue
        B.do(me, V)
        if seen < len(L): continue
        after += 1
        for k in K: D.pop(k, None)
        if (q == 0x1808 and V[0]) or q in (0x1d94, 0x1800) or me & 0xe000 or q in (0x2300, 0x230c, 0x308, 0x400, 0xc400):
            kind = {0x1808: 'draw', 0x1d94: 'clear', 0x1800: 'report'}.get(q, 'other %x' % q); nd += kind == 'draw'
            if not D: continue
            if kind == 'draw':
                C, P, rel, whole = used(A); en = [i for i in range(16) if A.r.get(0x1740 + 4 * i, 0) >> 4 & 15]; tx = [i for i in range(16) if A.r.get(0x1a0c + 32 * i, 0) >> 31]
                X = [k for k in D if (k[0] == 'r' and not (0x1680 <= k[1] < 0x16c0 and (k[1] - 0x1680) // 4 not in en) and not (0x1a00 <= k[1] < 0x1c00 and (k[1] - 0x1a00) // 32 not in tx)) or (k[0] == 'c' and (k[1] in C or rel and k[1] < 372)) or (k[0] == 'p' and k[1] in P)]
            else: X = [k for k in D if k[0] == 'r']
            for k in X: R.setdefault((kind, k if k[0] != 'c' else ('c', k[1])), []).append((step, a))
    print('   %d commands and %d draws behind the lists; actions in the lists without a register: %s' % (after, nd, dict(acts)))
    Z = collections.defaultdict(list)
    for (kind, k), l in R.items(): Z[(kind, len(l), l[0][0], l[-1][0])].append(k)
    for (kind, n, s0, s1), ks in sorted(Z.items(), key=lambda x: (x[0][0], -x[0][1])): print('   %-7s %5d x with another value, steps %s to %s:' % (kind, n, s0, s1), ' '.join('%s%s' % (k[0], ('%x' % k[1]) if k[0] != 'c' else k[1]) for k in ks[:24]), ' | '.join('%s was %s without %s' % ('%x' % k[1], *['-' if x is None else '%x' % x for x in D[k]]) for k in ks if k in D and k[0] == 'r')[:300])
    print('   left at the end of the picture: %d registers %s, %d numbers, %d program words' % (sum(k[0] == 'r' for k in D), ' '.join('%x' % k[1] for k in D if k[0] == 'r')[:200], sum(k[0] == 'c' for k in D), sum(k[0] == 'p' for k in D)))
if __name__ == '__main__':
    for r in sys.argv[1:] or ('frame2',): main(r)
