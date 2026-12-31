"""evalf.py [file]: table of a console result of pb.py forms: ms of each of the three programs, sorted, difference to the original in ms and cycles, next to the model"""
import sys, json; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; A = sys.argv[1:]; sys.argv = ['x']
import pbsets, cyc; from fx import asm
D = json.load(open(A[0] if A else '@BO3@/build/wf2/post/res/forms.json')); T = {'FX': pbsets.FXS(), 'CC': pbsets.CCS(), 'FZ': pbsets.FZS()}
def model(p, n):
    t = T[p].get(n)
    if t is None: return None
    b = asm(t) if isinstance(t, str) else bytes(t)
    try: return int(cyc.report(b, (1,) if p == 'CC' else ()).split()[0])
    except Exception as e: return str(e)[:20]
R = {'FX': [], 'CC': [], 'FZ': []}; O = D['original']; g = lambda x, p: (x['passes'].get('14') or x['passes'].get('15') or [None])[0] if p == 'FX' else x['passes'].get('12', [None])[0] if p == 'CC' else x['steps']['23']
raw = lambda x, p: [r.get('14', r.get('15')) if p == 'FX' else r.get('12') for r in x['raw']] if p != 'FZ' else [v * 1e6 for v in x['rawsteps'].get('23', [])]
for k, x in D.items():
    if k.startswith('new forms'):
        for p in R: R[p].append((g(x, p), k, raw(x, p)))
        continue
    if k == 'original': [R[p].append((g(x, p), 'ORIGINAL', raw(x, p))) for p in R]; continue
    for n in k.split(' | '):
        p = [q for q in T if n in T[q]][0]; R[p].append((g(x, p), n, raw(x, p)))
for p, L in R.items():
    o = g(O, p); print('== %s original %.4f ms = %.2f cycles per pixel' % (p, o, o / .0576))
    for v, n, r in sorted(L, key=lambda x: x[0]):
        r = [(int(z) & 0xffffffff) / 1e6 for z in r if z is not None]; print('   %.4f ms  %+.4f  %.2f cycles  model %s   spread %.4f..%.4f  %s' % (v, v - o, v / .0576, model(p, n), min(r), max(r), n))
print('step 45 original %.3f' % O['steps']['45'], 'best', min((x['steps']['45'], k) for k, x in D.items()))
print('passes of the original:', {k: round(v[0], 4) for k, v in O['passes'].items()})
