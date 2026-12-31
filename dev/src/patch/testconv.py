"""Runs the compiled conversion (build/patch/cave.elf) in the small PS3 interpreter over all vertex programs of a memory copy and compares every block with the Python version"""
import sys, struct, json; sys.path[:0] = ['@BO3@/src/patch', '@BO3@/src', '@BO3@/build/agent_main']; sys.stdout.reconfigure(encoding='utf8', errors='replace')
import emu, mkpatch; from vpheap import load, parse; from vpopt import level2, block2, NoMatch, ins; import vpopt
M64 = (1 << 64) - 1
class Cpu(emu.Cpu):
    def __init__(s, cave, at): super().__init__(); s.ov = {at + i: struct.unpack_from('>I', cave, i)[0] for i in range(0, len(cave), 4)}; s.cv = (at, cave)
    def byte(s, a):
        a &= 0xffffffff
        if a in s.m: return s.m[a]
        at, c = s.cv; return c[a - at] if at <= a < at + len(c) else super().byte(a)
def slw(s, pc, left):
    w = s.fetch(pc); d, a, b = w >> 21 & 31, w >> 16 & 31, w >> 11 & 31; n = s.g[b] & 63; x = s.g[d] & 0xffffffff; s.g[a] = 0 if n > 31 else (x << n if left else x >> n) & 0xffffffff
    if w & 1: s.setcr(0, emu.sx(s.g[a], 64), 0)
    return pc + 4
def main(D):
    c, sym = mkpatch.cave(0xdc3700, 0x2c90e40, ['fig']); hooks = {}
    for i in range(0, len(c), 4):
        w, = struct.unpack_from('>I', c, i)
        if w >> 26 == 31 and w >> 1 & 1023 in (24, 536) and i + 0xdc3700 >= sym['.vp_convert'] - 0x400: hooks[0xdc3700 + i] = lambda s, pc=0xdc3700 + i, l=w >> 1 & 1023 == 24: slw(s, pc, l)
    P = load(); R = {}; st = 0x2c90e40; lim = 0x1b7e508; lim2 = 0x2552460; total = [0, 0, 0]
    for ad, q in sorted(P.items()):
        s = Cpu(c, 0xdc3700); s.hook = dict(hooks); s.g[1] = 0x3f000000; nw = len(q[3]) // 4; base = 0x20000000; hdr = struct.pack('>4H', 0x0f00, nw, 0x82, 0x100) + struct.pack('>2H', 16, nw) + b'\xc0\1\x8f\3'
        for i, b in enumerate(hdr + q[3]): s.m[base + i] = b
        vs = 0x21000000; s.wr(vs, 4, 0); s.wr(vs + 4, 4, base); s.wr(vs + 12, 4, nw - 1 << 16 | nw + 4); s.wr(lim, 4, 0x379b00); s.wr(lim2, 4, 0x379b00); [s.wr(st + 4 * i, 4, 0) for i in range(4)]; s.st = []; s.stub = {0x4094f0: None}; s.g[3], s.g[4] = vs + 8, vs
        s.g[14:32] = keep = [0x1000 + i for i in range(18)]; s.run(sym['_start'], 2000000); assert s.g[14:32] == keep and s.g[1] == 0x3f000000; res = [s.rd(st + 4 * i, 4) for i in range(4)]; got = bytes(s.byte(base + 16 + i) for i in range(len(q[3]))); r = res.index(1); total[r] += 1
        bad = [(hex(a), n) for a, n, v in s.st if not (base + 16 <= a and a + n <= base + 16 + len(q[3]) or st <= a < st + 16 or 0x3eff0000 <= a <= 0x3f000020 or r == 2 and a in (lim, lim2))]; assert not bad, bad[:5]
        if any(w[1] >> 22 & 31 == 25 for w in q[0]):
            W, N, O = level2(q[0], q[1]); W[46] = q[0][13]; want = struct.pack('>%dI' % nw, *block2([tuple(x) for x in W], N, q[3])); assert r == 1, ('%x' % ad, res)
            if got != want: k = next(i for i in range(0, len(got), 4) if got[i:i + 4] != want[i:i + 4]); print('%x anders ab Wort %d' % (ad, k // 4), got[k:k + 32].hex(' ', 4), '|', want[k:k + 32].hex(' ', 4)); return
        else: assert r == 0 and got == q[3], ('%x' % ad, res)
        R[r] = max(R.get(r, 0), s.n)
        if r == 1 and total[1] <= 3:                                            # damaged copies must be left alone
            for t in range(40):
                import random; rn = random.Random(t); d2 = bytearray(q[3]); i = 4 * rn.randrange(4, 400); d2[i + rn.randrange(4)] ^= 1 << rn.randrange(8); s2 = Cpu(c, 0xdc3700); s2.hook = dict(hooks); s2.g[1] = 0x3f000000
                for i, b in enumerate(hdr + d2): s2.m[base + i] = b
                s2.wr(vs + 4, 4, base); [s2.wr(st + 4 * i, 4, 0) for i in range(4)]; s2.stub = {0x4094f0: None}; s2.g[3], s2.g[4] = vs + 8, vs; s2.run(sym['_start'], 2000000); g2 = bytes(s2.byte(base + 16 + i) for i in range(len(d2))); r2 = s2.rd(st + 8, 4); assert r2 and g2 == bytes(d2) or s2.rd(st + 4, 4), t
    print('alle', len(P), 'Programme gleich wie in Python: unveraendert %d, umgeschrieben %d, abgelehnt %d; laengste Laufzeit in Befehlen:' % tuple(total), R)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '')
