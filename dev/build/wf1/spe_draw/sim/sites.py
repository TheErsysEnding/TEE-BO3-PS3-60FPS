"""sites.py snap prog [n]: reads by caller of the library function: count, size, distinct addresses, distinct lines, how many are repeats inside the last 16/64 lines (with emptying at atomics)"""
import sys, pickle, collections
sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from dan import sim
D = '@BO3@/build/wf1/spe_draw/'
sn, n = sys.argv[1:3]; top = int(sys.argv[3]) if len(sys.argv) > 3 else 40; L = [x for x in pickle.load(open(D + 'sim/out/dl_%s.pkl' % sn, 'rb')) if x[0] == n]
S = {}; 
for _, nr, R, x in L:
    C = [[] for _ in range(16)]
    for k, sz, ea, pc, lr in R:
        if k in (2, 3): C = [[] for _ in range(16)]; S.setdefault((k, pc, lr), [0, collections.Counter(), set(), set(), 0]); S[k, pc, lr][0] += 1; S[k, pc, lr][2].add(ea); continue
        if k not in (0, 1): continue
        q = S.setdefault((k, pc, lr), [0, collections.Counter(), set(), set(), 0]); q[0] += 1; q[1][sz] += 1; q[2].add((nr, ea)); ok = True
        for a in range(ea >> 7, (ea + sz - 1 >> 7) + 1):
            q[3].add((nr, a)); s = C[a & 15]
            if k == 1:
                if a in s: s.remove(a)
                continue
            if a in s: s.remove(a); s.append(a)
            else:
                ok = False; s.append(a)
                if len(s) > 4: s.pop(0)
        q[4] += ok
K = {0: 'get', 1: 'PUT', 2: 'LOCK', 3: 'UNLOCK'}
for (k, pc, lr), q in sorted(S.items(), key=lambda v: (v[0][0], -v[1][0]))[:top]:
    ea = [e[1] if isinstance(e, tuple) else e for e in q[2]]; print('%-6s in %5x from %5x: %5d x %-34s %4d addresses %4d lines, in 64 lines already %4d   %x..%x' % (K[k], pc, lr - 4, q[0], ' '.join('%d:%d' % v for v in q[1].most_common(4)), len(q[2]), len(q[3]), q[4], min(ea), max(ea)))
