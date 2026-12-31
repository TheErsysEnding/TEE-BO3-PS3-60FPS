"""skycov2.py: pixels that have no depth after the depth pass, and who paints them"""
import sys; sys.argv = ['x']; exec(open('@BO3@/build/wf2/attack_cond/final.py', encoding='utf8').read().split("for rec in ('frame2'")[0])
import numpy as np, os, glob, shutil
for rec in ('frame2', 'frame3'):
    o = 'out/sky'; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
    t = sim(rec, '-two', '-until', '31', '-dump', '11,12,14,15,16,17,18,19,20,22,23,31', '-o', '@BO3_WSL@/build/wf2/attack_cond/' + o)
    print(rec, t[-300:] if not glob.glob(o + '/*') else '')
    for f in sorted(glob.glob(o + '/*960x720_zA.raw')):
        a = np.fromfile(f, '<u4').reshape(720, 960); z = a >> 8; b = f.replace('01260000', '00f80000').replace('_zA', '_cA'); c = np.fromfile(b, np.uint8).reshape(720, 960, 4) if os.path.exists(b) else None
        e = z == 0; print(os.path.basename(f), 'without depth', int(e.sum()), 'smallest depth > 0: %x' % (z[z > 0].min() if (z > 0).any() else 0), 'colour still 0 on all four bytes:', int((c == 0).all(2).sum()) if c is not None else None, 'rows/columns without depth', [np.nonzero(e.any(1))[0][[0, -1]].tolist(), np.nonzero(e.any(0))[0][[0, -1]].tolist()] if e.any() else '')
shutil.rmtree('out/sky', ignore_errors=True)
