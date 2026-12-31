"""tl.py snap variant: time line of the scene with the new r_dpvs_static"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); sys.argv = [sys.argv[0]] + sys.argv[1:]; A = sys.argv[:]; sys.argv = ['x', 'fire']; from dpnew import *; from e1 import *; sys.argv = A
VV = {'new': [portsize(15, 60), dp], 'E': [portsize(15, 60), dp, mk, E()], 'old': [portsize(15, 60)], 'model.3': [portsize(15, 60), dp, lambda S: setattr(S, 'scale', dict(r_sceneents_model=.3))], 'fx.6': [portsize(15, 60), dp, lambda S: setattr(S, 'scale', dict(fx_update_portalled=.6, fx_update_remaining=.6, fx_update=.6, fx_add_mark=.4, fx_elemsetup=.7, r_sceneents_model=.35))], 'fx.6E': [portsize(15, 60), dp, lambda S: setattr(S, 'scale', dict(fx_update_portalled=.6, fx_update_remaining=.6, fx_update=.6, fx_add_mark=.4, fx_elemsetup=.7, r_sceneents_model=.35)), mk, E()]}
if __name__ == '__main__':
    for v in A[2].split(','):
        S = one(A[1], VV[v]); line(A[1] + ' ' + v, S); t0 = S.marks['fx_update']; show(S, t0)
        if len(A) > 3:
            for n, a, x, y in sorted(S.lines, key=lambda q: q[2]):
                if y > t0 - 0.2 * MS and x < S.marks['3e8d08']: print('    %-28s issued %7.3f  %7.3f .. %7.3f  %6.3f' % (n, ((a or 0) - t0) / MS, (x - t0) / MS, (y - t0) / MS, (y - x) / MS))
