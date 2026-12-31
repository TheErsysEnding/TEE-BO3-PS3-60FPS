"""tl2.py snap variants [lines]: time line of the scene with the real part early/ (written into the memory, switch on)
variants: new (dpvs + cut 15/60), part, part:small=1, part:mark (fx_add_mark in the front queue)"""
import sys, os; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); A = sys.argv[:]; sys.argv = ['x', 'fire']; from dpnew import *; sys.argv = A
os.environ['BUILD'] = 'bo3zmt35s'; sys.path.insert(0, '@BO3@/src'); out = sys.stdout; sys.argv = ['x', D + 'early/live.json']; import partlive; sys.argv = A
def part(small=2):
    C = json.load(open(D + 'early/live.json')); C['parts']['early']['defs']['SMALL'] = small; partlive.O = D + 'sim/out/tl_%d_' % os.getpid(); B, VV, info = partlive.make(C)
    def g(S):
        for a, b in B: S.m.write(a, b)
        for a, w in VV['1']: S.m.w32(a, w)
        S.m.w32(0x2c9eac0, 1)
    return g
if __name__ == '__main__':
    for sn in A[1].split(','):
        for v in A[2].split(','):
            n, *o = v.split(':'); fs = [portsize(15, 60), dp]; O = dict((x.split('=') + ['1'])[:2] for x in o)
            if n == 'part': fs.append(part(int(O.get('small', 2))))
            if 'mark' in O: fs.append(front('fx_add_mark'))
            if 'model' in O: fs.append(lambda S: setattr(S, 'scale', dict(r_sceneents_model=float(O['model']))))
            S = one(sn, fs); line(sn + ' ' + v, S); t0 = S.marks['fx_update']; show(S, t0); print(flush=True)
            if len(A) > 3:
                for n, a, x, y in sorted(S.lines, key=lambda q: q[2]):
                    if y > t0 - 0.2 * MS and x < S.marks['3e8d08']: print('    %-28s issued %7.3f  %7.3f .. %7.3f  %6.3f' % (n, ((a or 0) - t0) / MS, (x - t0) / MS, (y - t0) / MS, (y - x) / MS))
