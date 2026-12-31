"""prof1.py snap jobname index: where the cycles of one SPE job go (functions = targets of brsl, by address)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
sn, name, idx = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]
S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; cnt = [0]
def spu(j, prog, size, a):
    n = S.name(j)
    if n == name:
        k = cnt[0]; cnt[0] += 1
        if k in idx:
            if k == idx[0]: m.call(SPUOPT, 4)
            r = real(j, prog, size, a)
            if k == idx[-1]: m.call(SPUOPT, 4); print(open(r'\\wsl.localhost\Ubuntu\tmp\r2wd_spuprof.txt').read() if 0 else '', end=''); S.stop = 1
            return r
    return real(j, prog, size, a)
S.spu = spu; r = S.picture()
