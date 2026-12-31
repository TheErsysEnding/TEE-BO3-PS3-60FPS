"""prof.py snap jobname [nr|all] [elf]: profile of the jobs of one kind: functions (calls, inclusive, self, waiting) and call sites; list of transfers in out/log_<name>.bin (64 bytes per record)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/sim'); from sim import *
NEWP = 'new' in sys.argv; sys.argv = [x for x in sys.argv if x != 'new']; sn, name = sys.argv[1], sys.argv[2]; want = sys.argv[3] if len(sys.argv) > 3 else 'all'; S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; st = [0]; tot = [0] * 8; LG = []
m.call(SPUOPT, 4)
if NEWP:
    sys.path.insert(0, D + 'ov'); import cmp; J = cmp.json.load(open(cmp.O + 'live.json')); at = cmp.setup(S, J); real0 = real; real = lambda j, prog, size, a: real0(j, *at.get(S.name(j), (prog, size)), a)
def spu(j, prog, size, a):
    if S.name(j) != name: 
        r = real(j, prog, size, a); return r
    st[0] += 1; k = st[0] - 1
    if want != 'all' and int(want) != k: return real(j, prog, size, a)
    m.call(SPUOPT, 6); m.call(SPUOPT, 1); r = real(j, prog, size, a); m.call(SPUOPT, 2); m.call(SPUOPT, 7); x = struct.unpack('>10Q', m.read(S.spustat, 80)); LG.append(open(D + 'sim/out/spulog.bin', 'rb').read())
    print('job %d item %s | %.3f ms wait %.3f gets %d puts %d atomics %d in %d out %d' % (k, ' '.join('%x' % v for v in struct.unpack('>8I', j.b[0x30:0x50])), x[0] / 3.2e6, x[2] / 3.2e6, *x[3:8]))
    for i in range(8): tot[i] += x[i]
    return r
S.spu = spu
r = S.picture(); print(r.stop, S.m.where(r)[:60]); m.call(SPUOPT, 8); S.m.close(); open(D + 'sim/out/log_%s_%s.bin' % (sn, name + ('_new' if NEWP else '')), 'wb').write(b''.join(LG))
print('sum %.3f ms, wait %.3f, instr %d gets %d puts %d atomics %d' % (tot[0] / 3.2e6, tot[2] / 3.2e6, tot[1], *tot[3:6]))
os.replace(D + 'sim/out/spufn.txt', D + 'sim/out/fn_%s_%s.txt' % (sn, name + ('_new' if NEWP else ''))); os.replace(D + 'sim/out/spuprof.txt', D + 'sim/out/pc_%s_%s.txt' % (sn, name + ('_new' if NEWP else '')))
