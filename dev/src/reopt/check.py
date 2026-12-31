"""check.py: proof that the new code of a function does the same as the old one. Written apart from the rewriter: own decoder, own arithmetic with unknown values; from the rewriter it takes only
the table "old block begins at a, new one at b", and that is only a proposal: if it is wrong the proof fails.

    C = Checker(G, L)                       G = cfg.CFG of the old program, L = needs.Live(G)
    C.function(entry, blocks, new, at)      new = {address: word}, at = {old block start: new address} -> None or raises Wrong

What is proven, block by block: if the two programs come to the begin of block B with
    - the same value in every register that the new code still reads from there on (found with the masks of the decoder here), r1 included,
    - the same bytes in every place of the private stack memory that the new code still reads,
then they
    - do the same loads, stores and special instructions (sync, lwarx, dcbz ..) on memory others can see, in the same order, with the same addresses and values. One exception: a load that must bring
      what this function itself has stored just before may be left out,
    - come to the same call, jump or return with the same condition; at a call every register the called function reads is the same, at a return every register the caller may use,
    - and this holds again at the begin of the next block.
From the entry on it therefore holds everywhere.

Values are sums  c + k1*x1 + k2*x2 ..  modulo 2^64 of unknowns x, the low 32 bits have their own sum modulo 2^32. Two values are equal when their sums are equal. Two addresses are also accepted as equal when
their low 32 bits are equal and the new one cannot lie outside -8000 .. 10000ffff (hex): the old one is an address that exists (10000 .. ffff7fff), every other number with the same low 32 bits is
outside of that range. Ranges come from the instructions and from the fact that an address which was used exists."""
import sys
M32, M64 = 0xffffffff, (1 << 64) - 1; TOP = 1 << 63
FALL, COND, JUMP, TAIL, CALL, ICALL, RET, CRET, SWITCH, IJUMP, STOP, CTAIL = range(12)
FULL = (-TOP, TOP - 1); LOWA, HIGHA = 0x10000, 0xffff7fff; TOCV = 0xdf1e60
CR, CAR, CT, LK = 96, 104, 105, 106                                                     # numbers of the registers behind r0-31, f 32-63, v 64-95
mk = lambda *r: sum(1 << x for x in r)
ARGR = mk(*range(3, 11), *range(33, 46), *range(66, 78)); KEEP = mk(1, 2, 13, *range(14, 32), *range(46, 64), *range(84, 96), CR + 2, CR + 3, CR + 4); CALLER = ((1 << 107) - 1) & ~KEEP
RANGES = ((0, 0xff), (0, 0xffff), (0x8000, 0xffff7fff), (0, 0x7fffffff), (0, M32), (-(1 << 31), (1 << 31) - 1), FULL)


class Wrong(Exception): pass


def sg(x): return x - (1 << 64) if x >> 63 else x
def s16(x): x &= 0xffff; return x - 65536 if x > 32767 else x


class Terms:
    """unknowns: numbers; each has a range, and those that are the zero or sign extension of something know the sum of their low half"""
    def __init__(s): s.key = {}; s.rng = [(0, 0)]; s.low = [None]; s.half = {}; s.lc = {}; s.one = set()

    def new(s, key, rng=FULL, low=None):
        a = s.key.get(key)
        if a is None: a = s.key[key] = len(s.rng); s.rng.append(rng); s.low.append(low)
        return (0, ((a, 1),))

    def add(s, x, y, k=1):
        """x + k * y"""
        c = (x[0] + k * y[0]) & M64
        if not y[1]: return c, x[1]
        if not x[1] and k == 1: return c, y[1]
        d = dict(x[1])
        for a, q in y[1]:
            q = (d.get(a, 0) + k * q) & M64
            if q: d[a] = q
            else: d.pop(a, None)
        return c, tuple(sorted(d.items()))

    def mul(s, x, k): return (x[0] * k & M64, tuple((a, q * k & M64) for a, q in x[1] if q * k & M64))

    def lo32(s, x):
        """sum of the low 32 bits modulo 2^32"""
        r = s.lc.get(x)
        if r is None:
            c = x[0] & M32; d = {}
            for a, q in x[1]:
                q &= M32; l = s.low[a]
                if l is None:
                    q = (d.get(a, 0) + q) & M32
                    if q: d[a] = q
                    else: d.pop(a, None)
                else:
                    c += q * l[0]
                    for a2, q2 in l[1]:
                        z = (d.get(a2, 0) + q * q2) & M32
                        if z: d[a2] = z
                        else: d.pop(a2, None)
            r = s.lc[x] = (c & M32, tuple(sorted(d.items())))
        return r

    def range(s, x, F):
        """lowest and highest value as signed number; F = facts {unknown part: range of that part}"""
        c = sg(x[0])
        if not x[1]: return c, c
        lo = hi = 0
        for a, q in x[1]:
            q = sg(q); l, h = s.rng[a]; f = F.get(((a, 1),))
            if f: l = max(l, f[0]); h = min(h, f[1])
            if q < 0: l, h = h, l
            lo += q * l; hi += q * h
        f = F.get(x[1]); known = lo >= -TOP and hi < TOP
        if f: lo, hi = (max(lo, f[0]), min(hi, f[1])) if known else f
        elif not known: return FULL
        lo += c; hi += c
        return (lo, hi) if lo >= -TOP and hi < TOP else FULL

    def lift(s, l):
        """the sum of low halves with the same unknowns as a 64 bit sum with small factors: has the same low 32 bits"""
        e = lambda q: (q - ((q >> 31) << 32)) & M64
        return e(l[0]), tuple((a, e(q)) for a, q in l[1])

    def zext(s, x, F):
        lo, hi = s.range(x, F)
        if lo >= 0 and hi <= M32: return x
        if not x[1]: return x[0] & M32, ()
        l = s.lo32(x)
        if not l[1]: return l[0], ()
        y = s.lift(l); lo, hi = s.range(y, F)
        return y if lo >= 0 and hi <= M32 else s.new(('z', l), (0, M32), l)

    def sext(s, x, F):
        lo, hi = s.range(x, F)
        if lo >= -(1 << 31) and hi < 1 << 31: return x
        l = s.lo32(x)
        if not l[1]: return (l[0] - ((l[0] >> 31) << 32)) & M64, ()
        y = s.lift(l); lo, hi = s.range(y, F)
        return y if lo >= -(1 << 31) and hi < 1 << 31 else s.new(('s', l), (-(1 << 31), (1 << 31) - 1), l)



