"""runs the whole loading hook as it will run in the game (hook of version 19 out of the built program + our part behind it) in the PS3 interpreter over all programs of the map as the game brings them,
and compares every word with the PC version of the same code"""
import sys, struct; sys.path[:0] = ['@BO3@/build/wf2/vp', '@BO3@/build/wf2/vp/c']; A = sys.argv[1:]; sys.argv = ['x']
from mktab import *; from tppc import Cpu
ELF = '@BO3@/build/%s.elf' % (A[0] if A else 'zmt24stest'); step = int(A[1]) if len(A) > 1 else 1
E = open(ELF, 'rb').read(); n, = struct.unpack_from('>H', E, 56); S = [struct.unpack_from('>2I6Q', E, struct.unpack_from('>Q', E, 32)[0] + 56 * i) for i in range(n)]
def seg(a, k):
    for t, fl, o, v, p, fs, ms, al in S:
        if t == 1 and v <= a and a + k <= v + fs: return E[o + a - v:o + a - v + k]
part = open('@BO3@/build/wf2/vp/part/vpregen.bin', 'rb').read(); AT = 0xd51000; WK = 0x2c98800
sym = {}; r = wsl('/usr/local/ps3dev/ppu/bin/ppu-nm ../part/vpregen.elf'); sym = {l.split()[2]: int(l.split()[0], 16) for l in r.split('\n') if len(l.split()) == 3}
R, P = blocks('fire'); H, _ = blocks('heap'); native(R, 'in5.bin'); FORM, T = next((f, t) for f in ('dual5', 'safe5', 'full5', 'safe') for t in [open(D + 'tab_%s.bin' % f, 'rb').read()] if t in part); print('table in the part:', FORM); open(D + 'tab5.in', 'wb').write(struct.pack('<%dI' % (len(T) // 4), *struct.unpack('>%dI' % (len(T) // 4), T))); wsl('./testq run in5.bin tab5.in out5.bin fig'); o = open(D + 'out5.bin', 'rb').read(); k = 0; W = {}
for a in R: q, nw = struct.unpack_from('<2I', o, k); W[a] = (q >> 16, list(struct.unpack_from('<%dI' % nw, o, k + 8))); k += 8 + 4 * nw
cave = seg(0xdc3700, 0xdce500 - 0xdc3700); code = {0xdc3700 + i: struct.unpack_from('>I', cave, i)[0] for i in range(0, len(cave) // 4 * 4, 4)}; code.update({AT + i: struct.unpack_from('>I', part, i)[0] for i in range(0, len(part), 4)}); st = 0x2c90e40; mx = tot = cnt = 0; C = collections.Counter(); low = 1 << 40; ST = [0] * 6
for j, a in enumerate(H):
    if j % step: continue
    s = Cpu(); s.ov = code; w = H[a]; nw = len(w); B = 0x20000000; vs = 0x21000000
    for i, b in enumerate(cave): s.m[0xdc3700 + i] = b
    for i, b in enumerate(part): s.m[AT + i] = b
    for i, b in enumerate(struct.pack('>4H', 0x0f00, nw, 0x82, 0x100) + struct.pack('>2H', 16, nw) + b'\xc0\1\x8f\3' + struct.pack('>%dI' % nw, *w)): s.m[B + i] = b
    s.wr(vs, 4, 0); s.wr(vs + 4, 4, B); [s.wr(st + 4 * i, 4, 0) for i in range(4)]; [s.wr(WK + 4 * i, 4, ST[i]) for i in range(6)]; lim = (0x1b7e508, 0x2552460); s.st = []; s.stub = {0x4094f0: None}; s.g[1] = 0x3f000000; s.g[3], s.g[4] = vs + 8, vs; s.g[14:32] = keep = [0x1000 + i for i in range(18)]; s.run(sym['vp_hook2'], 5000000)
    assert s.g[14:32] == keep and s.g[1] == 0x3f000000; got = [s.rd(B + 16 + 4 * i, 4) for i in range(nw)]; kd, want = W[a]; ST = [s.rd(WK + 4 * i, 4) for i in range(6)]; assert got == want, '%x' % a; C[kd] += 1
    bad = [(hex(x), m) for x, m, v in s.st if not (B + 16 <= x and x + m <= B + 16 + 4 * nw or st <= x < st + 16 or WK <= x < WK + 24 or 0x3eff0000 <= x <= 0x3f000020)]; assert not bad, bad[:4]; low = min(low, min(x for x, m, v in s.st if x > 0x3e000000)); mx = max(mx, s.n); tot += s.n; cnt += 1
print(cnt, 'programs through the whole hook: every word as on the PC;', dict(C), 'counters in the game', ST, '; longest %d, mean %d, all %d instructions; stack %d bytes' % (mx, tot // cnt, tot, 0x3f000000 - low))
