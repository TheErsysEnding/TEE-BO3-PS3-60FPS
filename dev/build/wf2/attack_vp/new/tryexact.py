import sys, pickle; sys.path[:0] = ['@BO3@/build/wf2/attack_vp/src_vp', '@BO3@/build/wf2/attack_vp/src_vp/c']; sys.argv = ['x']
import regen, superops, sched, sched2; print('from', regen.__file__)
for v in 'SKR':
    for fn in ('dual5', 'exact5'): print(v, fn, len(regen.order(v, fn)), end='  ')
D = '@BO3@/build/wf2/attack_vp/src_vp/'
for v, s, f in (('E', 'K_exact5', 'exact'), ('K', 'K_dual5', 'dual')):
    p = sched.plan(v, sched2.FL[f]); o = pickle.load(open(D + 'sched_%s.pkl' % s, 'rb'))[2]; c, per = sched2.evaluate(p, o); print('\n%s: mean %.2f cycles, registers ok %s, highest R%d, instructions/cycles per program' % (s, c, p.regs(o) is not None, p.maxreg), ' '.join('%d/%d' % (int(x[0]), int(x[1])) for x in per))
