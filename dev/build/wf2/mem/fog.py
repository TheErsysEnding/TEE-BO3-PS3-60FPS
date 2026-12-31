"""fog.py: how much the fog of a sprite changes when its corners move inwards: constants 436..441 of the recordings, fog at the corners as the vertex program calculates it, worst case over many sprites"""
import sys; sys.argv = ['trim3.py', 'frame3']
from trim3 import *
def fog(C, R):
    """R: n x 3 vectors camera -> corner; -> (colour xyz, w = share of the picture that stays)"""
    c = {i: vec(C, i) for i in range(436, 442)}; d = np.linalg.norm(R, axis=1); q = R[:, 2] * c[437][3]; a = c[437][0]; w = a + q
    small = np.abs(q) < 1e-4; below = q < -a                               # condition codes y, x of the program
    f = 2.0 ** (w * 1.44269); f = np.where(below, 1 + w, f)                   # EX2 only when not below (cond x false)
    f = (f - c[438][0]) / np.where(small, 1, q); f = np.where(small, np.clip(c[438][0], 0, 1), f)
    e = f * c[437][1] * d + c[437][2]; sat = np.clip(2.0 ** e, 0, 1); share = 1 - np.clip(1 - 2.0 ** e, 0, 1)
    dirs = R / d[:, None]; s = np.clip(dirs @ c[439][:3] * c[441][1] + c[441][0], 0, 1)[:, None]; col = s * (c[440] - c[436]) + c[436]
    return col[:, :3], 1 - (1 - 2.0 ** e) * col[:, 3], e
for rec in ('frame1', 'frame2', 'frame3'):
    m, D = draws(rec); C = next(d['C'] for d in D if (d['G'].get(0x1740, 0) & 0xffff) == 0x2842)
    for i in range(436, 442): print(rec, i, ' '.join('%.6g' % x for x in vec(C, i)))
    for dist in (20, 50, 100, 200, 500, 1000, 3000):
        R = np.array([[dist, 0, 0], [0, dist, 0], [dist * .8, 0, -dist * .6]], float); c, w, e = fog(C, R); print('   distance %5d: share of the picture that stays %s  exponent %s  fog colour %s' % (dist, w.round(4), e.round(4), c[0].round(3)))
