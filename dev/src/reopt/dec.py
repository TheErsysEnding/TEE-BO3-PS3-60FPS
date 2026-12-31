"""dec.py: decoder for the PowerPC words of the game, used by the rewriter (reopt.py). The checker (check.py) has its own.

dec(w)  -> object I (remembered per word) with
    d   registers written            ds  bit position of the field that names them (-1 = fixed register)
    u   registers read, in order     s   bit position of the field (-1 = fixed), z = True where the number 0 means "nothing" (rA of a load, addi ..), l = True where only the low 32 bits count
    k   kind: op (pure, freely movable), ld, st, side (keep its place between the loads and stores: sync, lwarx, stwcx., dcbt, dcbz, mftb), nop,
        b bc bl blr bclr bctr bctrl sc trap, bad (not understood: leave the function alone)
    m   memory: (index in u of the base or -1, displacement, index in u of the index register or -1, size, type, index in u of the stored value or -1, displacement field: 'd' 'ds' or '' for the indexed form)
        type: z / s zero or sign extended integer, r byte reversed, f single, d double, v vector 16 aligned, e vector element, u unaligned vector piece
    t   what it computes, for the rewriter's value numbers: ('li', x) ('addi', x) ('copy',) ('zx',) ('sx',) ('add',) ('sub',) ('shl', n) ('mulli', x) ('rlw', sh, mb, me) ('ori', x) ('vzero',) or None
    tie (index in u, index in d): the same field is read and written (rlwimi, rldimi, addresses with update)
    c   class of the cost model (src/ppc/ppcrun.c)
registers: 0-31 r, 32-63 f, 64-95 v, 96-103 cr0-7, 104 carry, 105 ctr, 106 lr

info(w) -> (defs, uses, kind, x) the older form, for est.py"""
CR0, CR1, CR6, CA, CTR, LR = 96, 97, 102, 104, 105, 106


class I:
    __slots__ = ('w', 'd', 'ds', 'u', 's', 'z', 'l', 'k', 'm', 't', 'tie', 'c', 'dm', 'um')

    def __init__(s, w, k, c, d=(), ds=(), u=(), sh=(), z=(), l=(), m=None, t=None, tie=None):
        n = len(u); s.w = w; s.k = k; s.c = c; s.d = tuple(d); s.ds = tuple(ds) + (-1,) * (len(s.d) - len(ds)); s.u = tuple(u); s.s = tuple(sh) + (-1,) * (n - len(sh)); s.z = tuple(z) + (False,) * (n - len(z)); s.l = tuple(l) + (False,) * (n - len(l))
        s.m = m; s.t = t; s.tie = tie; s.dm = s.um = 0
        for r in s.d: s.dm |= 1 << r
        for r in s.u: s.um |= 1 << r


def sx16(x): return (x & 0xffff) - (x >> 15 & 1) * 65536


DL = {32: (4, 'z'), 34: (1, 'z'), 40: (2, 'z'), 42: (2, 's'), 48: (4, 'f'), 50: (8, 'd')}
DS = {36: (4, 'z'), 38: (1, 'z'), 44: (2, 'z'), 52: (4, 'f'), 54: (8, 'd')}
# opcode 31: number -> (size, type, update)
XL = {23: (4, 'z', 0), 55: (4, 'z', 1), 87: (1, 'z', 0), 119: (1, 'z', 1), 279: (2, 'z', 0), 311: (2, 'z', 1), 343: (2, 's', 0), 375: (2, 's', 1), 341: (4, 's', 0), 373: (4, 's', 1), 21: (8, 'z', 0), 53: (8, 'z', 1), 534: (4, 'r', 0), 790: (2, 'r', 0), 532: (8, 'r', 0),
      535: (4, 'f', 0), 567: (4, 'f', 1), 599: (8, 'd', 0), 631: (8, 'd', 1), 103: (16, 'v', 0), 359: (16, 'v', 0), 7: (1, 'e', 0), 39: (2, 'e', 0), 71: (4, 'e', 0), 519: (16, 'u', 0), 551: (16, 'u', 0), 775: (16, 'u', 0), 807: (16, 'u', 0)}
