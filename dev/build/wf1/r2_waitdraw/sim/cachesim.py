"""all jobs of the given kinds: transfers by size and place, and what a small read cache in the local store would save"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
sn = sys.argv[1]; names = sys.argv[2].split(','); S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; LOG = []
def spu(j, prog, size, a):
    n = S.name(j)
    if n in names:
        m.call(SPUOPT, 1); r = real(j, prog, size, a); m.call(SPUOPT, 2); x = struct.unpack('>10Q', m.read(S.spustat, 80)); LOG.append((n, open(D + 'sim/out/spulog.bin', 'rb').read(), x)); return r
    return real(j, prog, size, a)
S.spu = spu; S.picture(); S.m.close(); K = 'get put aget aput start'.split()
import pickle; pickle.dump(LOG, open(D + 'sim/out/logs_%s.pkl' % sn, 'wb'))
print(sn, len(LOG))
