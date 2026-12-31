"""what if an SPE program were faster: sensitivity of the end of the scene lists"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from e1 import *
def sc(**k): return lambda S: setattr(S, 'scale', k)
W2 = collections.OrderedDict([('mid', []), ('dpvs .5', [sc(r_dpvs_static=.5)]), ('port .5', [sc(fx_update_portalled=.5)]), ('rem .5', [sc(fx_update_remaining=.5)]), ('model .3', [sc(r_sceneents_model=.3)]), ('dpvs .5 port .5', [sc(r_dpvs_static=.5, fx_update_portalled=.5)]), ('fx all .5', [sc(fx_update_portalled=.5, fx_update_remaining=.5, fx_update=.5, fx_add_mark=.5, fx_elemsetup=.5)]),
 ('fx all .5 model .3', [sc(fx_update_portalled=.5, fx_update_remaining=.5, fx_update=.5, fx_add_mark=.5, fx_elemsetup=.5, r_sceneents_model=.3)]), ('all .5', [sc(fx_update_portalled=.5, fx_update_remaining=.5, fx_update=.5, fx_add_mark=.5, fx_elemsetup=.5, r_sceneents_model=.3, r_dpvs_static=.5)]),
 ('all .5 + E', [sc(fx_update_portalled=.5, fx_update_remaining=.5, fx_update=.5, fx_add_mark=.5, fx_elemsetup=.5, r_sceneents_model=.3, r_dpvs_static=.5), mk, E()])])
if __name__ == '__main__':
    for sn in sys.argv[1].split(','):
        for n in W2:
            S = one(sn, [portsize(15, 60)] + W2[n]); line(sn + ' ' + n, S); t0 = S.marks['fx_update']
            print('     asleep %.3f' % (sum(z for f, k, x, y, z, o, who in S.sl if who == 'main' and x >= t0 and x < S.marks['3e8d08']) / MS), ' '.join('%s %.2f-%.2f(%.2f)' % (k.replace('r_dpvs_', '').replace('19741a0', 'SCENE'), (x - t0) / MS, (y - t0) / MS, z / MS) for f, k, x, y, z, o, who in S.sl if who == 'main' and x >= t0 and x < S.marks['3e8d08'] and y - x > 0.05 * MS), ' portalled ends %.2f dpvs %.2f' % tuple((max(q[3] for q in S.lines if q[0] == z) - t0) / MS for z in ('fx_update_portalled', 'r_dpvs_static')))