# ---- decoder -------------------------------------------------------------------------------------------------------------------------------------------
DF = {32: (4, 'z', 0), 34: (1, 'z', 0), 40: (2, 'z', 0), 42: (2, 's', 0), 48: (4, 'f', 0), 50: (8, 'f', 0), 36: (4, 'z', 1), 38: (1, 'z', 1), 44: (2, 'z', 1), 52: (4, 'f', 1), 54: (8, 'f', 1)}        # opcode -> size, kind, store
XF = {23: (4, 'z', 0), 87: (1, 'z', 0), 279: (2, 'z', 0), 343: (2, 's', 0), 341: (4, 's', 0), 21: (8, 'z', 0), 534: (4, 'b', 0), 790: (2, 'b', 0), 532: (8, 'b', 0), 535: (4, 'f', 0), 599: (8, 'f', 0), 151: (4, 'z', 1), 215: (1, 'z', 1), 407: (2, 'z', 1), 149: (8, 'z', 1),
      662: (4, 'b', 1), 918: (2, 'b', 1), 660: (8, 'b', 1), 663: (4, 'f', 1), 727: (8, 'f', 1), 983: (4, 'w', 1), 103: (16, 'v', 0), 359: (16, 'v', 0), 231: (16, 'v', 1), 487: (16, 'v', 1), 7: (1, 'e', 0), 39: (2, 'e', 0), 71: (4, 'e', 0), 135: (1, 'e', 1), 167: (2, 'e', 1), 199: (4, 'e', 1),
      519: (16, 'l', 0), 551: (16, 'r', 0), 775: (16, 'l', 0), 807: (16, 'r', 0), 647: (16, 'l', 1), 679: (16, 'r', 1), 903: (16, 'l', 1), 935: (16, 'r', 1)}
UPD = (55, 119, 311, 375, 373, 53, 567, 631, 183, 247, 439, 181, 695, 759)
A2 = {28, 60, 124, 284, 316, 412, 444, 476, 24, 536, 792, 27, 539, 794}; A1 = {26, 58, 922, 954, 986, 824, 826, 827}; R2 = {266, 10, 138, 40, 8, 136, 235, 233, 75, 11, 73, 9, 491, 459, 489, 457}; R1 = {104, 202, 234, 200, 232}
CARRY = {792, 794, 824, 826, 827, 10, 138, 8, 136, 202, 234, 200, 232}; USECA = {138, 136, 202, 234, 200, 232}; LOW2 = {24, 536, 792, 235, 75, 11, 491, 459}


class Op:
    """k = kind: a (arithmetic), m (memory), x (special instruction in memory order), b.. (control), n (nothing), ? (not known); d, u = written / read registers in fixed order"""
    __slots__ = ('w', 'k', 'd', 'u', 'x', 'D', 'U')

    def __init__(s, w, k, d=(), u=(), x=None): s.w = w; s.k = k; s.d = d; s.u = u; s.x = x; s.D = mk(*set(d)); s.U = mk(*set(u))


