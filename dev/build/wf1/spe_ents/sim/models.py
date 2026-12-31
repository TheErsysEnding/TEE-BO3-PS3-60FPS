"""which scene models do the r_sceneents_model jobs of a snapshot have"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *
sn = sys.argv[1]; S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu
def cs(a):
    if not a: return '-'
    b = m.read(a, 80); return b[:b.index(0)].decode('latin1') if 0 in b else b.decode('latin1')
def spu(j, prog, size, a):
    if S.name(j) == 'r_sceneents_model':
        x = struct.unpack('>32I', j.b)[12:]; print('job', j.nr, ' '.join('%x' % v for v in x[:16])); ents, vis, first, n = x[6], x[7], x[11], x[12]
        for i in range(first, first + n):
            e = m.read(ents + 92 * i, 92); w = struct.unpack('>23I', e); f = struct.unpack('>23f', e); v = m.r8(vis + i) if hasattr(m, 'r8') else m.read(vis + i, 1)[0]
            print('  %3d vis %x model %-50s scale %.2f origin %8.1f %8.1f %8.1f handleptr %x  %s' % (i, v, cs(m.r32(w[1])) if w[1] else '-', f[14] if 0 else f[8], f[15], f[16], f[17], w[19], ' '.join('%x' % q for q in w)))
    r = real(j, prog, size, a)
    if S.name(j) == 'r_sceneents_model': q = struct.unpack('>10Q', m.read(S.spustat, 80)); print('   -> %.3f ms' % (q[0] / 3.2e6))
    return r
S.spu = spu; S.picture(); S.m.close()
