"""thr2.py [snap ..]: v2 filter: price and benefit of the smallest draw, per list, whole jobs; one line per list and limit: SPE time more than the game's job, triangles away, draws that become empty"""
import sys; A = sys.argv[1:] or ['r20', 'fire']; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/models/v2', '@BO3@/build/wf2/models/v2/lit']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import jobrun as J, litrun as L, struct
for a in A:
    m = J.Mem(a); print('==', a)
    for n, k, M in (('depth', 29, (3, 25, 49, 97, 151, 241)), ('depth', 30, (3,)), ('sm', 1, (3, 97, 241)), ('sm', 8, (3, 97)), ('bsp', 0, (3, 25, 49, 97, 151)), ('bsp', 7, (3, 25, 49, 97, 151)), ('lit', 2, (3, 25, 49, 97, 151, 241)), ('lit', 13, (3,))):
        f = (lambda w, **q: L.job(m, k, w, **q)) if n == 'lit' else (lambda w, **q: J.job(m, n, k, w, **q)); o = f('o')[0][2] / 3.192e6; s = []
        for v in M: X = f('n', head={'h2': v}); t = struct.unpack('>16I', X[4][J.SYM['st']:J.SYM['st'] + 64]); s.append('%d: +%.2f ms, -%d (%d empty)' % (v, X[0][2] / 3.192e6 - o, t[2] - t[3], t[5]))
        print('%-5s %2d %.2f ms |' % (n, k, o), ' | '.join(s))
