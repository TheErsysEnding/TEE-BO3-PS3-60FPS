"""coocc.py profile fn thread [parent functions of main ...]: what the main thread does (first call below the given parents) while another thread is inside of fn; also: is that thread really running (at most one more important thread awake)?"""
import sys, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; import prof, numpy as np
k, fn, t = A[0], int(A[1], 16), A[2]; PAR = [int(x, 16) for x in A[3:]] or [0x41d668, 0x16dee0, 0x1e3cf4]; J = json.load(open(prof.D + k + '.prj')); TH = J['threads']; nt = len(TH); R = prof.load(k, nt, 26).astype(np.int64); us = J['frame_ms'] / len(R); i = TH.index(t); m = TH.index('main'); C = collections.defaultdict(lambda: [0, 0]); M = collections.Counter()
hi = [TH.index(x) for x in ('sound', 'draw', 'main', 'server') if x in TH and x != t]
def fs(row): return [prof.fstart(int(x)) for x in row[2:26] if 0x10000 <= x < 0xdd0000]
def phase(row):
    c = fs(row); pc = int(row[0]) & 0x7fffffff; c = [prof.fstart(pc)] + c if 0x10000 <= pc < 0xdd0000 else c
    for p in PAR:
        if p in c: j = max(q for q, x in enumerate(c) if x == p); return '%x > %x' % (p, c[j - 1] if j else p)
    return 'other'
for r in R:
    f = fs(r[4 + 26 * i:30 + 26 * i])
    if fn in f:
        run = sum(int(r[4 + 26 * h]) >> 31 == 0 for h in hi) < 2; sl = int(r[4 + 26 * i]) >> 31; p = phase(r[4 + 26 * m:30 + 26 * m]) + (' (sleeps)' if int(r[4 + 26 * m]) >> 31 else ''); C[p][0 if run and not sl else 1] += 1
tot = [sum(v[q] for v in C.values()) * us for q in (0, 1)]; print('%s in %x: running %.2f ms, waiting for the processor %.2f ms per picture' % (t, fn, *tot))
for p, v in sorted(C.items(), key=lambda x: -sum(x[1]))[:26]: print('  %5.2f ms running, %5.2f waiting   main in %s' % (v[0] * us, v[1] * us, p))
