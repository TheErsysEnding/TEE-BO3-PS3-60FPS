"""transfer list + profile of one job of a kind: logjob.py snap jobname nr"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *
sn, name, want = sys.argv[1], sys.argv[2], int(sys.argv[3]); S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; st = [0]
def spu(j, prog, size, a):
    if S.name(j) == name:
        st[0] += 1
        if st[0] - 1 == want:
            m.call(SPUOPT, 4); m.call(SPUOPT, 1); r = real(j, prog, size, a); m.call(SPUOPT, 2); m.call(SPUOPT, 4); x = struct.unpack('>10Q', m.read(S.spustat, 80)); print('job', name, 'item', ' '.join('%x' % v for v in struct.unpack('>18I', j.b[0x30:0x78]))); print('cycles %d = %.3f ms, instructions %d, wait %d, gets %d puts %d atomics %d in %d out %d' % (x[0], x[0] / 3.2e6, *x[1:8])); raise SystemExit
    return real(j, prog, size, a)
S.spu = spu
try: S.picture()
except SystemExit: pass
S.m.close()
L = open(D + 'sim/out/spulog.bin', 'rb').read(); R8 = [struct.unpack_from('<8I', L, i) for i in range(0, len(L), 32)]; R = [x[:4] for x in R8]; K = 'get put aget aput start'.split(); C = collections.Counter()
for k, sz, ea, pc in R: C[K[k], pc, sz] += 1
print('transfers by place:', len(R)); [print('   %-5s at %5x size %5d  x %d' % (*k, v)) for k, v in sorted(C.items(), key=lambda q: -q[1])[:40]]
if len(sys.argv) > 4: [print('%-5s %6d %08x at %x' % (K[k], sz, ea, pc)) for k, sz, ea, pc in []]; [print('%-5s %6d %08x at %x from %5x %5x  t %8d ls %x' % (K[k], sz, ea, pc, r0, up, t, ls)) for k, sz, ea, pc, r0, t, ls, up in R8[:int(sys.argv[4])]]
