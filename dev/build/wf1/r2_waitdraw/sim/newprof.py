"""newprof.py snap jobname image.bin elf nr [n]: profile of the new program for one job, by function and block"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *; import subprocess, bisect
sn, name, img, elf, want = sys.argv[1:6]; want = [int(x) for x in want.split(',')]; S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; m.map(0x41200000, 0x100000); b = open(img, 'rb').read(); m.write(0x41200000, b); st = [0]
def spu(j, prog, size, a):
    if S.name(j) != name: return real(j, prog, size, a)
    st[0] += 1
    if st[0] - 1 == want[0]: m.call(SPUOPT, 4)
    r = real(j, 0x41200000, len(b), a); x = struct.unpack('>10Q', m.read(S.spustat, 80))
    if st[0] - 1 == want[-1]: m.call(SPUOPT, 4); print('cycles %.3f ms, instr %d, wait %.3f ms, gets %d puts %d atomics %d' % (x[0] / 3.2e6, x[1], x[2] / 3.2e6, *x[3:6])); raise SystemExit
    return r
S.spu = spu
try: S.picture()
except SystemExit: pass
S.m.close(); P = [l.split() for l in open(D + 'sim/out/spuprof.txt')]; T = {}; F = {}; B = set()
for l in subprocess.run(['@SDK@/cell/host-win32/spu/bin/spu-lv2-objdump.exe', '-d', elf], capture_output=True, text=True).stdout.splitlines():
    q = re.match(r'^([0-9a-f]{8}) <(.*)>:', l)
    if q: F[int(q[1], 16)] = q[2]; B.add(int(q[1], 16)); continue
    q = re.match(r'^\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t?(.*)', l)
    if q:
        a = int(q[1], 16); T[a] = q[2]
        if q[2].startswith(('br', 'bi')):
            B.add(a + 4); z = re.search(r'\t(?:\$\d+,)?([0-9a-f]+)(?: <|$)', q[2]); 
            if z and not q[2].startswith('bi'): B.add(int(z[1], 16))
f = sorted(F); B = sorted(B); C = {}; G = {}; tot = sum(int(x[2]) for x in P)
for a, n, c in P:
    a = int(a, 16); n = int(n); c = int(c); k = F[f[bisect.bisect_right(f, a) - 1]] if a >= f[0] and a in T else 'old'; q = G.setdefault(k, [0, 0]); q[0] += c; q[1] += n
    if a in T: z = B[bisect.bisect_right(B, a) - 1]; q = C.setdefault(z, [0, 0, 0]); q[0] += c; q[1] = max(q[1], n); q[2] += 1
print('computing %.3f ms' % (tot / 3.2e6)); [print('   %-12s %8.1f us  %8d instr' % (k, q[0] / 3200, q[1])) for k, q in sorted(G.items(), key=lambda x: -x[1][0])]
for z, q in sorted(C.items(), key=lambda x: -x[1][0])[:int(sys.argv[6]) if len(sys.argv) > 6 else 25]: print('%6x %-10s %7.1f us %5.1f %%  runs %6d  instr %4d  cycles/run %.1f' % (z, F[f[bisect.bisect_right(f, z) - 1]], q[0] / 3200, 100 * q[0] / tot, q[1], q[2], q[0] / q[1]))
