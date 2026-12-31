import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
C = dict(dobj=0x1bcfa14, models=0x1bf461c, brush=0x1c0d220, glass=0x1c18e24, dynent=0x1c23228, dynbrush=0x1c2322c)
for sn in sys.argv[1].split(','):
    for skip in (['entity_offload_spu'], []):
        try:
            S = Sim(sn, T35, order='lazy', skip=skip); m = S.m; cnt = lambda: ' '.join('%s %d' % (k, m.r32(a)) for k, a in C.items()); print(sn, 'skip', skip, 'at the start:', cnt())
            for a, n in ((0x16dee0, '16dee0'), (0x41d668, '41d668'), (0x417d00, '417d00'), (0x3e93ec, '3e93ec'), (0x3e8480, '3e8480')): m.hook(a, py=lambda m, n=n: (print('   at', n, cnt()), 'original')[1])
            r = S.picture(); print('   end', r.stop, cnt()); print('   ', dict(collections.Counter(S.name(j) for j in S.done))); print('    left', dict(collections.Counter(S.name(j) for j in S.jobs)), S.skipped); m.close()
        except Exception as e: print('ERR', str(e)[:600])
