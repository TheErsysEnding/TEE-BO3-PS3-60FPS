"""all functions (finished program) that build an address inside the texture streaming data 1c26000..1cad000, with the addresses (rounded), and who calls them"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); sys.argv = ['x']; import callers as C, collections
W = C.w.astype('int64'); base = C.E.B; n = len(W)
def users(lo, hi):
    U = collections.defaultdict(dict); reg = {}
    for i in range(n):
        w = int(W[i]); o = w >> 26; a = base + 4 * i; rd = (w >> 21) & 31; ra = (w >> 16) & 31
        if o == 15 and not ra: reg[rd] = (((w & 0xffff) ^ 0x8000) - 0x8000 << 16, a); continue
        if o == 15 and ra in reg and a - reg[ra][1] < 600: reg[rd] = (reg[ra][0] + (((w & 0xffff) ^ 0x8000) - 0x8000 << 16), a); continue
        imm = ((w & 0xffff) ^ 0x8000) - 0x8000; v = None
        if (o in (12, 13, 14) or 32 <= o <= 55 or o in (58, 62)) and ra in reg and a - reg[ra][1] < 600: v = (reg[ra][0] + (imm if o < 56 else imm & ~3)) & 0xffffffff
        if o == 24 and rd in reg and a - reg[rd][1] < 600: v = (reg[rd][0] + (w & 0xffff)) & 0xffffffff
        if v is not None and lo <= v < hi: U[C.fs(a)].setdefault(v, []).append((a, o))
        if o in (12, 13, 14): 
            if v is not None: reg[rd] = (v, a)
            else: reg.pop(rd, None)
        elif o in (32, 34, 40, 42, 58, 7, 8): reg.pop(rd, None)
        elif o in (24, 25, 21, 20, 30, 31) and v is None: reg.pop(ra if o != 31 else rd, None)
        elif o == 24: reg[ra] = (v, a)
    return U
if __name__ == '__main__':
    U = users(0x1c26000, 0x1cad000); print(len(U))
    for f in sorted(U):
        print('%x: %s | from %s' % (f, ' '.join('%x%s' % (v, 'w' if any(36 <= o <= 39 or 44 <= o <= 45 or 52 <= o <= 55 or o == 62 for a, o in L) else '') for v, L in sorted(U[f].items())[:9]), ' '.join('%x' % x for x in sorted({C.fs(c) for c, l in C.callers(f)})[:12])))
