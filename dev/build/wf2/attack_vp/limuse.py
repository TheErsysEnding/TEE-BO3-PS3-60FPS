"""who writes the limit of the command memory (1b7e508, copy 2552460) and who calls these places? Only reads the finished executable. limuse.py ELF"""
import sys, struct
E = open(sys.argv[1], 'rb').read(); ph = struct.unpack_from('>Q', E, 32)[0]; n = struct.unpack_from('>H', E, 56)[0]; S = []
for i in range(n):
    t, fl, off, va, pa, fs, ms, al = struct.unpack_from('>IIQQQQQQ', E, ph + 56 * i)
    if t == 1 and fs: S.append((va, off, fs, fl))
def at(a):
    for va, off, fs, fl in S:
        if va <= a < va + fs: return struct.unpack_from('>I', E, off + a - va)[0]
code = [(va, off, fs) for va, off, fs, fl in S if fl & 1]
import numpy as np
W = {}
for va, off, fs in code: W[va] = np.frombuffer(E, '>u4', fs // 4, off).astype(np.int64)
T = {0x1b7e508: 'limit', 0x2552460: 'copy'}; hits = []
for va, w in W.items():
    # lis rX,HI ... op rY,LO(rX) or addi within 40 instructions
    for t in T:
        hi, lo = (t + 0x8000) >> 16, t & 0xffff
        for i in np.nonzero(((w >> 26) == 15) & ((w >> 16 & 31) == 0) & ((w & 0xffff) == hi))[0]:
            r = int(w[i]) >> 21 & 31
            for j in range(i + 1, min(i + 60, len(w))):
                x = int(w[j]); op = x >> 26
                if op in (32, 36, 37, 33, 14, 58, 62) and (x >> 16 & 31) == r and (x & 0xffff) == lo: hits.append((va + 4 * j, x, T[t], {32: 'lwz', 36: 'STW', 37: 'STWU', 33: 'lwzu', 14: 'addi', 58: 'ld', 62: 'STD'}[op]))
                if op in (15, 14, 32) and (x >> 21 & 31) == r: break
for h in sorted(set(hits)): print('%08x: %08x %-5s %s' % h)
def start(a):
    while at(a) is not None:
        x = at(a)
        if x & 0xffff0000 == 0xf8210000 and x & 3 == 1: return a      # stdu r1
        a -= 4
def callers(f):
    R = []
    for va, w in W.items():
        for i in np.nonzero((w >> 26) == 18)[0]:
            x = int(w[i]); d = x & 0x3fffffc; d -= (d & 0x2000000) << 1
            if not x & 2 and va + 4 * int(i) + d == f: R.append((va + 4 * int(i), x & 1))
    return R
seen = {}
for h in sorted(set(hits)):
    if h[3].startswith('ST') or h[3] == 'addi':
        s = start(h[0]); seen.setdefault(s, []).append(h[0])
seen.setdefault(start(0x40fad0), []).append(0x40fad0)
for s, L in seen.items():
    print('function near %x (places %s)' % (s, ' '.join('%x' % x for x in L)))
    lvl = [s, s - 4, s - 8, s - 12]
    for d in range(4):
        up = [(f, c) for f in lvl for c in callers(f)]
        if not up: break
        print('   ' + '  ' * d + 'called at', ' '.join('%x%s' % (c[0], '' if c[1] else '(jump)') for f, c in up[:14])); lvl = [y for f, c in up[:14] for y in (lambda q: [q, q - 4, q - 8, q - 12] if q else [])(start(c[0]))]