def decode(w):
    o = w >> 26; D, A, B, C = w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31; dot = w & 1; za = (A,) if A else ()
    if w == 0x60000000: return Op(w, 'n')
    if o in (14, 15): return Op(w, 'a', (D,), za, 'imm')
    if o in (12, 13): return Op(w, 'a', (D, CAR) + ((CR,) if o == 13 else ()), (A,), 'imm')
    if o in (7, 8): return Op(w, 'a', (D, CAR) if o == 8 else (D,), (A,), 'imm')
    if o in (10, 11): return Op(w, 'a', (CR + (D >> 2),), (A,), 'cmp')
    if 24 <= o <= 29: return Op(w, 'a', (A, CR) if o > 27 else (A,), (D,), 'log')
    if o in (20, 21, 23): return Op(w, 'a', (A, CR) if dot else (A,), (D, A) if o == 20 else (D, B) if o == 23 else (D,), 'rot')
    if o == 30:
        x = w >> 2 & 7
        if x > 4 or x == 4 and w >> 1 & 15 not in (8, 9): return Op(w, '?')
        return Op(w, 'a', (A, CR) if dot else (A,), (D, A) if x == 3 else (D, B) if x == 4 else (D,), 'rot64')
    if o in (32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 48, 49, 50, 51, 52, 53, 54, 55, 58, 62):
        if o == 58:
            if w & 3 == 3: return Op(w, '?')
            q = (4, 's', 0) if w & 3 == 2 else (8, 'z', 0); up = w & 3 == 1; imm = s16(w & 0xfffc)
        elif o == 62:
            if w & 3 > 1: return Op(w, '?')
            q = (8, 'z', 1); up = w & 3 == 1; imm = s16(w & 0xfffc)
        else: q = DF[o & ~1]; up = o & 1; imm = s16(w)
        r = D + (32 if q[1] == 'f' else 0)
        if up and not A: return Op(w, '?')
        return Op(w, 'm', ((A,) if up else ()) if q[2] else (r,) + ((A,) if up else ()), ((r,) if q[2] else ()) + za, q + (A if A else -1, -1, imm, r))
    if o == 18: return Op(w, 'bl' if dot else 'b', (LK,) if dot else ())
    if o in (16, 19) and (o == 16 or w >> 1 & 1023 in (16, 528)):
        cr = () if D & 16 else (CR + (A >> 2),); ct = () if D & 4 else (CT,); x = w >> 1 & 1023; always = D & 20 == 20
        if o == 16: return Op(w, 'bc', ct, cr + ct) if not dot else Op(w, '?')
        if x == 16: return Op(w, 'blr' if always else 'bclr', ct, cr + ct + (LK,)) if not dot else Op(w, '?')
        if not always: return Op(w, '?')
        return Op(w, 'bctrl', (LK,), (CT,)) if dot else Op(w, 'bctr', (), (CT,))
    if o == 19:
        x = w >> 1 & 1023
        if x == 0: return Op(w, 'a', (CR + (D >> 2),), (CR + (A >> 2),), 'crf')
        if x == 150: return Op(w, 'x', (), (), 'isync')
        if x in (257, 129, 289, 225, 33, 449, 417, 193): return Op(w, 'a', (CR + (D >> 2),), (CR + (D >> 2), CR + (A >> 2), CR + (B >> 2)), 'crl')
        return Op(w, '?')
    if o == 31:
        x = w >> 1 & 1023
        if x in XF or x in UPD:
            up = x in UPD; q = XF[x - 32 if up else x]; r = D + {'f': 32, 'w': 32, 'v': 64, 'e': 64, 'l': 64, 'r': 64}.get(q[1], 0)
            if up and not A: return Op(w, '?')
            return Op(w, 'm', ((A,) if up else ()) if q[2] else (r,) + ((A,) if up else ()), ((r,) if q[2] else ()) + za + (B,), q + (A if A else -1, B, 0, r))
        if x in A2: return Op(w, 'a', (A,) + ((CAR,) if x in CARRY else ()) + ((CR,) if dot else ()), (D, B), 'a2')
        if x in A1: return Op(w, 'a', (A,) + ((CAR,) if x in CARRY else ()) + ((CR,) if dot else ()), (D,), 'a1')
        if x in R2: return Op(w, 'a', (D,) + ((CAR,) if x in CARRY else ()) + ((CR,) if dot else ()), (A, B) + ((CAR,) if x in USECA else ()), 'r2')
        if x in R1: return Op(w, 'a', (D,) + ((CAR,) if x in CARRY else ()) + ((CR,) if dot else ()), (A,) + ((CAR,) if x in USECA else ()), 'r1')
        if x in (0, 32): return Op(w, 'a', (CR + (D >> 2),), (A, B), 'cmp')
        if x in (6, 38): return Op(w, 'a', (D + 64,), za + (B,), 'lvs')
        if x == 19: return Op(w, 'a', (D,), tuple(CR + i for i in range(8)) if not w >> 20 & 1 else tuple(CR + i for i in range(8) if w >> 19 - i & 1), 'mfcr')
        if x == 144: return Op(w, 'a', tuple(CR + i for i in range(8) if w >> 19 - i & 1), (D,), 'mtcr')
        if x == 339 and B == 0 and A in (8, 9): return Op(w, 'a', (D,), (LK if A == 8 else CT,), 'mfspr')
        if x == 467 and B == 0 and A in (8, 9): return Op(w, 'a', (LK if A == 8 else CT,), (D,), 'mtspr')
        if x == 371: return Op(w, 'x', (D,), (), 'mftb')
        if x in (278, 246): return Op(w, 'x', (), za + (B,), 'hint')
        if x == 1014: return Op(w, 'x', (), za + (B,), 'dcbz')
        if x in (598, 854): return Op(w, 'x', (), (), 'sync')
        if x in (20, 84): return Op(w, 'x', (D,), za + (B,), 'larx')
        if x in (150, 214): return Op(w, 'x', (CR,), (D,) + za + (B,), 'stcx')
        if x == 4 and D == 31: return Op(w, 'trap')
        return Op(w, '?')
    if o in (59, 63):
        x5 = w >> 1 & 31; x = w >> 1 & 1023; f = lambda *r: tuple(32 + i for i in r); d = f(D) + ((CR + 1,) if dot else ())
        if x5 in (18, 20, 21): return Op(w, 'a', d, f(A, B), 'fp')
        if x5 == 25: return Op(w, 'a', d, f(A, C), 'fp')
        if x5 in (28, 29, 30, 31) or x5 == 23 and o == 63: return Op(w, 'a', d, f(A, C, B), 'fp')
        if x5 == 22 or x5 == 24 and o == 59 or x5 == 26 and o == 63: return Op(w, 'a', d, f(B), 'fp')
        if o == 63 and x in (0, 32): return Op(w, 'a', (CR + (D >> 2),), f(A, B), 'fp')
        if o == 63 and x in (12, 14, 15, 814, 815, 846, 72, 40, 136, 264): return Op(w, 'a', d, f(B), 'fp')
        return Op(w, '?')
    if o == 4:
        x = w & 63; z = w & 2047; v = lambda *r: tuple(64 + i for i in r)
        if x in (32, 33, 34, 36, 37, 38, 39, 40, 41, 42, 43, 46, 47): return Op(w, 'a', v(D), v(A, B, C), 'v')
        if x == 44: return Op(w, 'a', v(D), v(A, B), 'v')
        if x > 31: return Op(w, '?')
        if x == 6: return Op(w, 'a', v(D) + ((CR + 6,) if w >> 10 & 1 else ()), v(A, B), 'v')
        if z in (1604, 1540): return Op(w, '?')
        if z in (780, 844, 908): return Op(w, 'a', v(D), (), 'v')
        if z in (522, 586, 650, 714, 778, 842, 906, 970, 266, 330, 394, 458, 524, 588, 652, 526, 590, 654, 718, 846, 974): return Op(w, 'a', v(D), v(B), 'v')
        if z == 1220 and A == B: return Op(w, 'a', v(D), (), 'v0')
        if z in (1156, 1028) and A == B: return Op(w, 'a', v(D), v(A), 'vmr')
        return Op(w, 'a', v(D), v(A, B), 'v')
    return Op(w, '?')


_c = {}


def dec(w):
    i = _c.get(w)
    if i is None: i = _c[w] = decode(w)
    return i


def plain(i):
    """the word without the numbers of the registers it works with (they come as values)"""
    w = i.w; o = w >> 26
    if o == 4: return w & ~(0x3e00000 if not i.u else 0x3e0f800 if len(i.u) == 1 else 0x3fff800 if w & 63 < 32 or w & 63 == 44 else 0x3ffffc0)       # the field a of an instruction with one source is a number
    if o in (59, 63): return w & 0xfc00003f if w >> 1 & 31 > 17 or o == 59 else w & 0xfc0007ff
    return w


def mask32(a, b): return M32 >> a & M32 << 31 - b & M32 if a <= b else (M32 >> a | M32 << 31 - b) & M32


class Run:
    """state of one program inside a block"""
    __slots__ = ('R', 'P', 'S', 'F', 'ev', 'st', 'new', 'p', 'T', 'b', 'priv', 'n', 'leak')


