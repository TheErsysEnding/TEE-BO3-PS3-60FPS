"""what_writes.py snap jobname nr addr: which put of the old program writes this address"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *
sn, JN, want, ad = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4], 16); S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; st = [0]
def spu(j, prog, size, a):
    if S.name(j) != JN: return real(j, prog, size, a)
    st[0] += 1
    if st[0] - 1 != want: return real(j, prog, size, a)
    m.call(SPUOPT, 1); r = real(j, prog, size, a); m.call(SPUOPT, 2); L = open(D + 'sim/out/spulog.bin', 'rb').read()
    for i in range(0, len(L), 32):
        x = struct.unpack_from('<8I', L, i)
        if x[0] in (1, 3) and x[2] <= ad < x[2] + x[1]: print('put %d bytes to %x at %x from %x / %x ls %x' % (x[1], x[2], x[3], x[4], x[7], x[6]), m.read(ad & ~15, 32).hex(' ', 4))
    raise SystemExit
S.spu = spu
try: S.picture()
except SystemExit: pass
S.m.close()
