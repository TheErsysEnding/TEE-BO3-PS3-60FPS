"""who calls the collection 281d50 in a picture, and which effect jobs are still in the queue at that moment; also every write to the ring's lock / need words by the main processor"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/attack_r2_server/a1'); from sim import *
T36 = '@BO3@/build/patch/zm_t36s.elf'
for sn in sys.argv[1].split(','):
    for order in ('lazy', 'eager'):
        S = Sim(sn, T36 if len(sys.argv) > 2 else T35, order=order, skip=['entity_offload_spu']); m = S.m; FS = m.r32(0x16f961c); A = m.r32(FS + 0x9c8); R = []; ph = ['start']
        def chain(m):
            r1 = m.regs.r[1] & 0xffffffff; o = ['%x' % (m.regs.lr & 0xffffffff)]
            for i in range(6):
                r1 = m.r32(r1 + 4)
                if not r1 or r1 < 0x10000: break
                o.append('%x' % m.r32(r1 + 20))
            return ' < '.join(o)
        def g(m): R.append((ph[0], m.r32(A + 0x18), m.r32(A + 0x1c), m.r32(A + 0x830), m.r32(A + 0x850), dict(collections.Counter(S.name(j) for j in S.jobs if S.name(j).startswith('fx_'))), chain(m))); return 'original'
        m.hook(0x281d50, py=g)
        for a, n in ((0x43e7f0, 'issue fx_update'), (0x43e910, 'issue remaining'), (0x43ea30, 'issue portalled'), (0x41e8cc, 'wait portalled'), (0x41e8e0, 'after fx_post_update')): m.hook(a, py=lambda m, n=n: (ph.__setitem__(0, n), 'original')[1])
        S.clock(); r = S.m.call(0x1e4de4, check=False); print(sn, order, r.stop, 'calls', len(R))
        C = collections.OrderedDict()
        for x in R: C.setdefault((x[0], x[3], x[4], str(x[5]), x[6]), []).append((x[1], x[2]))
        for k, v in C.items(): print('   %4d x phase %-22s lock %x need %x jobs left %s\n          %s  ring %s' % (len(v), k[0], k[1], k[2], k[3], k[4], v[0]))
        S.m.close()
