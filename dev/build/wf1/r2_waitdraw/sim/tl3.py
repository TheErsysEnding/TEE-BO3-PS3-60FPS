"""tl3.py snap variants [lines]: time line of the scene with ALL accepted parts of version 20 (cut 15/60, dpvs, collection on the PPE, dynmodel in front queue, faster r_sceneents_model and fx_update_portalled as factors)
variants: acc[:opt...], accE (with part early); options model=.33 port=.71 draw=.. mark=.. elem=.. rem=.. fxu=.. helper=2.5 marks"""
import sys, os; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); A = sys.argv[:]; from tl2 import *; sys.argv = A
def fxgc(S):
    for a in (0x2cda720, 0x2cf32d0, 0x2cc34d8, 0x2d0b9f0): assert S.m.r32(a) == 0x40f9a04f; S.m.w32(a, 0x35000000)
    C = json.load(open(D + 'gc/live.json')); partlive.O = D + 'sim/out/gc_%d_' % os.getpid(); B, VV, info = partlive.make(C)
    for a, b in B: S.m.write(a, b)
    for a, w in VV['1']: S.m.w32(a, w)
NM = dict(model='r_sceneents_model', port='fx_update_portalled', draw='fx_draw', mark='fx_add_mark', elem='fx_elemsetup', rem='fx_update_remaining', fxu='fx_update', spot='fx_update_spot', skin='r_model_skin', geo='fx_draw_sprite_geo')
def acc(O):
    sc = {NM[k]: float(v) for k, v in dict(dict(model=.33, port=.71), **{k: v for k, v in O.items() if k in NM}).items()}
    return [portsize(15, 60), dp, fxgc, front('r_dpvs_dynmodel'), lambda S: setattr(S, 'scale', sc)]
if __name__ == '__main__':
    for sn in A[1].split(','):
        for v in A[2].split(','):
            n, *o = v.split(':'); O = dict((x.split('=') + ['1'])[:2] for x in o); fs = acc(O) + ([part()] if n == 'accE' else [])
            S = one(sn, fs, helper=float(O.get('helper', 2.5))); line(sn + ' ' + v, S); t0 = S.marks['fx_update']; show(S, t0); print(flush=True)
            if len(A) > 3:
                for n, a, x, y in sorted(S.lines, key=lambda q: q[2]):
                    if y > t0 - 0.2 * MS and x < S.marks['3e8d08'] + 1.5 * MS: print('    %-28s issued %7.3f  %7.3f .. %7.3f  %6.3f' % (n, ((a or 0) - t0) / MS, (x - t0) / MS, (y - t0) / MS, (y - x) / MS))
