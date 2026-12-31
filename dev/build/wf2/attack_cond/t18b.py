"""t18b.py: (1) every 'li rX,18' of the program whose value goes into a byte (stb) near by; (2) every command of the recordings whose value lies in 6e0000..900000 (register, step, number); (3) commands of the snapshots' command memory with target 18 as a texture or target"""
import sys, struct, collections; sys.path.insert(0, '@BO3@/build/wf2/sim'); import numpy as np, recfile
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); w = lambda a: struct.unpack_from('>I', E, a - 0x10000)[0]
print('li rX,18 and stored as a byte within 40 words:')
for a in range(0x3a0000, 0x460000, 4):
    x = w(a)
    if x >> 26 == 14 and not x >> 16 & 31 and x & 0xffff == 18:
        r = x >> 21 & 31
        for q in range(a + 4, a + 164, 4):
            y = w(q); op = y >> 26
            if op in (38, 36, 44) and y >> 21 & 31 == r: print('  %x li r%d,18 -> %x %s %d(r%d)' % (a, r, q, {38: 'stb', 36: 'stw', 44: 'sth'}[op], (y & 0xffff) - (y & 0x8000) * 2, y >> 16 & 31)); break
            if op in (14, 15, 32, 34, 40, 42) and y >> 21 & 31 == r: break
for name in ('frame1', 'frame2', 'frame3'):
    F = recfile.Rec(name); H = F.H; b, l, o = [r for r in F.reg if r[0] == 0x30000000][0]; W = np.memmap(F.path, dtype='>u4', mode='r', offset=o, shape=(l // 4,)); a = F.start(); base = H[14] + H[15] * 96; ret = []; S = []; n = 0; T = collections.Counter(); R = {}; dr = collections.Counter()
    while n < 4000000:
        n += 1
        if a == H[2]: break
        v0 = int(W[(a - b) >> 2])
        if v0 & 0xe0000003 == 0x20000000 or v0 & 3 == 1: a = b + (v0 & (0x1ffffffc if v0 & 3 != 1 else 0xfffffffc)); continue
        if v0 & 3 == 2: ret.append(a + 4); a = b + (v0 & 0x1ffffffc); continue
        if v0 == 0x20000: a = ret.pop(); continue
        c = v0 >> 18 & 0x7ff; ni = v0 >> 30 & 1; me = v0 & 0xfffc
        for i in range(c):
            x = me if ni else me + 4 * i; v = int(W[(a - b + 4 + 4 * i) >> 2])
            if x == 0x1800:
                q = (v >> 4 & 0xfffff) - base
                if 0 <= q < 96: s = q >> 1; S = (S[:-1] if S and S[-1] == s else S) if q & 1 else S + [s]
            R[x] = v
            if 0x6e0000 <= v < 0x900000 and (x in (0x210, 0x214, 0x218, 0x28c, 0x288, 0x284) or 0x1a00 <= x < 0x1c00 and not x & 0x1f or x >= 0x2000): T['%x' % x, S[-1] if S else -1] += 1
            if x == 0x1808 and v and 0x6e0000 <= R.get(0x210, 0) < 0x900000: dr['draws into it', S[-1] if S else -1] += 1
            if x == 0x1d94 and 0x6e0000 <= R.get(0x210, 0) < 0x900000: dr['clears of it %x' % v, S[-1] if S else -1] += 1
        a += 4 + 4 * c
    print(name, 'commands with an address in the range:', dict(T), dict(dr))
