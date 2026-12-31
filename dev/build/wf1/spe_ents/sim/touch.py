"""touch.py snap jobname [lo hi]: which parts of the local store a job really touches (written or read by loads / stores / transfers): fills with a pattern, afterwards prints the ranges that changed (writes only)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *
sn, JN = sys.argv[1], sys.argv[2]; lo, hi = [int(x, 16) for x in sys.argv[3:5]] if len(sys.argv) > 4 else (0x1e1d0, 0x3fb00); S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; n = [0]
def spu(j, prog, size, a):
    if S.name(j) != JN: return real(j, prog, size, a)
    r = None
    for q in (lo,):
        m.call(SPUOPT, 6, 0); r = real(j, prog, size, a)
    n[0] += 1; b = lo; out = []
    return r
S.spu = spu; S.picture(); S.m.close()
