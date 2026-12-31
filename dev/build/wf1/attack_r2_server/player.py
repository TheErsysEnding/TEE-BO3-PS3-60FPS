import sys, struct, os, collections; os.environ['OPENBLAS_NUM_THREADS'] = '1'; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/src']; import ppcrun
def st(m, a): return m.read(a, 64).split(b'\0')[0].decode('latin1')
for snap in ('fire', 'r20c'):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + snap); m.quiet(); m.option('strict', 1); m.thread('server')
    for f, a in (('server', m.call(0x5b8b04, 0).r3 & 0xffffffff), ('client', m.call(0x5b91c8, 0, 0).r3 & 0xffffffff)):
        n = m.read(a + 154, 1)[0]; p = m.r32(a + 8); print(snap, f, '%x' % a, 'bones', m.r32(a + 152) >> 16, [(st(m, m.r32(m.r32(p + 4 * i))), m.read(m.r32(p + 4 * i) + 188, 1)[0], struct.unpack('>h', m.read(p + 4 * n + 2 * i, 2))[0]) for i in range(n)])
    if snap == 'fire':
        W = []
        for a in range(0x12c71f0, 0x13218f8 + 1, 196):
            nm = m.r32(a)
            if nm > 0x30000000 and m.mapped(nm, 64):
                s = st(m, nm)
                if s.startswith(('wpn_', 'attach_', 'c_', 'fxanim')) or 'wpn' in s: W.append((m.read(a + 188, 1)[0], s))
        w = [x for x in W if x[1].startswith('wpn_') and 'world' in x[1]]; print(len(w), 'world weapons, bones', sorted(collections.Counter(x[0] for x in w).items())); c = [x for x in W if x[1].startswith('c_')]; print('figures', sorted(c, reverse=True)[:14], len(c))
        print(sorted(w)[:12])
    # all objects of living figures: bones and number of models
    C = collections.Counter()
    for e in range(1024):
        for k, a in (('s', m.call(0x5b8b04, e).r3 & 0xffffffff), ('c', m.call(0x5b91c8, e, 0).r3 & 0xffffffff)):
            if a and m.r32(a + 152) >> 16 > 50: C[k, m.r32(a + 152) >> 16, m.read(a + 154, 1)[0]] += 1
    print('   figures (side, bones, models): number', sorted(C.items())); m.close()
