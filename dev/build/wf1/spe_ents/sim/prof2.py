"""prof2.py snap jobname image.bin|old elf|- nr [n]: profile of one job by function (old names from the listing, new from the elf) and its transfers by caller"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *; import subprocess, bisect, os
def main(sn, name, img, elf, want, top=30, showlog=0):
    S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; m.map(0x41200000, 0x100000); st = [0]; X = []
    if img != 'old': b = open(img, 'rb').read(); m.write(0x41200000, b)
    def spu(j, prog, size, a):
        if S.name(j) != name: return real(j, prog, size, a)
        st[0] += 1
        if st[0] - 1 == want:
            if os.environ.get('AGAIN'):
                y = struct.unpack('>32I', j.b)[12:]
                for i in range(y[11], y[11] + y[12]): m.w32(y[6] + 92 * i + 76, 0x41280000 + 2 * i) if m.r32(y[6] + 92 * i + 76) in (0xe0ca0c, 0xe0ba10) else 0
            print("again", os.environ.get("AGAIN"), [hex(m.r32(1 * 0x1bf4620 + 92 * i + 76)) for i in range(10)])
            for _ in range(int(os.environ.get('AGAIN', 0))): (real(j, 0x41200000, len(b), a) if img != 'old' else real(j, prog, size, a)); m.w32(S.spustat, *[0] * 20)
            m.call(SPUOPT, 4); m.call(SPUOPT, 1)
        r = real(j, 0x41200000, len(b), a) if img != 'old' else real(j, prog, size, a)
        if st[0] - 1 == want: m.call(SPUOPT, 2); m.call(SPUOPT, 4); X.extend(struct.unpack('>10Q', m.read(S.spustat, 80))); raise SystemExit
        return r
    S.spu = spu
    try: S.picture()
    except SystemExit: pass
    S.m.close(); x = X; print('cycles %d = %.3f ms, instr %d, wait %.3f ms, gets %d puts %d atomics %d in %d out %d' % (x[0], x[0] / 3.2e6, x[1], x[2] / 3.2e6, *x[3:8]))
    F = {0x4000: 'start'}
    for l in open(__import__('os').path.exists('@BO3@/build/wf1/spe_ents/spe/%s.s' % name) and '@BO3@/build/wf1/spe_ents/spe/%s.s' % name or '@BO3@/build/wf1/r2_waitdraw/spe/%s.s' % name):
        q = re.search(r'brsl\s+\S+?,0x([0-9a-f]+)', l)
        if q: F[int(q[1], 16)] = q[1]
    if elf != '-':
        for l in subprocess.run(['@SDK@/cell/host-win32/spu/bin/spu-lv2-nm.exe', elf], capture_output=True, text=True).stdout.splitlines():
            q = l.split()
            if len(q) == 3 and q[1] in 'tT' and int(q[0], 16) >= 0x4000: F[int(q[0], 16)] = q[2]
    f = sorted(F); own = lambda a: F[f[bisect.bisect_right(f, a) - 1]] if 0x4000 <= a < 0x3f000 else '%x' % a
    P = [l.split() for l in open(D + 'sim/out/spuprof.txt')]; G = {}; tot = sum(int(q[2]) for q in P)
    for a, n, c in P:
        a = int(a, 16); q = G.setdefault(own(a), [0, 0, 0]); q[0] += int(c); q[1] += int(n); q[2] = max(q[2], int(n) if a in F else 0)
    print('computing %.3f ms' % (tot / 3.2e6))
    for k, q in sorted(G.items(), key=lambda q: -q[1][0])[:top]: print('   %-14s %7.1f us %5.1f %%  instr %7d  calls %5d' % (k, q[0] / 3200, 100 * q[0] / tot, q[1], q[2]))
    L = open(D + 'sim/out/spulog.bin', 'rb').read(); R = [struct.unpack_from('<8I', L, i) for i in range(0, len(L), 32)]; K = 'get put aget aput start'.split(); C = collections.Counter()
    for k, sz, ea, pc, r0, t, ls, up in R: C[K[k], sz, own(pc), own(r0), '%x' % r0, own(up)] += 1
    print('transfers', len(R)); [print('   %5d x %-5s %5d bytes in %-10s from %-10s %5s < %s' % (v, *k)) for k, v in sorted(C.items(), key=lambda q: -q[1])[:top]]
    if showlog:
        for k, sz, ea, pc, r0, t, ls, up in R[:showlog]: print('%-5s %6d %08x at %-10s from %-10s %5x < %-10s t %8d ls %x' % (K[k], sz, ea, own(pc), own(r0), r0, own(up), t, ls))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), *[int(x) for x in sys.argv[6:]])