class Checker:
    def __init__(s, G, L, special=()):
        s.G = G; s.L = L; s.special = set(special)

    # ---- one instruction -----------------------------------------------------------------------------------------------------------------------------------
    def arith(s, i, R, F, T):
        """results of an arithmetic instruction as list of (register, value)"""
        w = i.w; x = i.x; o = w >> 26; d = i.d; D, A, B, C = w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31; u = [R[r] for r in i.u]; l = T.lo32
        if x == 'imm':
            c = s16(w)
            if o == 15: c <<= 16
            if o in (14, 15): return [(D, T.add(u[0], (c & M64, ())) if u else (c & M64, ()))]
            if o in (12, 13): v = T.add(u[0], (c & M64, ())); q = [(D, v), (CAR, T.new(('ca+', u[0], c)))]; return q + [(CR, T.new(('cmp', 1, 1, v, (0, ()))))] if o == 13 else q
            if o == 8: return [(D, T.new(('subfic', u[0], c))), (CAR, T.new(('ca-', u[0], c)))]
            return [(D, T.mul(u[0], c & M64))]
        if x == 'cmp':
            wide = D & 1; sig = o == 11 or o == 31 and w >> 1 & 1023 == 0; a = u[0] if wide else l(u[0]); b = u[1] if len(u) > 1 else ((s16(w) if sig else w & 0xffff) & (M64 if wide else M32), ())
            if len(u) > 1 and not wide: b = l(u[1])
            return [(d[0], T.new(('cmp', wide, sig, a, b)))]
        if x == 'log':
            c = w & 0xffff
            if o & 1: c <<= 16
            if o in (24, 25):
                if not c: return [(A, u[0])]
                if not u[0][1]: return [(A, (u[0][0] | c, ()))]
                lo, hi = T.range(u[0], {}); return [(A, T.new(('or', u[0], c), (0, (1 << max(hi, c).bit_length()) - 1) if lo >= 0 else FULL))]
            if o in (26, 27): return [(A, T.new(('xor', u[0], c)))]
            v = T.new(('and', l(u[0]), c), (0, c)); return [(A, v), (CR, T.new(('cmp', 1, 1, v, (0, ()))))]
        if x == 'rot':
            mb, me = C, w >> 1 & 31; m = mask32(mb, me)
            if o == 20: v = T.new(('imi', w & 0xffff & ~1, l(u[0]), u[1]))
            elif o == 23: v = T.new(('rnm', w & 0x7fe, l(u[0]), l(u[1])), (0, m) if mb <= me else FULL)
            else:
                lo, hi = T.range(u[0], F)
                if not u[0][1] and mb <= me: c = u[0][0] & M32; v = ((c << B | c >> 32 - B) & m, ())
                elif mb == 0 and me == 31 - B: v = T.zext(T.mul(u[0], 1 << B), F)
                elif not B and me == 31 and lo >= 0 and hi <= m: v = u[0]
                elif mb > me: v = T.new(('rlw', w & 0xfffe, u[0]))
                else: v = T.new(('rlw', w & 0xfffe, l(u[0])), (0, m))
            return [(A, v)] + ([(CR, T.new(('cmp', 1, 1, v, (0, ()))))] if w & 1 else [])
        if x == 'rot64':
            t = w >> 2 & 7; sh = B | (w >> 1 & 1) << 5; m = C | (w >> 5 & 1) << 5
            if t == 0:
                lo, hi = T.range(u[0], F)
                if not sh:
                    if m == 32: v = T.zext(u[0], F)
                    elif not m or lo >= 0 and hi < 1 << 64 - m: v = u[0]
                    elif m > 32: v = T.new(('and64l', m, l(u[0])), (0, (1 << 64 - m) - 1))
                    else: v = T.new(('and64', m, u[0]), (0, (1 << 64 - m) - 1))
                else:
                    v = T.half.get(u[0]) if sh == 32 and m == 32 else None
                    if v is None: v = T.new(('rldicl', sh, m, u[0]), (0, (1 << 64 - m) - 1) if m else FULL)
            elif t == 1 and m == 63 - sh: v = T.mul(u[0], 1 << sh)
            else: v = T.new(('r64', w & 0xfffe) + tuple(u))
            return [(A, v)] + ([(CR, T.new(('cmp', 1, 1, v, (0, ()))))] if w & 1 else [])
        if o == 31 and x in ('a2', 'a1', 'r2', 'r1'):
            n = w >> 1 & 1023; r = d[0]; v = None; e = {}
            if n == 444: v = u[0] if u[0] == u[1] else None
            elif n == 316 and u[0] == u[1]: v = (0, ())
            elif n == 986: v = T.sext(u[0], F)
            elif n in (922, 954):
                h = 1 << (15 if n == 922 else 7); lo, hi = T.range(u[0], F); v = u[0] if lo >= -h and hi < h else T.new(('ext', n, l(u[0])), (-h, h - 1))
            elif n in (266, 10): v = T.add(u[0], u[1])
            elif n in (40, 8): v = T.add(u[1], u[0], -1)
            elif n == 104: v = T.add((0, ()), u[0], -1)
            if v is None:
                q = tuple(l(z) for z in u) if n in LOW2 or n in (26, 824) else (u[0], l(u[1])) if n in (27, 539, 794) else tuple(u)
                if n in (28, 444, 316, 235, 233, 75, 11, 73, 9, 124, 476, 284): q = tuple(sorted(q))
                rg = FULL; a = T.range(u[0], {}); b = T.range(u[1], {}) if len(u) > 1 else None
                if n == 28: z = [h for lo, h in (a, b) if lo >= 0]; rg = (0, min(z)) if z else FULL
                elif n in (444, 316): rg = (0, (1 << max(a[1], b[1]).bit_length()) - 1) if a[0] >= 0 and b[0] >= 0 else (-(1 << 31), (1 << 31) - 1) if min(a[0], b[0]) >= -(1 << 31) and max(a[1], b[1]) < 1 << 31 else FULL
                elif n == 26: rg = (0, 32)
                elif n == 58: rg = (0, 64)
                elif n in (24, 536): rg = (0, M32)
                elif n == 824: rg = (-(1 << 31 - B), (1 << 31 - B) - 1)
                elif n in (826, 827): h = 63 - (B | (n & 1) << 5); rg = (-(1 << h), (1 << h) - 1)
                elif n == 235: S = lambda z: z if z[0] >= -(1 << 31) and z[1] < 1 << 31 else (-(1 << 31), (1 << 31) - 1); rg = s.prod(S(a), S(b))
                v = T.new(('op', w & 0xfc00fffe if x == 'a1' and n in (824, 826, 827) else w & 0xfc0007fe) + q, rg)
            e = [(r, v)]
            if CAR in d: e.append((CAR, T.new(('ca', w & 0xfc0007fe, B if x == 'a1' else 0) + tuple(u))))
            if CR in d: e.append((CR, T.new(('cmp', 1, 1, v, (0, ())))))
            return e
        if x in ('crf', 'mfspr', 'mtspr'):
            return [(d[0], T.new(('spr', u[0])) if x != 'crf' else u[0])] if x != 'mfspr' else [(d[0], T.new(('fromspr', u[0])))]
        if x == 'crl': return [(d[0], T.new(('crl', w & 0x3fffffe) + tuple(u)))]
        if x == 'mfcr': return [(D, T.new(('mfcr', w & 0x1ff000) + tuple(u), (0, M32)))]
        if x == 'mtcr': return [(r, T.new(('tocr', r, l(u[0])))) for r in d]
        if x == 'lvs': return [(d[0], T.new(('lvs', w >> 1 & 1023, T.add(u[0], u[1]) if len(u) > 1 else u[0])))]
        if x == 'vmr': return [(d[0], u[0])]
        if x == 'v0': return [(d[0], T.new(('v0',)))]
        if x == 'fp' and w >> 1 & 1023 == 72 and o == 63 and not w & 1: return [(d[0], u[0])]
        q = plain(i); e = [(r, T.new((q, j) + tuple(u))) for j, r in enumerate(d)]
        if x == 'fp':
            n = w >> 1 & 1023
            if o == 59 or n == 12 or n in (40, 136, 264) and u[0] in T.one or w >> 1 & 31 == 23 and u[1] in T.one and u[2] in T.one: T.one.add(e[0][1])      # rounded to single
        return e

    @staticmethod
    def prod(a, b):
        p = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]); return (min(p), max(p)) if min(p) >= -TOP and max(p) < TOP else FULL

    def same(s, a, b, T, F):
        """is the new address a the old address b (that exists)"""
        if a == b: return True
        if T.lo32(a) != T.lo32(b): return False
        ok = lambda r: r[0] >= -0x8000 and r[1] <= 0x1_0000_ffff
        if ok(T.range(a, F)): return True
        for k, f in F.items():                                                          # a part of the sum whose range is known as a whole
            if len(k) > 1 and set(k) <= set(a[1]):
                lo, hi = T.range((a[0], tuple(q for q in a[1] if q not in k)), F)
                if ok((lo + f[0], hi + f[1])): return True
        return False

    def straight(s, X, pc, W, stop):
        """runs instructions from pc until a control instruction or until address stop -> (address, control instruction or None)"""
        R, T, F = X.R, X.T, X.F; n = 0
        while True:
            if pc == stop: return pc, None
            i = dec(W(pc)); k = i.k; n += 1
            if n > 20000: raise Wrong('endless')
            if k == 'n': pc += 4; continue
            if k == 'a':
                for r, v in s.arith(i, R, F, T): R[r] = v
                r = i.d[0]
                if r < 32 and r != 1 and any(a == s.sp for a, q in R[r][1]): X.leak = True
                pc += 4; continue
            if k == 'm': s.memory(X, i, pc); pc += 4; continue
            if k == 'x': s.special_(X, i, pc); pc += 4; continue
            if k == '?': raise Wrong('%x: instruction %08x is not known' % (pc, i.w))
            return pc, i

    def spoff(s, v):
        """offset from the stack pointer at the entry, if the value is stack pointer + constant"""
        return sg(v[0]) if v[1] == ((s.sp, 1),) else None

    def private(s, X, off, size):
        if off is None: return False
        if not s.link: return True
        q = s.spoff(X.R[1]); return q < 0 and q + 24 <= off and off + size <= q + 48

    def memory(s, X, i, pc):
        R, T, F = X.R, X.T, X.F; size, ty, st, A, B, imm, r = i.x; ea = R[A] if A >= 0 else (0, ())
        ea = T.add(ea, R[B]) if B >= 0 else T.add(ea, (imm & M64, ())); w = i.w; one = X.new; true = ea
        if ty not in 'lr' and not one and ea[1]:                                         # an address the old program uses exists
            c = sg(ea[0]); f = F.get(ea[1], FULL); F[ea[1]] = max(f[0], LOWA - c), min(f[1], HIGHA - c)
        off = s.spoff(ea)
        if off is None and any(a == s.sp for a, q in ea[1]): X.leak = True
        if off is None and ea[1]:
            l = T.lo32(ea)
            if l[1] == ((s.sp, 1),): off = l[0] - ((l[0] >> 31) << 32)
        sz = size
        if ty == 'v': off = off & -16 if off is not None else None
        elif ty in 'lr': off = off & -16 if off is not None else None
        elif ty == 'e': off = off & -size if off is not None else None
        if st:
            v = R[r]
            if i.d and A == 1 and v != R[1]: raise Wrong('%x: the word at the new stack pointer is not the old stack pointer' % pc)
            if ty in 'z' and size < 8 or ty == 'b' and size < 8: v = ('low', T.lo32(v))
            if s.private(X, off, sz):
                X.P = [e for e in X.P if not (off <= e[0] and e[0] + e[1] <= off + sz)] + [(off, sz, ty, v)] if ty not in 'e' else X.P + [(off, sz, ty, v)]; X.st.append((off, sz, ty, v))
            else: s.event(X, ('S', size, ty, ea, v), pc)
            if i.d:
                if R[A][1] == ((s.sp, 1),) and A != 1: X.leak = True
                R[A] = true
            return
        rg = {(1, 'z'): (0, 255), (2, 'z'): (0, 65535), (4, 'z'): (0, M32), (2, 's'): (-32768, 32767), (4, 's'): (-(1 << 31), (1 << 31) - 1), (4, 'b'): (0, M32), (2, 'b'): (0, 65535)}.get((size, ty), FULL)
        if s.private(X, off, sz):
            over = []
            for e in reversed(X.P):
                if e[0] < off + sz and off < e[0] + e[1]:
                    over.append(e)
                    if e[0] <= off and off + sz <= e[0] + e[1]: break
            v = None
            if over and over[0][0] == off and over[0][1] == sz: v = s.forward(over[0][2], over[0][3], ty, size, T, F)
            if v is None:
                who = [None] * sz                                                       # the last store of every byte
                for e in over:
                    for a in range(max(off, e[0]), min(off + sz, e[0] + e[1])): who[a - off] = who[a - off] or e
                v = T.new(('mem', X.n, off, sz, ty, tuple(who)), rg)
                if ty == 'z' and size == 8 and over and over[0][:3] == (off, 4, 'z'): T.half[v] = s.forward('z', over[0][3], 'z', 4, T, F)
                if ty == 'f' and size == 4: T.one.add(v)
        else: v = s.event(X, ('L', size, ty, ea, rg), pc)
        R[r] = v
        if i.d[1:]: R[A] = true

    def forward(s, t0, v, ty, size, T, F):
        """value of a load behind a store of the same place"""
        if v[0] == 'low': v = v[1]; low = True
        else: low = False
        if t0 == 'z' and ty in 'zs':
            if size == 8: return v
            if size == 4: return T.zext(v, {}) if ty == 'z' else T.sext(v, {})
            return None
        if t0 == ty == 'v': return v
        if t0 == ty == 'f' and (size == 8 or v in T.one): return v
        return None

    def special_(s, X, i, pc):
        R, T = X.R, X.T; u = tuple(R[r] for r in i.u)
        if i.x == 'hint': return
        for r in i.u:
            if any(a == s.sp for a, q in R[r][1]): X.leak = True
        n = len(i.u) - (1 if i.x == 'stcx' else 0); e = ('X', i.w & 0xfc0007ff if i.x not in ('sync', 'isync', 'mftb') else i.w & ~0x3e00000 if i.x == 'mftb' else i.w, T.add(u[-2], u[-1]) if n == 2 else u[-1] if n else None, T.lo32(u[0]) if i.x == 'stcx' and i.w >> 1 & 1023 == 150 else u[0] if i.x == 'stcx' else None, len(i.d))
        for r, v in zip(i.d, s.event(X, e, pc)): R[r] = v
        X.S = {}

    def event(s, X, e, pc):
        """access to memory that others can see. Old program: remember it. New program: has to be the next one of the old program"""
        T, F = X.T, X.F; k = e[0]
        if not X.new:
            if k == 'L':
                l = T.lo32(e[3]); q = X.S.get((l, e[1])); v = None
                if q is not None: v = s.forward(q[0], q[1], e[2], e[1], T, F)
                opt = v is not None
                if v is None:
                    v = T.new(('ld', X.b, len(X.ev)), e[4])
                    if e[2] == 'f' and e[1] == 4: T.one.add(v)
                    if e[2] == 'z' and e[1] == 8:
                        q = X.S.get((l, 4))
                        if q is not None and q[0] == 'z': T.half[v] = s.forward('z', q[1], 'z', 4, T, F)
                X.ev.append((e, v, opt)); return v
            if k == 'S':
                l = T.lo32(e[3]); n = e[1]; wide = 32 if e[2] in 'velr' else 0
                for q in list(X.S):
                    d = (l[0] - q[0][0]) & M32; d -= (d >> 31) << 32
                    if q[0][1] != l[1] or -(n + wide) < d < q[1] + wide or wide and d <= 0 and -d < n + wide: del X.S[q]
                if e[2] in 'zf' or e[2] == 'v' and e[3][1] == ((s.sp, 1),): X.S[l, n] = e[2], e[4]
                X.ev.append((e, None, False)); return
            v = [T.new(('sp', X.b, len(X.ev), j)) for j in range(e[4])]; X.ev.append((e, v, False)); return v
        while X.p < len(X.ev):
            o, v, opt = X.ev[X.p]; X.p += 1
            if o[0] == k and o[1:3] == e[1:3] and k != 'X' and s.same(e[3], o[3], T, F):
                if k == 'S' and o[4] != e[4]: raise Wrong('%x: stores another value' % pc)
                return v
            if k == 'X' and o == e: return v
            if not opt: raise Wrong('%x: another access (%s) than in the old program (%s)' % (pc, e[:3], o[:3]))
        raise Wrong('%x: access that the old program does not have' % pc)

    # ---- the old program: what do the registers hold where ways join ----------------------------------------------------------------------------------
    def state(s, b):
        X = Run(); X.new = False; X.p = 0; X.T = s.T; X.b = b; X.ev = []; X.st = []; X.leak = False; X.n = None; return X

    def called(s, X, b, tgt):
        """behind a call: new unknowns in the registers the called function may change; those that no caller ever reads are marked"""
        T = s.T; q = s.spoff(X.R[1]); keep = s.L.carried(tgt); R = X.R
        if s.L.isown(tgt): keep |= mk(0, CR, CR + 1, CR + 5, CR + 6, CR + 7, CAR, CT)              # hand written code may give back a flag
        for r in range(107):
            if CALLER >> r & 1:
                R[r] = T.new(('ret', b, r))
                if not keep >> r & 1: s.junk.add(R[r])
        X.S = {}; X.P = [e for e in X.P if e[0] >= q + 112 or e[0] == q + 40 or e[0] + e[1] <= q]; X.n = 'call', b

    def oldpass(s):
        """one round over the old function; True = all assumptions at the joins hold"""
        G = s.G; s.T = T = Terms(); s.junk = set(); s.begin = {}; end = {}; used = {}; fact = {}; s.ctl = {}; s.evs = {}; leak = False; T.new(('stack pointer',), (LOWA, HIGHA)); s.sp = 1
        for b in s.rpo:
            p = s.pred[b]; X = s.state(b); X.n = 'at', b
            if b == s.first:
                X.R = [T.new(('in', r)) for r in range(107)]; X.R[1] = (0, ((s.sp, 1),)); X.R[2] = (TOCV, ()); T.rng[X.R[13][1][0][0]] = (LOWA, HIGHA); X.P = []; X.S = {}; X.F = {}
            elif len(p) == 1: Y = end[p[0], b]; X.R = Y.R[:]; X.P = Y.P[:]; X.S = dict(Y.S); X.F = dict(Y.F); X.n = Y.n
            else:
                Q = [end[q, b] for q in p if (q, b) in end]; X.P = []; X.S = {}; X.F = {}; X.R = R = [None] * 107
                if b not in s.nofact:
                    for k, (lo, hi) in Q[0].F.items():
                        z = [q.F.get(k) for q in Q]
                        if None not in z: X.F[k] = min(x[0] for x in z), max(x[1] for x in z)
                fact[b] = dict(X.F)
                for r in range(107):
                    v = Q[0].R[r]
                    if (b, r) not in s.differs and all(q.R[r] == v for q in Q): R[r] = v; continue
                    if r in (1, 2, 13): raise Wrong('r%d differs where ways join' % r)
                    rg = FULL
                    if r < 32:
                        z = [T.range(q.R[r], q.F) for q in Q] + ([s.span[b, r]] if (b, r) in s.span else []); lo, hi = min(x[0] for x in z), max(x[1] for x in z); rg = next(c for c in RANGES if c[0] <= lo and hi <= c[1])
                        used[b, r] = rg
                    R[r] = T.new(('join', b, r), rg)
            pc0 = int(G.start[b]); W = s.oldword; e = int(G.end[b]); stop = e if G.kind[b] == FALL else -1
            sens = s.sens[b]
            for turn in (0, 1):                                                       # twice: the facts of the whole block hold from its begin on
                Y = s.state(b); Y.R = X.R[:]; Y.P = X.P[:]; Y.S = dict(X.S); Y.F = X.F; Y.n = X.n; pc, i = s.straight(Y, pc0, W, stop)
                if not sens: break
            if i is not None and pc != e - 4: raise Wrong('block %x ends at %x' % (pc0, pc))
            X.leak |= Y.leak; leak |= X.leak; s.begin[b] = X; s.ctl[b] = (Y, i); s.evs[b] = Y.ev
            for x in s.succ[b]: end[b, x] = s.leave_(Y, b, i, x)
        good = True
        for b in s.rpo:
            p = s.pred[b]
            if len(p) < 2: continue
            for q in p:
                Y = end[q, b]
                if b not in s.nofact:
                    for k, (lo, hi) in fact[b].items():
                        z = Y.F.get(k)
                        if z is None or z[0] < lo or z[1] > hi: s.nofact.add(b); good = False; break
                for r in range(107):
                    v = s.begin[b].R[r]
                    if (b, r) in used:
                        lo, hi = T.range(Y.R[r], Y.F); u = used[b, r]
                        if lo < u[0] or hi > u[1]: s.span[b, r] = next(c for c in RANGES[3:] if c[0] <= min(lo, u[0]) and max(hi, u[1]) <= c[1]) if (b, r) not in s.span else FULL; good = False
                    elif Y.R[r] != v and v != T.new(('join', b, r)): s.differs.add((b, r)); good = False
        if leak and not s.link: s.link = True; return False
        return good

    def leave_(s, Y, b, i, x):
        """state at the begin of the following block x"""
        Z = Run(); Z.new = False; Z.p = 0; Z.T = s.T; Z.b = b; Z.R = Y.R[:]; Z.P = Y.P[:]; Z.S = dict(Y.S); Z.F = Y.F; Z.n = Y.n
        if i is not None:
            if i.k in ('bc', 'bclr') and CT in i.d: Z.R[CT] = s.T.new(('dec', b))
            if i.k in ('bl', 'bctrl'): s.called(Z, b, int(s.G.call[b]))
        return Z

    # ---- needs of the new program ---------------------------------------------------------------------------------------------------------------------------
    def at_end(s, b, i):
        """registers that are read by whoever comes behind the last instruction of block b when the function is left there"""
        G, L = s.G, s.L; k = int(G.kind[b]); flags = mk(CR, CR + 1, CR + 5, CR + 6, CR + 7, CAR, CT)
        t = int(G.call[b]) if k in (CALL, STOP) else int(G.start[G.jump[b]]) if k in (TAIL, CTAIL) and G.jump[b] >= 0 else 0
        if L.isown(t):                                                                  # hand written code: all registers it reads count, flags and r0 may also only be passed on
            m = L.args(t) | mk(1, 2, 13)
            if k == CALL and G.next[b] >= 0: m |= L.livein(int(G.next[b])) & (flags | mk(0))
            return m | (KEEP | mk(LK) if k in (TAIL, CTAIL) else 0)
        if k in (CALL, STOP): return L.args(int(G.call[b])) & ~KEEP & ~flags | mk(1, 2, 13)
        if k == ICALL: return ARGR | mk(1, 2, 13)
        if k in (TAIL, CTAIL): return (L.args(int(G.start[G.jump[b]])) & ~KEEP & ~flags if G.jump[b] >= 0 else ARGR) | KEEP | mk(LK)
        if k == IJUMP: return ARGR | KEEP | mk(LK)
        if k in (RET, CRET): return KEEP | L.ret(s.f) & ~flags | mk(LK)
        return 0

    def newlive(s, new, at, strict=True):
        """registers and private stack bytes the new code reads from the begin of each block on"""
        G = s.G; s.nd = {}; s.nl = {b: 0 for b in s.rpo}; s.nm = {b: 0 for b in s.rpo}; s.nr = {b: 0 for b in s.rpo}; info = {}; s.nend = {}; base = s.bias
        for b in s.rpo:
            nx = {at[int(G.start[x])] for x in s.succ[b]} if G.kind[b] in (FALL, JUMP) else set(); pc = at[int(G.start[b])]; D = U = 0; MD = MU = 0; q = s.spoff(s.begin[b].R[1]); n = 0; con = {r: sg(v[0]) for r, v in enumerate(s.begin[b].R[:32]) if not v[1]}      # con: registers with a known number
            while True:
                n += 1
                if n > 20000 or pc not in new: raise Wrong('new block of %x runs out of the function at %x' % (G.start[b], pc))
                if pc in nx: i = None; break
                i = dec(new[pc])
                if i.k == 'b':
                    if G.kind[b] in (FALL, JUMP): i = None; pc = self_target(new[pc], pc)
                    if i is None and pc not in nx: raise Wrong('jump to %x' % pc)
                    break
                if i.k not in 'namx?': break
                if i.k == '?': raise Wrong('%x: not known' % pc)
                if i.k == 'm':
                    size, ty, st, A, B, imm, r = i.x
                    if A == 1 and (B < 0 or B in con) or B == 1 and A in con:
                        off = q + (imm if B < 0 else con[B if A == 1 else A])
                        if ty in 'vlr': off &= -16
                        elif ty == 'e': off &= -size
                        if off < 0 and (not s.link or q < 0 and q + 24 <= off and off + size <= q + 48):
                            m = ((1 << size) - 1) << off + base
                            if st: MD |= m
                            else: MU |= m & ~MD
                    elif (A == 1 or B == 1) and not s.link: raise Wrong('%x: unknown place on the stack' % pc)
                U |= i.U & ~D; D |= i.D
                if i.k in 'amx':
                    c = None
                    if i.w >> 26 in (14, 15) and (not i.u or i.u[0] in con): c = (con[i.u[0]] if i.u else 0) + (s16(i.w) << (16 if i.w >> 26 == 15 else 0))
                    for r in i.d: con.pop(r, None)
                    if c is not None: con[i.d[0]] = c
                if i.D & 2:
                    if i.w >> 26 in (14, 12) or i.w >> 26 == 62: q += s16(i.w & (0xfffc if i.w >> 26 == 62 else 0xffff))
                    else: raise Wrong('%x: r1' % pc)
                pc += 4
            s.nend[b] = pc, i; info[b] = D, U, MD, MU, q, i
        ch = True; junk = {b: mk(*[r for r in range(107) if s.ctl[b][0].R[r] in s.junk]) for b in s.rpo}               # what a called function leaves behind by chance is no need
        while ch:
            ch = False
            for b in reversed(s.rpo):
                D, U, MD, MU, q, i = info[b]; k = int(G.kind[b]); m = 0; t = 0; tr = 0
                for x in s.succ[b]: m |= s.nl[x]; t |= s.nm[x]; tr |= s.nr[x]
                if k in (CALL, ICALL):
                    x = (tr & ~s.oldreads.get(b, 0)) >> q + base & (1 << 112) - 1 & ~(255 << 40) if q + base >= 0 else 0; s.reads[b] = tr
                    if x and q < 0 and strict: raise Wrong('%x: reads stack bytes the called function may write' % G.start[b])
                    m &= KEEP
                if i is not None: m = m & ~i.D | i.U
                m = (m | s.at_end(b, i)) & ~junk[b]
                if k in (CALL, ICALL, STOP, TAIL, CTAIL, IJUMP): t |= (1 << base) - 1 >> max(0, q + 48 + base) << max(0, q + 48 + base)
                n = U | m & ~D; nm = MU | t & ~MD; tr = MU | tr & ~MD; s.nd[b] = m, t
                if n != s.nl[b] or nm != s.nm[b] or tr != s.nr[b]: s.nl[b] = n; s.nm[b] = nm; s.nr[b] = tr; ch = True

    # ---- both together ----------------------------------------------------------------------------------------------------------------------------------------
    def function(s, entry, own, new, at):
        G = s.G; s.f = int(G.owner[s.L.blk[entry]]); s.own = own; s.first = s.L.blk[entry]; B = set(own); s.succ = {b: [int(x) for x in G.succ(b)] for b in own}; s.pred = {b: [] for b in own}
        for b in own:
            for x in s.succ[b]:
                if x not in B: raise Wrong('leads out of the function')
                if b not in s.pred[x]: s.pred[x].append(b)
        seen = {s.first}; st = [(s.first, iter(s.succ[s.first]))]; po = []
        while st:
            b, it = st[-1]
            for x in it:
                if x not in seen: seen.add(x); st.append((x, iter(s.succ[x]))); break
            else: po.append(b); st.pop()
        s.rpo = po[::-1]; s.differs = set(); s.nofact = set(); s.span = {}; s.link = False; W = G.W; s.oldword = lambda a: int(W[(a - 0x10000) >> 2]); s.widen(); s.bias = 0; s.sens = {}
        for b in own:
            I = [dec(s.oldword(a)) for a in range(int(G.start[b]), int(G.end[b]), 4)]; s.sens[b] = any(i.k == 'm' for i in I) and any(i.k == 'a' and i.x in ('rot', 'rot64', 'a1') for i in I)
        for b in own:
            k = int(G.kind[b])
            if k in (CALL, STOP) and int(G.call[b]) in s.special: raise Wrong('calls a function with its own rules')
        for n in range(60):
            if s.oldpass(): break
        else: raise Wrong('no end')
        s.rounds = n + 1; s.bias = 4096
        for b in s.rpo:
            for e in s.begin[b].P + s.ctl[b][0].P: s.bias = max(s.bias, -e[0] + 64)
        if at[entry] != entry: raise Wrong('entry has moved')
        s.oldreads = {}; s.reads = {}; s.newlive({int(a): s.oldword(a) for b in own for a in range(int(G.start[b]), int(G.end[b]), 4)}, {int(G.start[b]): int(G.start[b]) for b in own}, False); s.oldreads = s.reads; s.reads = {}; s.newlive(new, at); T = s.T
        for b in s.rpo:
            X = s.begin[b]; Y, i = s.ctl[b]; live, mem = s.nl[b], s.nm[b]; Z = s.state(b); Z.new = True; Z.ev = Y.ev; Z.S = {}; Z.F = X.F; Z.n = X.n
            Z.R = [X.R[r] if live >> r & 1 else T.new(('nobody', b, r)) for r in range(107)]; Z.P = [e if s.within(mem, e) else (e[0], e[1], e[2], T.new(('lost', b, e[0], e[1]))) for e in X.P]
            pc, j = s.straight(Z, at[int(G.start[b])], lambda a: new[a], s.nend[b][0])
            j = s.nend[b][1]
            while Z.p < len(Y.ev):
                if not Y.ev[Z.p][2]: raise Wrong('%x: access of the old program is missing' % pc)
                Z.p += 1
            if Z.leak and not s.link: raise Wrong('%x: address of the stack' % pc)
            s.control(b, i, j, pc, at)
            m, t = s.nd[b]
            for r in range(107):
                if m >> r & 1 and Z.R[r] != Y.R[r] and Y.R[r] not in s.junk: raise Wrong('%x..%x: %s is different at the end' % (G.start[b], pc, r))
            o1, o2 = s.bytes_(Y.st), s.bytes_(Z.st)
            for a in o1.keys() | o2.keys():
                if (a >= 0 or t >> a + s.bias & 1) and o1.get(a) != o2.get(a): raise Wrong('%x..%x: stack byte %d is different at the end' % (G.start[b], pc, a))

    def widen(s):
        """registers written on the way round a loop get a new unknown at its first block at once"""
        pos = {b: i for i, b in enumerate(s.rpo)}
        for h in s.rpo:
            st = [q for q in s.pred[h] if pos[q] >= pos[h]]
            if not st: continue
            B = {h}; m = 0
            while st:
                q = st.pop()
                if q in B: continue
                B.add(q); st += [x for x in s.pred[q] if pos[x] >= pos[h]]
            for q in B:
                for a in range(int(s.G.start[q]), int(s.G.end[q]), 4): m |= dec(s.oldword(a)).D
                if s.G.kind[q] in (CALL, ICALL): m |= CALLER
            for r in range(107):
                if m >> r & 1 and r not in (1, 2, 13): s.differs.add((h, r))

    def within(s, mem, e):
        m = ((1 << e[1]) - 1) << e[0] + s.bias if e[0] < 0 else 0; return mem & m == m

    @staticmethod
    def bytes_(st):
        o = {}
        for e in st:
            for a in range(e[0], e[0] + e[1]): o[a] = e
        return o

    def control(s, b, i, j, pc, at):
        """same last instruction, same goals"""
        G = s.G; k = int(G.kind[b]); st = int(G.start[b])
        if k in (FALL, JUMP):
            if j is not None: raise Wrong('%x: ends with another instruction' % pc)
            return                                                                    # newlive has checked that the way leads to the right block
        if j is None: raise Wrong('%x: last instruction is missing' % pc)
        a, w = i.w, j.w
        if k in (RET, CRET, IJUMP, ICALL):
            if a != w: raise Wrong('%x: ends with another instruction' % pc)
        elif k in (CALL, STOP, TAIL):
            if i.k == 'trap':
                if j.k != 'trap': raise Wrong('%x: trap' % pc)
            elif w >> 26 != 18 or a & 3 != w & 3 or self_target(w, pc) != self_target(a, int(G.end[b]) - 4): raise Wrong('%x: another function is called' % pc)
        elif k in (COND, CTAIL):
            if a & 0xffff0003 != w & 0xffff0003 or w >> 26 != 16: raise Wrong('%x: another condition' % pc)
            t = int(G.start[G.jump[b]])
            if self_target(w, pc) != (at[t] if k == COND else t): raise Wrong('%x: branch leads to another place' % pc)
        else: raise Wrong('kind %d' % k)
        if k in (COND, CTAIL, CALL, ICALL, CRET) and pc + 4 != at[int(G.start[G.next[b]])]: raise Wrong('%x: goes on at another place' % pc)


def self_target(w, pc):
    if w >> 26 == 18: d = w & 0x3fffffc; d -= (d >> 25) << 26
    else: d = s16(w & 0xfffc)
    return pc + d if not w & 2 else d


def masks(U, md, mu):
    """written / read registers of the words U for needs.Live, from the decoder here"""
    for n, w in enumerate(U.tolist()):
        i = dec(w); d, u = i.D, i.U
        if i.k in ('bl', 'bctrl'): d &= ~(1 << LK)
        if w == 0x44000002: u = mk(*range(3, 12))
        elif i.k == '?': d, u = None, None
        if d is None: md[n] = 0; mu[n] = 0; continue
        md[n] = d & M64, d >> 64; mu[n] = u & M64, u >> 64
