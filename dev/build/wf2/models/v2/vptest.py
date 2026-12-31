"""vptest.py: the filter with the SHORTER VERTEX PROGRAMS of version 20 (attack_vp, exact6): in r20 and fire all program blocks in main memory are replaced by the ones the converter makes, then every drawing job must write exactly the same as before (the filter calculates every program with fixed numbers to find out whether its position is the usual one)"""
import sys, struct, os; A = sys.argv[1:] or ['r20', 'fire']; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/models/v2', '@BO3@/build/wf2/models/v2/lit']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import jobrun as J, litrun as L, numpy as np; V = '@BO3@/build/wf2/attack_vp/'
def recs(p):
    a = np.frombuffer(open(p, 'rb').read(), '<u4'); n = int(a[0]); k = 1; R = {}
    for i in range(n): w = int(a[k + 1]); R[int(a[k])] = a[k + 2:k + 2 + w]; k += 2 + w
    assert k == len(a), (p, k, len(a)); return R
O, N = recs(V + 'v19.bin'), recs(V + 'ship/out6.bin'); assert list(O) == list(N) and all(len(O[a]) == len(N[a]) for a in O); print('programs', len(O), 'changed by the converter', sum(not np.array_equal(O[a], N[a]) for a in O))
bad = tot = 0
for a in A:
    m = J.Mem(a); found = {}
    for ea, w in O.items():
        try: here = m.arr(ea, len(w))
        except KeyError: continue
        if np.array_equal(here, w): found[ea] = 1
    print(a, 'blocks that stand in main memory exactly as in the list', len(found), 'of', len(O), '; of them changed by the converter', sum(not np.array_equal(O[e], N[e]) for e in found))
    f0 = m.u(0xe0be58)
    def new(s, m_, pool):
        for ea in found:
            if not np.array_equal(O[ea], N[ea]): s.M(ea, N[ea].astype('>u4').tobytes())
    for nm, k in (('depth', 29), ('depth', 30), ('sm', 1), ('sm', 8), ('bsp', 0), ('bsp', 7), ('lit', 2), ('lit', 13)):
        run = lambda sw, ex: (L.job(m, k, 'n', sw=sw, extra=ex) if nm == 'lit' else J.job(m, nm, k, 'n', sw=sw, extra=ex))
        x, y, z = run(0x3d, None), run(0x3d, new), run(0, new); same = np.array_equal(x[2], y[2]) and x[3] == y[3]; tot += 1; bad += not same or np.array_equal(y[2], z[2]); print(a, nm, k, 'same lists with the shorter programs' if same else 'DIFFERENT: bytes %d of %d, memory %x / %x' % (int((x[2] != y[2]).sum()) if len(x[2]) == len(y[2]) else -1, len(x[2]), x[3], y[3]), '(lists there: %s)' % (not np.array_equal(y[2], z[2])), '%.3f / %.3f ms' % (x[0][2] / 3.192e6, y[0][2] / 3.192e6))
print('jobs', tot, 'wrong', bad)
