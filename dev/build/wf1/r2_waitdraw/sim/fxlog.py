"""transfers of a portalled job for one effect with ~74 gets"""
import sys, pickle; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
O = pickle.load(open(D + 'sim/fxone.pkl', 'rb')); sn = 'fire'; name = sys.argv[1]; want = int(sys.argv[2])
E = [q for q in O[sn][name] if q[6] == want][0]; print('effect', E)
S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu
def spu(j, prog, size, a):
    if S.name(j) == name:
        x = struct.unpack('>32I', j.b); lo, hi = x[14], x[15]
        if lo <= E[0] < hi:
            b = bytearray(j.b); struct.pack_into('>2I', b, 0x30 + 8, E[0], E[0] + 1); m.write(a, bytes(b)); m.call(SPUOPT, 1); r = real(j, prog, size, a); m.call(SPUOPT, 2)
            A = m.r32(m.r32(0x16f961c) + 0x9c8); h = struct.unpack('>H', m.read(A + 0x30 + 2 * (E[0] & 1023), 2))[0]; f = m.r32(m.r32(0x16f961c) + 0x8e8) + h * 32; print('S %x A %x effect %x elements %x tables' % (m.r32(0x16f961c), A, f, m.r32(m.r32(0x16f961c) + 0x8ec)), ' '.join('%x' % v for v in m.r32(m.r32(0x16f961c) + 0x8e0, 24)))
            print('effect', ' '.join('%08x' % v for v in m.r32(f, 72))); raise SystemExit
    return real(j, prog, size, a)
S.spu = spu
try: S.picture()
except SystemExit: pass
S.m.close()
