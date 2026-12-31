"""lsof.py snap job address size: where in the local store do the jobs of this name keep this piece of memory? -> (local address, instruction) of the transfers"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
sn, J, A, N = sys.argv[1], sys.argv[2].split(','), int(sys.argv[3], 16), int(sys.argv[4], 16); S = Sim(sn, T35, order='lazy', skip=[]); m = S.m; LOG = D + 'sim/out/spulog.bin'; C = collections.Counter(); run0 = S.run; seen = collections.Counter()
def run(j):
    n = S.name(j)
    if n not in J or seen[n] > 6: return run0(j)
    seen[n] += 1; m.call(SPUOPT, 10, 1); m.call(SPUOPT, 1); ok = run0(j); m.call(SPUOPT, 2); L = open(LOG, 'rb').read()
    for i in range(0, len(L), 16):
        k, sz, ea, pc = struct.unpack_from('<4I', L, i)
        if k in (0, 1) and ea < A + N and ea + sz > A: C[(n, 'put' if k else 'get', '%x' % ea, sz, 'ls %x' % (pc >> 18 << 4), 'pc %x' % (pc & 0x3ffff))] += 1
        if k in (2, 3) and (ea & ~127) < A + N and (ea & ~127) + 128 > A: C[(n, 'atomic %d' % k, '%x' % ea, 'pc %x' % (pc & 0x3ffff))] += 1
    return ok
S.run = run; S.picture()
for k, v in sorted(C.items(), key=str): print(*k, '*%d' % v)
S.m.close()
