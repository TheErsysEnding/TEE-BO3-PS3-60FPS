"""time of the FX jobs per effect: every job is run once per effect (range of one), memory put back after every run"""
import sys, pickle; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
import numpy as np
NAMES = ('fx_update', 'fx_update_remaining', 'fx_update_portalled'); OUTP = {}
for sn in sys.argv[1].split(','):
    S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; R = {n: [] for n in NAMES}; real = S.spu
    def spu(j, prog, size, a, S=S, R=R, real=real, m=m):
        n = S.name(j)
        if n in NAMES:
            x = struct.unpack('>32I', j.b); lo, hi = x[12 + 2], x[12 + 3]
            if n == NAMES[0] and not R[n]: print(sn, 'args', ' '.join('%x' % v for v in x[12:28]))
            for e in range(lo, hi):
                A = m.r32(m.r32(0x16f961c) + 0x9c8); h = m.r16(A + 0x30 + 2 * (e & 1023)) if hasattr(m, 'r16') else struct.unpack('>H', m.read(A + 0x30 + 2 * (e & 1023), 2))[0]
                f = (m.r32(m.r32(0x16f961c) + 0x8e8) + h * 32) & 0xffffffff; q = m.r32(f + 0xa0, 32)
                m.mark() if hasattr(m, 'mark') else None
                b = bytearray(j.b); struct.pack_into('>2I', b, 0x30 + 8, e, e + 1); m.write(a, bytes(b)); r = real(j, prog, size, a); t = struct.unpack('>10Q', m.read(S.spustat, 80)); R[n].append((e, t[0], t[2], q[13], q[14], q[15], t[3], t[4], t[5], q[0]))
            struct.pack_into('>2I', b, 0x30 + 8, lo, lo); m.write(a, bytes(b))
            r = real(j, prog, size, a); return r
        return real(j, prog, size, a)
    S.spu = spu; r = S.picture(); print(sn, S.m.where(r)[:100]); OUTP[sn] = R; S.m.close()
pickle.dump(OUTP, open(D + 'sim/fxone.pkl', 'wb'))
for sn, R in OUTP.items():
    for n, q in R.items():
        a = np.array([x[:9] for x in q], float)
        if not len(a): continue
        t = a[:, 1] / 3.2e3; el = a[:, 3] + a[:, 4] + a[:, 5]; X = np.c_[np.ones(len(a)), el]; c, *_ = np.linalg.lstsq(X, t, rcond=None); print(sn, n, len(a), 'effects, elements %d' % el.sum(), 'sum us %.0f' % t.sum(), 'max %.0f' % t.max(), 'fit us: %.2f per effect + %.2f per element' % tuple(c), 'rest %.1f' % (t - X @ c).std(), 'effects without elements: mean %.2f' % (t[el == 0].mean() if (el == 0).any() else 0))
