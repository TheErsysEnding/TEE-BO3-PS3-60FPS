"""qstat.py file [step]: what the calculated 2x2 blocks of the transparent steps really do (records of my simulator copy, option -q): per draw pixels with alpha 0, alpha so small that nothing changes, blocks 8x8 / 16x16 / 32x32 that are empty as a whole"""
import sys, json, numpy as np, collections
T = np.dtype([('no','<u4'),('x','<u2'),('y','<u2'),('step','u1'),('cov','u1'),('vis','u1'),('chg','u1'),('a','<f4',4),('m','<f4',4)])
def load(fn): return np.fromfile(fn, T)
def table(q, st, stat=None, nmin=0):
    q = q[q['step'] == st]; print('step', st, 'blocks', len(q), 'pixels in blocks', 4 * len(q)); bit = (q['vis'][:, None] >> np.arange(4) & 1) > 0; chg = (q['chg'][:, None] >> np.arange(4) & 1) > 0
    a = q['a']; z = (a <= 0) & bit; s = (a < .5 / 255) & bit; print('visible', bit.sum(), 'changed', chg.sum(), 'alpha <= 0', z.sum(), 'alpha < 0.5/255', s.sum(), 'black (all colours <= 0)', ((q['m'] <= 0) & bit).sum())
    D = {d['draw']: d for d in stat if d['step'] == st} if stat else {}
    R = []
    for n in np.unique(q['no']):
        k = q['no'] == n; r = q[k]; b = bit[k]; dead = ((r['a'] <= 0) | ~b).all(1); small = ((r['a'] < .5/255) | ~b).all(1); nq = len(r)
        o = [n, 4 * nq, int(b.sum()), int(chg[k].sum()), int(z[k].sum()), int(s[k].sum()), 4 * int(dead.sum()), 4 * int(small.sum())]
        for t in (8, 16, 32, 64):
            key = (r['y'] // t).astype(int) * 1000 + r['x'] // t; u, inv = np.unique(key, return_inverse=True); alive = np.zeros(len(u), bool); np.logical_or.at(alive, inv, ~dead); o.append(4 * int((~alive[inv]).sum()))
        R.append(o)
    R.sort(key=lambda o: -o[1]); print('draw  calc   visible changed  a<=0  a<.5/255 | in dead 2x2 blocks: a<=0, a<.5/255 | in squares that are dead as a whole 8, 16, 32, 64')
    T_ = np.zeros(11, int)
    for o in R:
        T_ += np.array(o[1:] ) if len(o) == 12 else np.array(o[1:])
        if o[1] >= nmin: d = D.get(o[0]); print('%4d' % o[0], ' '.join('%7d' % v for v in o[1:]), ('in%3d tx%2d cost %5.2f save32 %5.2f fp %s bl %08x' % (d['fpinst'], d['fptex'], o[1] * d['fpinst'] / 1e6, o[10] * d['fpinst'] / 1e6, d['fp'][:8], d['blend'])) if d else '')
    print(' all', ' '.join('%7d' % v for v in T_))
    if D: print('instructions x pixels (Mio): all %.1f, in dead blocks 2x2 %.1f, 8x8 %.1f, 16 %.1f, 32 %.1f, 64 %.1f' % tuple(sum(o[i] * D[o[0]]['fpinst'] for o in R) / 1e6 for i in (1, 6, 8, 9, 10, 11)))
if __name__ == '__main__':
    A = sys.argv[1:]; J = json.load(open(A[2] + '.json')) if len(A) > 2 else None; S = [dict(zip(J['cols'], d)) for d in J['draws']] if J else None
    if S: 
        for s in S: s['blend'] = int(s['blend'], 16) if isinstance(s['blend'], str) else s['blend']
    q = load(A[0])
    for st in (int(x) for x in A[1].split(',')): table(q, st, S, 1500)
