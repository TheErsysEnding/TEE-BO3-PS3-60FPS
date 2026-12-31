"""all jobs of a picture: kind, queue, number, time on the SPE, who issued them"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/sim'); from sim import *
sn = sys.argv[1]; S = Sim(sn, T35, order='lazy'); r = S.picture(); print(r.stop); T = {}
for j in S.done + S.jobs:
    q = T.setdefault((S.name(j), QN.get(j.q, '%x' % j.q)), [0, 0.0, set(), 0]); q[0] += 1
    if j.res and len(j.res) > 1: q[1] += j.res[0] / 3.2e6
    elif j.res: q[3] += j.res[0]
    q[2].add(j.by if isinstance(j.by, str) else '%x' % j.by)
for (n, q), (c, t, by, i) in T.items(): print('%-30s %-9s %4d  spe %.3f ms  ppe %d instr  by %s' % (n, q, c, t, i, ' '.join(sorted(by))[:120]))
S.m.close()
