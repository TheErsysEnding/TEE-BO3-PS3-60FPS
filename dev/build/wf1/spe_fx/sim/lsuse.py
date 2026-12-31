"""lsuse.py: which local store behind the image do the fx programs really touch (pattern fill, all jobs of both snapshots)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/sim'); from sim import *
U = {}
for sn in ('fire', 'r20c'):
    S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; N = collections.Counter()
    def spu(j, prog, size, a):
        n = S.name(j)
        if not n.startswith('fx_'): return real(j, prog, size, a)
        m.call(SPUOPT, 9, 1); r = real(j, prog, size, a); m.call(SPUOPT, 9, 0); m.call(SPUOPT, 10); b = open(D + 'sim/out/lsuse.bin', 'rb').read(); N[n] += 1
        q = U.setdefault(n, [size, bytearray(0x40000)]); q[1] = bytearray((int.from_bytes(q[1], 'big') | int.from_bytes(b, 'big')).to_bytes(0x40000, 'big')); return r
    S.spu = spu; r = S.picture(); print(sn, r.stop, dict(N)); m.close()
for n, (size, b) in sorted(U.items()):
    R = []; i = 0x4000 + size
    while i < 0x3fc00:
        j = b.find(1, i)
        if j < 0: break
        k = j
        while True:
            z = b.find(b'\0' * 256, k + 1)
            break
        k = z if z >= 0 else 0x3fc00; R.append((j, k)); i = k + 256
    print(n, 'image end %x' % (0x4000 + size), 'touched:', ' '.join('%x..%x' % r for r in R))
