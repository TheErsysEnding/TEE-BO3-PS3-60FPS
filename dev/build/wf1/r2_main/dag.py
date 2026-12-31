"""dag.py first [last] : conflicts between the steps of the scene from 'first' on, both snapshots together. One line per step: which EARLIER steps it depends on (W->R, R->W, W->W), without the stack and the job counters"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from seg import *
JUNK = [(0xe464a0, 0xe464a8), (0xe464d8, 0xe464e0), (0xe46800, 0xe46804), (0xe46840, 0xe46848), (0xe46524, 0xe4652c), (0x10000000, 0x10010000), (0xd0050680, 0xd0050680 + 112)]
def table(junk=JUNK):
    T = {}
    for s in ('r20c', 'fire'):
        S = load('all', s); Q = []
        for n, R, W, sp in S:
            r = rset(R); w = wset(W); lo = min(sp, 0xd0060000) if sp >= 0xd0000000 else 0xd0000000
            w = {x for x in w if not 0xd0000000 <= x < sp + 112 and not any(a <= x < b for a, b in junk)}; r = {x for x in r if not 0xd0000000 >> 4 <= x < sp >> 4}
            Q.append((n, r, w))
        T[s] = Q
    return T
def conflicts(T, k_first):
    out = {}
    for s, Q in T.items():
        i0 = next(i for i, q in enumerate(Q) if q[0] == k_first)
        for j in range(i0, len(Q)):
            n, r, w = Q[j]; w16 = {x >> 4 for x in w}
            for i in range(i0, j):
                n2, r2, w2 = Q[i]; a = {x for x in w2 if x >> 4 in r}; b = {x for x in w if x >> 4 in r2}; c = w & w2
                if a or b or c: out.setdefault((n, n2), {})[s] = (a, b, c)
    return out
if __name__ == '__main__':
    T = table(); first = sys.argv[1]; C = conflicts(T, first); names = []
    for s in T:
        for q in T[s]:
            if q[0] not in names: names.append(q[0])
    i0 = names.index(first); last = sys.argv[2] if len(sys.argv) > 2 else None
    for n in names[i0:]:
        L = [(n2, d) for (m, n2), d in C.items() if m == n]
        print(n, ':', '; '.join('%s %s' % (n2, ','.join(sorted({k for v in d.values() for k, x in zip(('WR', 'RW', 'WW'), v) if x}))) for n2, d in L))
        if last == n: break
