"""Every place that builds or holds an address inside a range: findrefs.py from to [elf]   (lis + addi/ori/load on the same register, followed through straight code; words in the data segments)"""
import sys, struct; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
def refs(f, lo, hi, text=(0x10200, 0xa39a58)):
    B = 0x10000; W = struct.unpack_from('>%dI' % ((text[1] - B) // 4), f, 0); out = []; near = []
    for i in range((text[0] - B) // 4, len(W)):
        w = W[i]
        if w >> 26 != 15 or w >> 16 & 31 or not (lo >> 16) - 1 <= (w & 0xffff) <= (hi >> 16) + 1: continue
        R = {w >> 21 & 31: (w & 0xffff) << 16}; hit = 0
        for k in range(1, 200):
            if i + k >= len(W): break
            x = W[i + k]; op = x >> 26; d = x >> 21 & 31; a = x >> 16 & 31; im = ((x & 0xffff) ^ 0x8000) - 0x8000
            if op in (12, 13, 14, 24) and (a if op != 24 else d) in R:
                v = (R[a] + im) & 0xffffffff if op != 24 else R[d] | x & 0xffff; t = d if op != 24 else a
                if lo <= v < hi: out.append((B + 4 * i, B + 4 * (i + k), v)); hit = 1
                R.pop(t, None); continue
            if 32 <= op <= 58 and a in R and lo <= R[a] + im < hi: out.append((B + 4 * i, B + 4 * (i + k), R[a] + im)); hit = 1
            if op in (14, 15, 32, 33, 34, 35, 40, 41, 42, 43, 58, 7, 8, 12, 13) and d in R: R.pop(d)
            if op in (24, 25, 26, 27, 28, 29, 20, 21, 30) and a in R: R.pop(a)
            if op == 31 and (x >> 1 & 0x3ff) in (266, 10, 40, 8, 136, 235, 11, 75, 9, 73, 491, 459, 23, 55, 87, 119, 279, 311, 343, 375, 21, 53, 341, 373, 339, 371, 19, 104, 138, 202, 234, 200, 232, 489, 457, 233) and d in R: R.pop(d)
            if op == 31 and (x >> 1 & 0x3ff) in (444, 28, 60, 124, 316, 284, 412, 476, 24, 27, 536, 539, 792, 794, 824, 826, 827, 922, 954, 986, 26, 58) and a in R: R.pop(a)
            if not R or x == 0x4e800020 or op == 18 and not x & 1: break
        if not hit: near.append(B + 4 * i)
    D = []
    for i in range(struct.unpack_from('>H', f, 56)[0]):
        t, fl, o, v, p, fs, ms, al = struct.unpack_from('>IIQQQQQQ', f, struct.unpack_from('>Q', f, 32)[0] + 56 * i)
        if t != 1 or not fs: continue
        for k in range(0, fs & ~3, 4):
            x = struct.unpack_from('>I', f, o + k)[0]
            if lo <= x < hi and not (0x10200 <= v + k < 0xa39a58) and not lo <= v + k < hi: D.append((v + k, x))
    return out, D, near
if __name__ == '__main__':
    lo, hi = int(sys.argv[1], 16), int(sys.argv[2], 16); f = open(sys.argv[3] if len(sys.argv) > 3 else '@BO3@/input/EBOOT.elf', 'rb').read(); import collections
    C, D, near = refs(f, lo, hi); G = collections.defaultdict(list)
    for a, b, v in C: G[v].append((a, b))
    for v in sorted(G): print('%x: %s' % (v, '  '.join('%x/%x' % x for x in G[v][:6])))
    print(len(D), 'Datenwoerter', ' '.join('%x=%x' % x for x in D[:40])); print(len(near), 'lis ohne Treffer:', ' '.join('%x' % x for x in near[:60]))
