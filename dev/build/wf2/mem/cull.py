"""cull.py scene rounds [now] [stay]: how many pixels does the chip really shade in each step, i.e. how good is its coarse depth cull? (frozen scene, chip's own time stamps and pixel counters)
How: all pixel programs with patched numbers (steps 14 to 36) are replaced by an own program of 1, 65 or 129 dependent MAD (1.01 cycles each, fpbench.txt 'mad32 Kette').
The step gets longer by (shaded pixels) x (cycles) / 24 pipes / clock, so the difference of two lengths gives the number of pixels that are shaded (whole 2x2 blocks), whatever else limits the step.
  normal     the game                        nie       depth function NEVER instead of GEQUAL: only corners, triangles, rasterizer and the cull are left
  p1 / p65 / p129   programs of 1, 65, 129 cycles     p1nie   both
  a1 / a65   the same with depth function ALWAYS: no pixel can be thrown away before the program = number of rasterized pixels (test of the method: the simulator knows this number)
The pixel counter in the time stamps gives the pixels that pass the depth test.  The picture is wrong meanwhile; at the end all words are written back and the program memory is wiped.
cull.py list = offline: old words, programs"""
import sys, re, time, struct
sys.path[:0] = ['@BO3@/build/wf2/mem', '@BO3@/src']
import stepts as S
from fpasm import prog, ins
AT = 0xcdcdc000                                                            # free chip memory (cmdbench.py uses it too): three programs
LEN = {'p1': 0, 'p65': 64, 'p129': 128}; PRG = {}; a = AT
for n, k in LEN.items(): b = prog([ins('MOV', 'R0', (0, 0, 0, 0))] + [ins('MAD', 'R0', 'R0', 'R1', 'R1')] * k); PRG[n] = (a, b.ljust(len(b) + 127 & ~127, b'\0')); a += len(PRG[n][1])
END = a
HI, LO = S.P['patch'] + 0xb24, S.P['patch'] + 0xb2c                        # ilhu / iohl $74: address of the patched pixel program in r_shaderpatch_ps3
def fp(n):
    if n is None: return dict(S.PR)
    v = PRG[n][0] - 0xc0000000 | 1; return {HI: 0x41000000 | (v >> 16) << 7 | 0x4a, LO: 0x60800000 | (v & 0xffff) << 7 | 0x4a}
ZF = [S.P['lit'] + 0x1ff3c, S.P['bsp'] + 0x11f5c, S.P['static'] + 0x1318c]  # entry GEQUAL of the table of depth functions in the three jobs
def zf(v): return {a: v for a in ZF}
V = [('normal', S.ws(fp(None), zf(0x206))), ('nie', S.ws(fp(None), zf(0x200))), ('p1', S.ws(fp('p1'), zf(0x206))), ('p65', S.ws(fp('p65'), zf(0x206))), ('p129', S.ws(fp('p129'), zf(0x206))), ('p1nie', S.ws(fp('p1'), zf(0x200))),
     ('a1', S.ws(fp('p1'), zf(0x207))), ('a65', S.ws(fp('p65'), zf(0x207)))]
