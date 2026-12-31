"""skycov.py: which part of the picture does the sky geometry cover, when nothing stands in front of it? (all other draws of the scene left out)"""
import sys; sys.argv = ['x']; exec(open('@BO3@/build/wf2/attack_cond/final.py', encoding='utf8').read().split("for rec in ('frame2'")[0])
import numpy as np, os, glob, shutil
for rec in ('frame2', 'frame3'):
    o = 'out/sky'; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
    t = sim(rec, '-skip', '11:*', '12:*', '13:*', '14:*', '15:*', '16:*', '17:*', '18:*', '19:*', '-nocond', '-until', '22', '-dump', '20,22', '-o', '@BO3_WSL@/build/wf2/attack_cond/' + o, '-statb', '@BO3_WSL@/build/wf2/attack_cond/out/%s_sky' % rec)
    S = st(rec + '_sky')
    for k in sorted(S):
        if k[0] in (20, 21, 22): print(rec, k, {q: S[k].get(q) for q in ('tri', 'raster', 'visible', 'written', 'final', 'x0', 'y0', 'x1', 'y1', 'fpshape')})
    for f in sorted(glob.glob(o + '/*960x720_cB.raw')): a = np.fromfile(f, np.uint8).reshape(720, 960, 4); z = (a == 0).all(2); print(os.path.basename(f), 'pixels never painted (all four bytes 0):', int(z.sum()), 'rows', np.nonzero(z.any(1))[0][[0, -1]].tolist() if z.any() else None)
    for f in sorted(glob.glob(o + '/*960x720_zB.raw')): a = np.fromfile(f, '>u4').reshape(720, 960) if False else np.fromfile(f, '<u4').reshape(720, 960); print(os.path.basename(f), 'depth values', [hex(x) for x in np.unique(a)[:4]], 'of', len(np.unique(a)))
