"""fxbw.py: memory traffic of a step, calculated from the simulator list (written / unchanged pixels per draw) and the state of every draw. Bytes per pixel: colour read + write (blending), depth test, depth copy (R32F), flipbook picture"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem'); A = sys.argv[1:]
from fxmem import run
rec, step = A[0], int(A[1]); f = {'frame2': 'stat_draws.txt', 'frame3': 'stat3_draws.txt', 'frame1': 'stat_frame1_draws.txt'}[rec]
L = open('@BO3@/build/wf2/sim/' + f).read().split('\n'); H = L[0].split(); ix = {k: i for i, k in enumerate(H)}
S = {}
for l in L[1:]:
    p = l.split()
    if len(p) > 30 and int(p[1]) == step: S[int(p[2])] = p
tot = collections.Counter(); R = []
for r in run(rec, [step]):
    p = S.get(r[1])
    if not p: continue
    g = lambda k: float(p[ix[k]]); sh, wr, un, ra = g('shadedq'), g('written'), g('unchanged'), g('raster')
    bl = '%x/%08x/%08x' % (r[5], r[6], r[7]); R.append((sh, r[1], wr, un, g('killed'), bl, r[4], r[16])); tot['shaded'] += sh; tot['written'] += wr; tot['unchanged'] += un; tot['raster'] += ra; tot[bl] += wr; tot[bl + ' unchanged'] += un; tot['alphatest on'] += r[8]; tot['draws'] += 1
print(rec, 'step', step, {k: round(v / 1e6, 3) if v > 1000 else v for k, v in tot.items()})
for q in sorted(R, reverse=True, key=lambda q: q[0])[:12]: print('  draw %d shaded %8d written %8d unchanged %8d killed %d blend %s fp %x' % (q[1], q[0], q[2], q[3], q[4], q[5], q[6])); print('        ', ' | '.join(t for t in q[7]))
w, u, s = tot['written'], tot['unchanged'], tot['shaded']
print('colour read+write %.1f MB (of it for unchanged pixels %.1f), depth copy at least %.1f MB, depth test %.1f MB uncompressed; together %.1f MB = %.2f ms at 14.6 GB/s (%.2f at 20.8)' % (w * 8 / 1e6, u * 8 / 1e6, s * 4 / 1e6, tot['raster'] * 4 / 1e6, (w * 8 + s * 4 + tot['raster'] * 4) / 1e6, (w * 8 + s * 4 + tot['raster'] * 4) / 14.6e6, (w * 8 + s * 4 + tot['raster'] * 4) / 20.8e6))