RNG = [(8, 2), (12, 8), (31, 1), (36, 1), (45, 1)]; NG = 48
def run(send, f, load, sc, R, now, stay, clock=500, out=print):
    x, y, yaw = S.SC[sc]; K = [k for a, n in RNG for k in range(a, a + n)]; D = {n: [] for n, _ in V}
    a = send(f, 'r32 %x 10; r32 %x 10' % (AT, END - 64), 12, 1); w = re.findall(r'([0-9a-f]{8}):((?: [0-9a-f]{8})+)', a); assert w and all(set(v.split()) == {'00000000'} for _, v in w), 'the program memory is not empty: ' + a
    try:
        if not now:
            import crowd; send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500' % (crowd.total(), x, y, yaw, x, y, yaw), 20, 1.5, 6)
        load(f, list(PRG.values())); a = send(f, 'gpu 1; wait 300', 12, 1); m = re.search(r'base (\d+) reports ([0-9a-f]+)', a); base, rep = int(m[1]), int(m[2], 16); assert base and rep, a
        rd = '; '.join('r32 %x %x' % (rep + 16 * (base + s * 2 * NG + 2 * k), 8 * n) for s in range(4) for k, n in RNG)
        for r in range(R):
            for n, d in (V if r % 2 == 0 else V[::-1]):
                a = send(f, 'mark v; %s; wait 700; %s' % (S.cmd(d), rd), 30, 1, 1.4); W = {int(q[1], 16): [int(z, 16) for z in q[2].split()] for q in re.finditer(r'([0-9a-f]{8}):((?: [0-9a-f]{8})+)', a)}; q = {}
                for s in range(4):
                    for k0, m_ in RNG:
                        w = W.get(rep + 16 * (base + s * 2 * NG + 2 * k0))
                        if not w or len(w) < 8 * m_: continue
                        for z in range(m_):
                            b, e = w[8 * z] << 32 | w[8 * z + 1], w[8 * z + 4] << 32 | w[8 * z + 5]
                            if b and e > b and e - b < 1e9: q.setdefault(k0 + z, []).append(((e - b) / 1e6, w[8 * z + 6] - w[8 * z + 2]))
                D[n].append({k: tuple(sum(c) / len(v) for c in zip(*v)) for k, v in q.items()})
    finally:
        send(f, S.cmd(V[0][1]) + '; wait 400', 12, 1.5); load(f, [(a, bytes(len(b))) for a, b in PRG.values()]); a = send(f, 'gpu 0' + ('' if stay else '; pad 150 0008; wait 900') + '; where', 12, 1.5); out(a.strip()[-110:])
    table(D, K, sc, R, clock, out); return D
def table(D, K, sc, R, clock, out=print):
    me = lambda n, k, i: (lambda v: sum(v) / len(v) if v else float('nan'))([q[k][i] for q in D[n] if k in q]); px = lambda ms, cyc: ms * 1e-3 * clock * 1e6 * 24 / cyc
    out('scene %d, %d rounds, chip at %d MHz: ms per step, then pixels' % (sc, R, clock)); out('  %-17s' % 'step' + ''.join('%8s' % n for n, _ in V) + ' | %9s %9s %9s %9s | %s' % ('passed', 'shaded', '(65-129)', 'raster', 'shaded / passed'))
    for k in K:
        t = {n: me(n, k, 0) for n, _ in V}; vis = me('normal', k, 1); s1, s2, ra = px(t['p65'] - t['p1'], 64 * 1.01), px(t['p129'] - t['p65'], 64 * 1.01), px(t['a65'] - t['a1'], 64 * 1.01)
        out('  %-17s' % S.NAME.get(k, str(k)) + ''.join('%8.3f' % t[n] for n, _ in V) + (' | %9d %9d %9d %9d | %s' % (vis, s1, s2, ra, '%.2f' % (s2 / vis) if vis > 0 else '-') if all(t[n] == t[n] for n in t) else ''))
if __name__ == '__main__':
    A = sys.argv[1:]; sys.stdout.reconfigure(encoding='utf8', errors='replace')
    if not A or A[0] == 'list':
        E = open(S.ELF, 'rb').read(0xe00000)
        for a, v in V[0][1].items(): assert struct.unpack_from('>I', E, a - 0x10000)[0] == v, '%x is %08x, not %08x' % (a, struct.unpack_from('>I', E, a - 0x10000)[0], v)
        for n, d in V: print('%-7s %s' % (n, S.cmd(d)))
        for n, (a, b) in PRG.items(): print(n, '%x' % a, len(b), 'bytes', b[:48].hex(' ', 4))
        sys.exit()
    sys.argv = ['x']
    from remote import send; from ps3 import ftp; import ldfile
    f = ftp(); B = [a for a in A if a not in ('now', 'stay')]
    try: run(send, f, ldfile.load, int(B[0]), int(B[1]) if len(B) > 1 else 3, 'now' in A, 'stay' in A, int(B[2]) if len(B) > 2 else 500, lambda t: print(t, flush=True))
    finally: f.quit()
