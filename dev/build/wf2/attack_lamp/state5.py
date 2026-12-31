"""state5.py: the two registers that still differ at later draws (a78 factor of the depth offset, 1ff8 branch bits of the vertex programs): does a draw use them?"""
import state4, sys, collections, struct; from state4 import *
def run(rec):
    m = M(rec); base = m.h[14]; ng = len(NAMES); best = max(frame_start(m), key=lambda s: sum(1 for x in ev(m, s))); A = St(); step = -1; C = collections.Counter(); Q = collections.OrderedDict(); inl = 0; JW = {0x30011328, 0x3001132c, 0x30011330, 0x30011334}; cur = None; before = after = None; n = 0; U = collections.Counter(); lastset = {}
    for a, me, V in ev(m, best):
        if me == 'j':
            if a in JW:
                if before is None: before = {k: A.r.get(k) for k in (0xa78, 0xa7c, 0x1ff8, 0xa60, 0xa64, 0xa68)}
                cur = a
            elif cur and V == cur + 4:
                n += 1; cur = None
                if n == 4: after = {k: A.r.get(k) for k in before}; print(rec, 'before the lists', {'%x' % k: v if v is None else '%x' % v for k, v in before.items()}, 'behind', {'%x' % k: v if v is None else '%x' % v for k, v in after.items()}); lastset = {0xa78: 'lamp', 0x1ff8: 'lamp'}
            continue
        q = me & 0xffff
        if q == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base
            if 0 <= k < 8 * ng: step = (k % (2 * ng)) >> 1 if not k & 1 else -1
        K = A.do(me, V)
        for k in K:
            if k[0] == 'r' and k[1] in lastset and not cur: lastset[k[1]] = 'later'
        if n == 4 and q == 0x1808 and V[0]:
            c, P, rel, whole = used(A); off = A.r.get(0xa68, 0); pc = A.r.get(0x1ea0, 0) & 0x1ff; br = collections.Counter()
            for i in range(512):
                W = [A.p.get(4 * (pc + i) + k, 0) for k in range(4)]; sca = W[1] >> 27 & 31
                if sca in (9, 10, 11, 12, 15, 16): br[sca] += 1          # BRA BRI CAL CLI(RET) BRB CLB
                if W[3] & 1: break
            C[('a78 not set since the lists', lastset[0xa78] == 'lamp', 'offset on', off, 'line', A.r.get(0xa64, 0), 'point', A.r.get(0xa60, 0))] += 1; C[('1ff8 not set since the lists', lastset[0x1ff8] == 'lamp', 'branches in the program', tuple(sorted(br.items())))] += 1
            if lastset[0xa78] == 'lamp' and off: Q.setdefault((step, A.r.get(0xa78), A.r.get(0xa7c)), []).append(a)
    for k, v in sorted(C.items(), key=str): print('  ', v, 'draws', k)
    for k, v in Q.items(): print('   USES a78 OF THE LISTS: step %d, factor %x, bias %x: %d draws, first %x' % (k[0], k[1], k[2], len(v), v[0]))
for r in sys.argv[1:] or ('frame2', 'frame3', 'frame1'): run(r)
