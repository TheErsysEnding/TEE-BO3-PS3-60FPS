import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
for sn in sys.argv[1].split(','):
    S = Sim(sn, order='lazy', skip=['entity_offload_spu']); r = S.picture(); print(sn, S.m.where(r)[:100]); C = collections.OrderedDict()
    for j in S.done:
        if len(j.res) > 1: C.setdefault(S.name(j), []).append(j)
    for k, q in C.items(): print('%-26s %6.3f  %s' % (k, sum(j.res[0] for j in q) / 3.2e6, ' '.join('%.2f' % (j.res[0] / 3.2e6) for j in q)), ' waits ', ' '.join('%.2f' % (j.res[2] / 3.2e6) for j in q)[:80])
    S.m.close()