XS = {151: (4, 'z', 0), 183: (4, 'z', 1), 215: (1, 'z', 0), 247: (1, 'z', 1), 407: (2, 'z', 0), 439: (2, 'z', 1), 149: (8, 'z', 0), 181: (8, 'z', 1), 662: (4, 'r', 0), 918: (2, 'r', 0), 660: (8, 'r', 0),
      663: (4, 'f', 0), 695: (4, 'f', 1), 727: (8, 'd', 0), 759: (8, 'd', 1), 983: (4, 'i', 0), 231: (16, 'v', 0), 487: (16, 'v', 0), 135: (1, 'e', 0), 167: (2, 'e', 0), 199: (4, 'e', 0), 647: (16, 'u', 0), 679: (16, 'u', 0), 903: (16, 'u', 0), 935: (16, 'u', 0)}
LOGIC = {28: 'and', 60: 'andc', 444: 'or', 412: 'orc', 316: 'xor', 124: 'nor', 476: 'nand', 284: 'eqv'}
VUN = {266, 330, 394, 458, 522, 586, 650, 714, 778, 842, 906, 970, 526, 590, 654, 718, 846, 974, 524, 588, 652}        # vector instructions with one source register (field b)
VF = {10, 74, 778, 842, 906, 970, 522, 586, 650, 714}; VE = {266, 330, 394, 458}
VP = {12, 76, 140, 268, 332, 396, 524, 588, 652, 780, 844, 908, 526, 590, 654, 718, 846, 974, 1036, 1100, 452, 708, 14, 78, 142, 206, 270, 334, 398, 462, 782}


def bank(t): return 32 if t in 'fdi' else 64 if t in 'veu' else 0


def mem(w, t, a, b, size, ty, up, store, form, disp):
    """loads and stores; b = -1: displacement form"""
    f = bank(ty); base = (a,) if a else (); idx = (b,) if b >= 0 else (); vec = ty in 'veu'; c = 'stvx' if vec and store else 'lvx' if vec else ('stfd' if store else 'lfd') if ty in 'fdi' else 'st' if store else 'ldmc' if ty == 's' else 'ld'
    if store:
        u = (t + f,) + base + idx; ib = 1 if a else -1; ix = (2 if a else 1) if b >= 0 else -1
        return I(w, 'st', c, (a,) if up else (), (16,) if up else (), u, (21,) + ((-1 if up else 16,) if a else ()) + ((11,) if b >= 0 else ()), (False,) + ((True,) if a else ()), (f == 0 and size <= 4,), (ib, disp, ix, size, ty, 0, form), None, (1, 0) if up else None)
    u = base + idx; ib = 0 if a else -1; ix = (1 if a else 0) if b >= 0 else -1
    return I(w, 'ld', c, (t + f,) + ((a,) if up else ()), (21,) + ((16,) if up else ()), u, ((-1 if up else 16,) if a else ()) + ((11,) if b >= 0 else ()), ((True,) if a else ()), (), (ib, disp, ix, size, ty, -1, form), None, (0, 1) if up else None)


