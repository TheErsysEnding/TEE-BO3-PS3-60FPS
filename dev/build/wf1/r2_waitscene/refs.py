"""refs.py addr[-addr] ...: functions that build an address in this range (lis + addi/ori/addic, or a load/store with a constant address).  Index of the original program, made once: refs.pkl"""
import sys, os, pickle, bisect, collections; sys.path.insert(0, '@BO3@/src')
H = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'
def build():
    from elfppc import Elf
    E = Elf('@BO3@/input/EBOOT.elf'); D = collections.defaultdict(list); S = list(E.starts) + [E.end]
    for i in range(len(S) - 1):
        f, e = S[i], S[i + 1]; R = {}
        if f >= E.end: break
        for a in range(f, min(e, E.end), 4):
            w = E.W[(a - E.B) // 4]; op = w >> 26; rt = w >> 21 & 31; ra = w >> 16 & 31; im = w & 0xffff; si = im - 65536 if im & 0x8000 else im
            if op == 15:
                if ra == 0: R[rt] = si << 16 & 0xffffffff
                elif ra in R: R[rt] = R[ra] + (si << 16) & 0xffffffff
                else: R.pop(rt, None)
            elif op in (14, 12, 13):
                if op == 14 and ra == 0: R[rt] = si & 0xffffffff if si < 0 else si
                elif ra in R: v = R[ra] + si & 0xffffffff; R[rt] = v; D[v].append((f, a, 'a'))
                else: R.pop(rt, None)
            elif op == 24:
                if rt in R: v = R[rt] | im; R[ra] = v; (D[v].append((f, a, 'a')) if im else None)
                else: R.pop(ra, None)
            elif 32 <= op <= 55 or op in (58, 62):
                if ra in R and ra: D[R[ra] + (si if op < 56 else si & ~3) & 0xffffffff].append((f, a, 's' if op in (36, 37, 38, 39, 44, 45, 47, 52, 53, 54, 55, 62) else 'l'))
                if op in (32, 34, 40, 42, 58): R.pop(rt, None)
                elif op in (33, 35, 41, 43): R.pop(rt, None); R.pop(ra, None)
            elif op == 18:
                if w & 1: [R.pop(x, None) for x in (0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)]
            elif op in (31, 30, 20, 21, 22, 23, 28, 29, 25, 26, 27):
                x = rt if op == 31 and (w >> 1 & 1023) in (23, 55, 87, 119, 279, 311, 343, 375, 21, 53, 339, 19, 371, 266, 40, 8, 10, 138, 136, 104, 202, 234, 200, 232, 235, 233, 75, 11, 9, 73, 491, 459, 489, 457, 341, 373, 20, 84, 512, 595, 597, 659) else ra
                if op == 31 and (w >> 1 & 1023) in (0, 32, 4, 68, 151, 183, 215, 247, 407, 439, 149, 181, 150, 214, 278, 246, 86, 54, 470, 1014, 854, 598, 662, 661, 725, 727, 759, 663, 695, 467, 144): continue
                R.pop(x, None)
    pickle.dump(sorted((v, x) for v, x in D.items()), open(H + 'refs.pkl', 'wb'))
_I = None
def index():
    global _I
    if _I is None:
        if not os.path.exists(H + 'refs.pkl'): build()
        _I = pickle.load(open(H + 'refs.pkl', 'rb'))
    return _I
def refs(lo, hi):
    I = index(); K = [v for v, x in I] if not hasattr(refs, 'K') else refs.K; refs.K = K; i = bisect.bisect_left(K, lo); o = []
    while i < len(I) and K[i] < hi: o.append(I[i]); i += 1
    return o
if __name__ == '__main__':
    for q in sys.argv[1:]:
        lo, _, hi = q.partition('-'); lo = int(lo, 16); hi = int(hi, 16) if hi else lo + 4; F = collections.defaultdict(set)
        for v, x in refs(lo, hi):
            for f, a, k in x: F[f].add('%x%s' % (v, '' if k == 'a' else k))
        print('== %x-%x: %d functions' % (lo, hi, len(F)))
        for f in sorted(F): print('   %x: %s' % (f, ' '.join(sorted(F[f]))[:150]))
