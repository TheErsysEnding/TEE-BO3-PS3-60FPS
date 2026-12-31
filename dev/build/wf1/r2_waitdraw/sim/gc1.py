import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from vari import *
def nogc(S):
    for a in (0x2cda720, 0x2cf32d0, 0x2cc34d8): assert S.m.r32(a) == 0x40f9a04f; S.m.w32(a, 0x35000000)
def watch(S):
    def g(m):
        t = S.t; A = m.r32(0x36cfaf80 + 0x9c8); q = m.r32(A + 0x18, 2), m.r32(A + 0x830), m.r32(A + 0x850); print('   PPE gc called from %x at %.3f by %s: ring %x..%x lock %x need %x' % (m.regs.lr & 0xffffffff, t / MS, S.who, *q[0], q[1], q[2])); return 'original'
    S.m.hook(0x281d50, py=g)
V['nogc'] = [nogc]; V['nogc+port15/60'] = [nogc, portsize(15, 60)]; V['port15/60+m4'] = [portsize(15, 60), models(4)]; V['nogc+port15/60+m4'] = [nogc, portsize(15, 60), models(4)]
if __name__ == '__main__':
    for sn in ('fire', 'r20c'):
        for n in ('base', 'nogc', 'port15/60', 'nogc+port15/60', 'port15/60+m4', 'nogc+port15/60+m4'):
            S = one(sn, V[n] + [watch]); line(sn + ' ' + n, S); C = collections.Counter()
            for q in S.lines: C[q[0]] += (q[3] - q[2]) / MS
            print('      SPE ms: ' + ' '.join('%s %.2f' % (k, C[k]) for k in ('fx_update', 'fx_update_remaining', 'fx_update_portalled', 'fx_elemsetup', 'fx_spawn')), ' portalled ends', round((max(q[3] for q in S.lines if q[0] == 'fx_update_portalled') - S.marks['fx_update']) / MS, 3))
