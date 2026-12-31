"""profall.py snap [names]: profile of all effect jobs in one run: out/fna_<snap>_<job>.json {function: calls, inclusive, self, waiting}, {site..}, per job line; lowest stack"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/sim'); from sim import *
sn = sys.argv[1]; FX = sys.argv[2].split(',') if len(sys.argv) > 2 else 'fx_update_portalled fx_update_remaining fx_update fx_spawn fx_elemsetup fx_add_mark fx_draw fx_draw_sprite_geo fx_draw_trail_geo'.split()
S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; F = {}; P = {}; J = {}; LG = {}; nest = [0]
m.call(SPUOPT, 4); m.call(SPUOPT, 12, check=False)
def spu(j, prog, size, a):
    n = S.name(j)
    if n not in FX or nest[0]: return real(j, prog, size, a)
    nest[0] = 1; m.call(SPUOPT, 6); m.call(SPUOPT, 1); r = real(j, prog, size, a); m.call(SPUOPT, 2); m.call(SPUOPT, 7); nest[0] = 0; x = struct.unpack('>10Q', m.read(S.spustat, 80)); LG.setdefault(n, []).append(open(D + 'sim/out/spulog.bin', 'rb').read()); m.call(SPUOPT, 8)
    f = F.setdefault(n, {}); s = P.setdefault(n, {})
    for l in open(D + 'sim/out/spufn.txt'):
        p = l.split()
        if p[0] == 'F': q = f.setdefault(int(p[1], 16), [0] * 4); v = [int(z) for z in p[2:6]]
        else: q = s.setdefault((int(p[1], 16), int(p[2], 16)), [0] * 3); v = [int(z) for z in p[3:6]]
        for i in range(len(q)): q[i] += v[i]
    t = m.call(SPUOPT, 12, check=False); J.setdefault(n, []).append((x, t.msg, struct.unpack('>8I', j.b[0x30:0x50]))); return r
S.spu = spu; r = S.picture(); print(r.stop, S.m.where(r)[:60]); S.m.close()
for n in J:
    f = F[n]; T = J[n]; print('%-22s jobs %3d  sum %.3f ms wait %.3f  gets %d puts %d atomics %d  longest %.3f  %s' % (n, len(T), *(sum(x[0][i] for x in T) / k for i, k in ((0, 3.2e6), (2, 3.2e6), (3, 1), (4, 1), (5, 1))), max(x[0][0] for x in T) / 3.2e6, min((x[1] for x in T), key=lambda z: z[:20])[:400]))
    json.dump({'fn': {'%x' % k: v for k, v in f.items()}, 'site': {'%x>%x' % k: v for k, v in P[n].items()}, 'jobs': [(x[0], x[2]) for x in T]}, open(D + 'sim/out/fna_%s_%s.json' % (sn, n), 'w')); open(D + 'sim/out/log_%s_%s.bin' % (sn, n), 'wb').write(b''.join(LG[n]))