def _dec(w):
    o = w >> 26; t, a, b, c = w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31; rc = w & 1; imm = sx16(w)
    if w == 0x60000000: return I(w, 'nop', 'nop')
    if o in (14, 15):
        v = imm << 16 if o == 15 else imm
        if not a: return I(w, 'op', 'fx', (t,), (21,), t=('li', v))
        return I(w, 'op', 'fx', (t,), (21,), (a,), (16,), (True,), t=('addi', v))
    if o == 12: return I(w, 'op', 'fx', (t, CA), (21,), (a,), (16,), t=('addi', imm))
    if o == 13: return I(w, 'op', 'fxrc', (t, CA, CR0), (21,), (a,), (16,))
    if o == 8: return I(w, 'op', 'fx', (t, CA), (21,), (a,), (16,), t=('rsubi', imm))
    if o == 7: return I(w, 'op', 'mulli', (t,), (21,), (a,), (16,), t=('mulli', imm))
    if o in (10, 11): return I(w, 'op', 'cmp', (96 + (t >> 2),), (-1,), (a,), (16,), l=(not t & 1,))
    if o in (2, 3): return I(w, 'bad', 'trap', u=(a,))
    if o in (24, 25, 26, 27):
        x = w & 0xffff
        return I(w, 'op', 'fx', (a,), (16,), (t,), (21,), t=('copy',) if not x else ('ori', x << 16 if o == 25 else x) if o < 26 else None)
    if o in (28, 29): return I(w, 'op', 'fxrc', (a, CR0), (16,), (t,), (21,), l=(True,), t=None)
    if o == 21: return I(w, 'op', 'fxrc' if rc else 'fx', (a, CR0) if rc else (a,), (16,), (t,), (21,), l=(True,), t=('rlw', b, c, w >> 1 & 31))
    if o == 20: return I(w, 'op', 'fxrc' if rc else 'fx', (a, CR0) if rc else (a,), (16,), (t, a), (21, -1), l=(True, False), tie=(1, 0))
    if o == 23: return I(w, 'op', 'shift', (a, CR0) if rc else (a,), (16,), (t, b), (21, 11), l=(True, True))
    if o == 30:
        x = w >> 1 & 15; sh = b | (w >> 1 & 1) << 5; m = c | (w >> 5 & 1) << 5; D = (a, CR0) if rc else (a,)
        if x >> 1 == 3: return I(w, 'op', 'fxrc' if rc else 'fx', D, (16,), (t, a), (21, -1), tie=(1, 0))
        if x in (8, 9): return I(w, 'op', 'shift', D, (16,), (t, b), (21, 11), l=(False, True))
        if x >> 1 > 3: return I(w, 'bad', 'fx')
        T = None; L = False
        if x >> 1 == 0 and sh == 0: T = ('zx',) if m == 32 else ('and64', m); L = m >= 32
        elif x >> 1 == 1 and m == 63 - sh: T = ('shl', sh)
        elif x >> 1 == 0: T = ('rldicl', sh, m)
        return I(w, 'op', 'fxrc' if rc else 'fx', D, (16,), (t,), (21,), l=(L,), t=T)
    if 32 <= o <= 55:
        if o == 46: return I(w, 'bad', 'ldmany', range(t, 32), u=(a,) if a else ())
        if o == 47: return I(w, 'bad', 'stmany', u=tuple(range(t, 32)) + ((a,) if a else ()))
        q = o & ~1
        if q in DL: return mem(w, t, a, -1, *DL[q], o & 1, 0, 'd', imm)
        return mem(w, t, a, -1, *DS[q], o & 1, 1, 'd', imm)
    if o == 58:
        x = w & 3; imm &= ~3
        return mem(w, t, a, -1, 4 if x == 2 else 8, 's' if x == 2 else 'z', x == 1, 0, 'ds', imm) if x < 3 else I(w, 'bad', 'ld')
    if o == 62: return mem(w, t, a, -1, 8, 'z', w & 3 == 1, 1, 'ds', imm & ~3) if w & 3 < 2 else I(w, 'bad', 'st')
    if o == 18: return I(w, 'bl', 'br', (LR,)) if rc else I(w, 'b', 'br')
    if o == 17: return I(w, 'sc', 'sc', u=(3, 4, 5, 6, 7, 8, 9, 10, 11))
    if o in (16, 19):
        x = w >> 1 & 1023; ctr = not t & 4; cr = not t & 16; U = ((96 + (a >> 2),) if cr else ()) + ((CTR,) if ctr else ()); D = (CTR,) if ctr else ()
        if o == 16: return I(w, 'bc', 'bc', D, u=U) if not rc else I(w, 'bad', 'bc', D + (LR,), u=U)
        if x == 16:
            if rc: return I(w, 'bad', 'blr', D, u=U + (LR,))
            return I(w, 'bclr' if ctr or cr else 'blr', 'blr', D, u=U + (LR,))
        if x == 528:
            if ctr or cr: return I(w, 'bad', 'bctr', D, u=U + (CTR,))
            return I(w, 'bctrl', 'bctr', (LR,), u=(CTR,)) if rc else I(w, 'bctr', 'bctr', u=(CTR,))
        if x == 0: return I(w, 'op', 'cr', (96 + (t >> 2),), u=(96 + (a >> 2),))
        if x == 150: return I(w, 'side', 'isync')
        if x in (33, 129, 193, 225, 257, 289, 417, 449): return I(w, 'op', 'cr', (96 + (t >> 2),), u=tuple(dict.fromkeys((96 + (t >> 2), 96 + (a >> 2), 96 + (b >> 2)))))
        return I(w, 'bad', 'cr')
    if o == 31:
        x = w >> 1 & 1023; y = x & 511
        if x in XL:
            s, ty, up = XL[x]; return mem(w, t, a, b, s, ty, up, 0, '', 0)
        if x in XS:
            s, ty, up = XS[x]; return mem(w, t, a, b, s, ty, up, 1, '', 0)
        A = ((a,), (16,), (True,)) if a else ((), (), ())
        if x in (6, 38): return I(w, 'op', 'lvs', (t + 64,), (21,), A[0] + (b,), A[1] + (11,), A[2] + (False,))
        if x in LOGIC:
            D = (a, CR0) if rc else (a,)
            if x == 444 and t == b and not rc: return I(w, 'op', 'fx', D, (16,), (t,), (21,), t=('copy',))
            if x == 316 and t == b and not rc: return I(w, 'op', 'fx', D, (16,), t=('li', 0))
            return I(w, 'op', 'fxrc' if rc else 'fx', D, (16,), (t, b), (21, 11), t=(LOGIC[x],))
        if x in (24, 536, 27, 539): return I(w, 'op', 'shift', (a, CR0) if rc else (a,), (16,), (t, b), (21, 11), l=(x in (24, 536), True))
        if x in (792, 794): return I(w, 'op', 'shift', (a, CA) + ((CR0,) if rc else ()), (16,), (t, b), (21, 11), l=(x == 792, True))
        if x == 824 or x >> 1 == 413: return I(w, 'op', 'srai', (a, CA) + ((CR0,) if rc else ()), (16,), (t,), (21,), l=(x == 824,))
        if x in (954, 922, 986, 26, 58): return I(w, 'op', 'fxrc' if rc else 'fx', (a, CR0) if rc else (a,), (16,), (t,), (21,), l=(x != 58,), t=('sx',) if x == 986 and not rc else ('ext', 8 if x == 954 else 16) if x in (954, 922) and not rc else None)
        if x in (0, 32): return I(w, 'op', 'cmp', (96 + (t >> 2),), (-1,), (a, b), (16, 11), l=(not t & 1,) * 2)
        if x in (235, 75, 11, 233, 73, 9, 491, 459, 489, 457): return I(w, 'op', {235: 'mullw', 75: 'mullw', 11: 'mullw', 491: 'divw', 459: 'divw', 489: 'divd', 457: 'divd'}.get(x, 'mulld'), (t, CR0) if rc else (t,), (21,), (a, b), (16, 11), l=(x in (235, 75, 11, 491, 459),) * 2)
        if x in (266, 40): return I(w, 'op', 'fxrc' if rc else 'fx', (t, CR0) if rc else (t,), (21,), (a, b), (16, 11), t=('add',) if x == 266 else ('sub',))
        if x in (10, 8): return I(w, 'op', 'fxrc' if rc else 'fx', (t, CA) + ((CR0,) if rc else ()), (21,), (a, b), (16, 11), t=('add',) if x == 10 else ('sub',))
        if x in (138, 136): return I(w, 'op', 'fxrc' if rc else 'fx', (t, CA) + ((CR0,) if rc else ()), (21,), (a, b, CA), (16, 11))
        if x in (202, 234, 200, 232): return I(w, 'op', 'fxrc' if rc else 'fx', (t, CA) + ((CR0,) if rc else ()), (21,), (a, CA), (16,))
        if x == 104: return I(w, 'op', 'fxrc' if rc else 'fx', (t, CR0) if rc else (t,), (21,), (a,), (16,), t=('neg',))
        if x == 19: return I(w, 'op', 'mfcr', (t,), (21,), u=tuple(range(96, 104)) if not w >> 20 & 1 else tuple(96 + i for i in range(8) if w >> 19 - i & 1))
        if x == 144: return I(w, 'op', 'mtcrf', tuple(96 + i for i in range(8) if w >> 19 - i & 1), (), (t,), (21,), l=(True,))
        if x == 339:
            s = b << 5 | a
            return I(w, 'op', 'mflr' if s == 8 else 'spr', (t,), (21,), u=(LR if s == 8 else CTR,)) if s in (8, 9) else I(w, 'bad', 'spr', (t,))
        if x == 467:
            s = b << 5 | a
            return I(w, 'op', 'mtlr', (LR if s == 8 else CTR,), (), (t,), (21,)) if s in (8, 9) else I(w, 'bad', 'spr', u=(t,))
        if x == 371: return I(w, 'side', 'spr', (t,), (21,))
        if x in (278, 246, 1014): return I(w, 'side', 'dcbz' if x == 1014 else 'dcbt', u=A[0] + (b,), sh=A[1] + (11,), z=A[2] + (False,))
        if x in (598, 854): return I(w, 'side', 'nop' if x == 598 and w >> 21 & 1 else 'sync')
        if x in (20, 84): return I(w, 'side', 'resv', (t,), (21,), A[0] + (b,), A[1] + (11,), A[2] + (False,))
        if x in (150, 214): return I(w, 'side', 'resv', (CR0,), (), (t,) + A[0] + (b,), (21,) + A[1] + (11,), (False,) + A[2] + (False,), (x == 150,))
        if x == 4 and t == 31: return I(w, 'trap', 'trap')
        if x in (4, 68): return I(w, 'bad', 'trap', u=(a, b))
        if x in (54, 86, 982): return I(w, 'bad', 'dcbt', u=A[0] + (b,))
        return I(w, 'bad', 'spr', u=range(107))
    if o in (59, 63):
        x5 = w >> 1 & 31; x = w >> 1 & 1023; D = (t + 32, CR1) if rc else (t + 32,); f = lambda *r: tuple(32 + i for i in r)
        if x5 in (18, 20, 21): return I(w, 'op', 'fdiv' if x5 == 18 else 'fp', D, (21,), f(a, b), (16, 11))
        if x5 == 25: return I(w, 'op', 'fp', D, (21,), f(a, c), (16, 6))
        if x5 in (28, 29, 30, 31) or x5 == 23 and o == 63: return I(w, 'op', 'fp', D, (21,), f(a, c, b), (16, 6, 11))
        if x5 == 22 or x5 == 24 and o == 59 or x5 == 26 and o == 63: return I(w, 'op', 'fsqrt' if x5 == 22 else 'fp', D, (21,), f(b), (11,))
        if o == 63:
            if x in (0, 32): return I(w, 'op', 'fcmp', (96 + (t >> 2),), (), f(a, b), (16, 11))
            if x == 72: return I(w, 'op', 'fmr', D, (21,), f(b), (11,), t=('copy',) if not rc else None)
            if x in (12, 14, 15, 814, 815, 846): return I(w, 'op', 'fp', D, (21,), f(b), (11,))
            if x in (40, 136, 264): return I(w, 'op', 'fmr', D, (21,), f(b), (11,))
            if x == 583: return I(w, 'bad', 'fpscr', f(t))
            if x == 711: return I(w, 'bad', 'fpscr', u=f(b))
            if x in (38, 70, 134): return I(w, 'bad', 'fpscr')
            if x == 64: return I(w, 'bad', 'fpscr', (96 + (t >> 2),))
        return I(w, 'bad', 'fpscr', u=range(107))
    if o == 4:
        x = w & 63; z = w & 2047; v = lambda *r: tuple(64 + i for i in r)
        if x >= 32:
            if x in (44,): return I(w, 'op', 'vp', v(t), (21,), v(a, b), (16, 11))
            if x in (42, 43, 46, 47, 32, 33, 34, 36, 37, 38, 39, 40, 41): return I(w, 'op', 'vs' if x == 42 else 'vp' if x == 43 else 'vf' if x in (46, 47) else 'vc', v(t), (21,), v(a, b, c), (16, 11, 6))
            return I(w, 'bad', 'vs', u=range(107))
        if x == 6: return I(w, 'op', 'vcmpr' if z >> 10 else 'vs', v(t) + ((CR6,) if z >> 10 else ()), (21,), v(a, b), (16, 11))
        if z == 1604: return I(w, 'bad', 'vs', u=v(b))
        if z == 1540: return I(w, 'bad', 'vs', v(t))
        if z in (780, 844, 908): return I(w, 'op', 'vp', v(t), (21,), t=('vsplti',))
        if z in VUN: return I(w, 'op', 'vf' if z in VF else 've' if z in VE else 'vp', v(t), (21,), v(b), (11,))
        if z == 1220 and a == b: return I(w, 'op', 'vs', v(t), (21,), t=('vzero',))
        if z == 1156 and a == b: return I(w, 'op', 'vs', v(t), (21,), v(a), (16,), t=('vcopy',))
        return I(w, 'op', 'vf' if z in VF else 'vp' if z in VP else 'vc' if x == 8 else 'vs', v(t), (21,), v(a, b), (16, 11))
    return I(w, 'bad', 'nop', u=range(107))


_C = {}


def dec(w):
    q = _C.get(w)
    if q is None: q = _C[w] = _dec(w)
    return q


def info(w):
    """older form: (defs, uses, kind, x) with x = (base, displacement or index register, size, form 'd' 'ds' 'x', value register, update) for loads and stores"""
    i = dec(w); k = {'ld': 'load', 'st': 'store', 'nop': 'op', 'bad': 'side', 'trap': 'side'}.get(i.k, i.k); x = None
    if i.m:
        ib, disp, ix, size, ty, iv, form = i.m; x = (i.u[ib] if ib >= 0 else 0, disp if form else i.u[ix], size, form or 'x', i.u[iv] if iv >= 0 else i.d[0], i.tie is not None)
    return i.d, i.u, k, x
