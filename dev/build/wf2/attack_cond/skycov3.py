"""skycov3.py: who paints the pixels without depth"""
import sys; sys.argv = ['x']; exec(open('@BO3@/build/wf2/attack_cond/final.py', encoding='utf8').read().split("for rec in ('frame2'")[0])
import numpy as np, os, glob, shutil, re, collections
for rec in ('frame2', 'frame3'):
    o = 'out/sky'; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
    sim(rec, '-two', '-until', '19', '-dump', '19', '-o', '@BO3_WSL@/build/wf2/attack_cond/' + o); a = np.fromfile(glob.glob(o + '/s19_01260000_960x720_zA.raw')[0], '<u4').reshape(720, 960) >> 8; ys, xs = np.nonzero(a == 0); n = len(ys); C = collections.Counter(); r = np.random.default_rng(1); S = st(rec + '_n')
    rows = np.bincount(ys, minlength=720); print(rec, n, 'pixels; per 60 rows', [int(rows[i:i + 60].sum()) for i in range(0, 720, 60)])
    for i in r.choice(n, 14, replace=False):
        t = sim(rec, '-pix', '%d,%d' % (xs[i], ys[i]), '-steps', '12-22'); L = [l for l in t.split('\n') if l.startswith('A step') and 'hidden' not in l and 'z 000000' in l]; m = re.findall(r'step (\d+) draw +(\d+)', '\n'.join(L)); C[tuple(m)] += 1
    print(C.most_common(8))
    for k in {q for m in C for q in m}: k = int(k[0]), int(k[1]); print(k, {q: S[k].get(q) for q in ('tri', 'raster', 'visible', 'written', 'x0', 'y0', 'x1', 'y1', 'fpshape', 'vp')})
shutil.rmtree('out/sky', ignore_errors=True)
