"""vals.py: value numbers for the rewriter (reopt.py): what every register holds at every place of a function.

Every value has a number. Two registers with the same number hold the same 64 bits. For every number we know
    b, o     value = value(b) + o  modulo 2^64      (b = itself and o = 0 when nothing is known; number 0 is the constant 0, so constants are b = 0)
    lb, lo_  the same for the low 32 bits:  value = low(lb) + lo_  modulo 2^32       (a zero or sign extension does not change it)
    lo, hi   the value as a signed 64 bit number lies between these two
Facts out of memory accesses: when the instruction  lwz r5,8(r3)  runs, 8 + r3 is an address that exists. Nothing is ever mapped below 10000 and above ffff8000 (hex), so r3 lies in
[10000 - 8, ffff8000 - 8): its upper 32 bits are zero. Such facts hold for the whole block, also in front of the access: when the block is entered all of it runs (calls end a block),
and with another value the original program would have been stopped by the access."""
from dec import dec, sx16
M32, M64 = 0xffffffff, (1 << 64) - 1
MIN, MAX = -(1 << 63), (1 << 63) - 1
FULL = (MIN, MAX); U32 = (0, M32); S32 = (-(1 << 31), (1 << 31) - 1)
LOWEST, HIGHEST = 0x10000, 0xffff8000                       # addresses that can be mapped
CLASSES = [(0, 0xff), (0, 0xffff), (0x8000, 0xffff7fff), (0, 0x7fffffff), U32, S32, FULL]     # ranges that are kept where ways join


def s64(x): x &= M64; return x - (1 << 64) if x >> 63 else x
def s32(x): x &= M32; return x - (1 << 32) if x >> 31 else x
def mask32(mb, me): return (M32 >> mb) & (M32 << (31 - me)) & M32 if mb <= me else ((M32 >> mb) | (M32 << (31 - me))) & M32


def widen(lo, hi, first=0):
    for c in CLASSES[first:]:
        if c[0] <= lo and hi <= c[1]: return c
    return FULL


class Vals:
    def __init__(s):
        s.b = [0]; s.o = [0]; s.lb = [0]; s.lo_ = [0]; s.lo = [0]; s.hi = [0]; s.zxof = [-1]; s.single = [True]; s.arg = [None]; s.key = {}

    def new(s, key, lo=MIN, hi=MAX, lb=None, lof=0, zxof=-1, single=False, arg=None):
        """an opaque value"""
        v = s.key.get(key) if key is not None else None
        if v is not None: return v
        v = len(s.b); s.b.append(v); s.o.append(0); s.lb.append(v if lb is None else lb); s.lo_.append(lof); s.lo.append(lo); s.hi.append(hi); s.zxof.append(zxof); s.single.append(single); s.arg.append(arg)
        if key is not None: s.key[key] = v
        return v

    def iv(s, v, F):
        """range of a value under the facts F {number: (lowest, highest)}. The ranges stored with the numbers hold everywhere, facts only on the way where they were found, so they are never stored."""
        lo, hi = s.lo[v], s.hi[v]; b = s.b[v]
        if b != v:
            if not b: return lo, hi
            l, h = s.iv(b, F); l += s.o[v]; h += s.o[v]
            if l >= MIN and h <= MAX: return max(lo, l), min(hi, h)
            return lo, hi
        q = F.get(v)
        if q: lo = max(lo, q[0]); hi = min(hi, q[1])
        a = s.arg[v]
        if a is not None and F:
            l, h = s.iv(a[1], F)
            if a[0] == '<': l <<= a[2]; h <<= a[2]
            else:
                l2, h2 = s.iv(a[2], F)
                if a[0] == '+': l += l2; h += h2
                else: l -= h2; h -= l2
            if l >= MIN and h <= MAX: lo = max(lo, l); hi = min(hi, h)
        return lo, hi

    def const(s, c): return s.plus(0, c)

    def plus(s, b, o):
        """value(b) + o, b = number of an opaque value (or 0)"""
        o = s64(o)
        if o == 0: return b
        k = (b, o); v = s.key.get(k)
        if v is not None: return v
        v = len(s.b); s.key[k] = v; s.b.append(b); s.o.append(o); s.lb.append(s.lb[b]); s.lo_.append((s.lo_[b] + o) & M32); lo, hi = s.lo[b] + o, s.hi[b] + o
        if lo < MIN or hi > MAX: lo, hi = FULL
        s.lo.append(lo); s.hi.append(hi); s.zxof.append(-1); s.single.append(False); s.arg.append(None); return v

    def addi(s, x, c): return s.plus(s.b[x], s.o[x] + c)

    def zx(s, x, F):
        lo, hi = s.iv(x, F)
        if lo >= 0 and hi <= M32: return x
        if not s.b[x]: return s.const(s.o[x] & M32)
        y = s.plus(s.lb[x], s32(s.lo_[x])); lo, hi = s.iv(y, F)
        if lo >= 0 and hi <= M32: return y                                      # same low 32 bits and upper ones zero
        return s.new(('z', s.lb[x], s.lo_[x]), 0, M32, s.lb[x], s.lo_[x], x)

    def sx(s, x, F):
        lo, hi = s.iv(x, F)
        if lo >= S32[0] and hi <= S32[1]: return x
        if not s.b[x]: return s.const(s32(s.o[x]))
        y = s.plus(s.lb[x], s32(s.lo_[x])); lo, hi = s.iv(y, F)
        if lo >= S32[0] and hi <= S32[1]: return y
        return s.new(('s', s.lb[x], s.lo_[x]), *S32, s.lb[x], s.lo_[x])

    def low2(s, op, a, oa, b, ob):
        """low 32 bits of a sum / difference of two bases"""
        if op == '+':
            if not a: return b, (oa + ob) & M32
            if not b: return a, (oa + ob) & M32
            k = ('l+', min(a, b), max(a, b)); o = oa + ob
        else:
            if not b: return a, (oa - ob) & M32
            if a == b: return 0, (oa - ob) & M32
            k = ('l-', a, b); o = oa - ob
        return s.new(k), o & M32

    def add(s, x, y):
        if not s.b[x]: return s.addi(y, s.o[x])
        if not s.b[y]: return s.addi(x, s.o[y])
        bx, by = s.b[x], s.b[y]; k = ('+', min(bx, by), max(bx, by)); v = s.key.get(k)
        if v is None:
            l, h = s.lo[bx] + s.lo[by], s.hi[bx] + s.hi[by]
            if l < MIN or h > MAX: l, h = FULL
            lb, lof = s.low2('+', s.lb[bx], s.lo_[bx], s.lb[by], s.lo_[by]); v = s.new(k, l, h, lb, lof, arg=('+', bx, by))
        return s.plus(v, s.o[x] + s.o[y])

    def sub(s, x, y):
        """x - y"""
        if not s.b[y]: return s.addi(x, -s.o[y])
        bx, by = s.b[x], s.b[y]
        if bx == by: return s.const(s.o[x] - s.o[y])
        k = ('-', bx, by); v = s.key.get(k)
        if v is None:
            l, h = s.lo[bx] - s.hi[by], s.hi[bx] - s.lo[by]
            if l < MIN or h > MAX: l, h = FULL
            lb, lof = s.low2('-', s.lb[bx], s.lo_[bx], s.lb[by], s.lo_[by]); v = s.new(k, l, h, lb, lof, arg=('-', bx, by))
        return s.plus(v, s.o[x] - s.o[y])

    def shl(s, x, n):
        if n == 0: return x
        b = s.b[x]
        if not b: return s.const(s.o[x] << n)
        k = ('<', b, n); v = s.key.get(k)
        if v is None:
            l, h = s.lo[b] << n, s.hi[b] << n
            if l < MIN or h > MAX: l, h = FULL
            if n >= 32: lb, lof = 0, 0
            elif s.lb[b]: lb = s.new(('l<', s.lb[b], n)); lof = s.lo_[b] << n & M32
            else: lb, lof = 0, s.lo_[b] << n & M32
            v = s.new(k, l, h, lb, lof, arg=('<', b, n))
        return s.plus(v, s.o[x] << n)

    def rlw(s, x, sh, mb, me, F):
        m = mask32(mb, me)
        if not s.b[x]:
            c = s.o[x] & M32; c = (c << sh | c >> 32 - sh) & M32
            return s.const(c & m) if mb <= me else s.new(None)
        if mb == 0 and me == 31 - sh: return s.zx(s.shl(x, sh), F)
        lo, hi = s.iv(x, F)
        if sh == 0 and me == 31 and lo >= 0 and hi <= m: return x
        if mb > me: return s.new(('r', sh, mb, me, x))                          # upper half is not zero then
        return s.new(('r', sh, mb, me, s.lb[x], s.lo_[x]), 0, m)


LOADRANGE = {(1, 'z'): (0, 255), (2, 'z'): (0, 65535), (4, 'z'): U32, (2, 's'): (-32768, 32767), (4, 's'): S32, (4, 'r'): U32, (2, 'r'): (0, 65535)}
_T = {}


def template(i):
    """the instruction word without its register numbers"""
    t = _T.get(i.w)
    if t is None:
        t = i.w
        for q in i.s + i.ds:
            if q >= 0: t &= ~(31 << q)
        if i.tie: t &= ~(31 << i.ds[i.tie[1]])
        _T[i.w] = t
    return t


def compute(V, i, u, F):
    """numbers of the results of a pure instruction i with operands u"""
    t = i.t
    if t is not None:
        k = t[0]
        if k == 'addi': r = V.addi(u[0], t[1])
        elif k == 'copy' or k == 'vcopy': r = u[0]
        elif k == 'zx': r = V.zx(u[0], F)
        elif k == 'li': r = V.const(t[1])
        elif k == 'add': r = V.add(u[0], u[1])
        elif k == 'sub': r = V.sub(u[1], u[0])
        elif k == 'shl': r = V.shl(u[0], t[1])
        elif k == 'sx': r = V.sx(u[0], F)
        elif k == 'rlw': r = V.rlw(u[0], t[1], t[2], t[3], F)
        elif k == 'ori': r = V.const(V.o[u[0]] | t[1]) if not V.b[u[0]] else V.new(('ori', t[1], u[0]), *orrange((V.lo[u[0]], V.hi[u[0]]), t[1]))
        elif k == 'mulli':
            q = sorted((V.lo[u[0]] * t[1], V.hi[u[0]] * t[1]))
            r = V.const(V.o[u[0]] * t[1]) if not V.b[u[0]] else V.new(('mulli', t[1], u[0]), *(q if q[0] >= MIN and q[1] <= MAX else FULL))
        elif k == 'neg': r = V.sub(0, u[0])
        elif k == 'ext':
            n = 1 << t[1] - 1; l, h = V.iv(u[0], F); r = u[0] if l >= -n and h < n else V.new(('ext', t[1], V.lb[u[0]], V.lo_[u[0]]), -n, n - 1)
        elif k == 'and64':
            m = (1 << 64 - t[1]) - 1; l, h = V.iv(u[0], F); r = u[0] if l >= 0 and h <= m or not t[1] else V.new(('and64', t[1], u[0]), 0, min(m, MAX))
        elif k == 'rldicl':
            q = V.key.get(('cat', u[0])) if t[1] == 32 and t[2] == 32 else None                 # upper half of a doubleword whose upper half was stored as a word
            r = q if q is not None else V.new(('rldicl', t[1], t[2], u[0]), *((0, (1 << 64 - t[2]) - 1) if t[2] else FULL))
        elif k == 'and':
            l, h, l2, h2 = V.lo[u[0]], V.hi[u[0]], V.lo[u[1]], V.hi[u[1]]; c = [x for x, y in ((h, l), (h2, l2)) if y >= 0]
            r = u[0] if u[0] == u[1] else V.new(('and', min(u), max(u)), *((0, min(c)) if c else FULL))
        elif k == 'vzero': r = V.new(('vzero',))
        elif k == 'vsplti': r = V.new(('vsplti', template(i)))
        elif k in ('or', 'xor'):
            l, h, l2, h2 = V.lo[u[0]], V.hi[u[0]], V.lo[u[1]], V.hi[u[1]]; r = V.new((k, min(u), max(u)), *((0, (1 << max(h, h2).bit_length()) - 1) if l >= 0 and l2 >= 0 else S32 if min(l, l2) >= S32[0] and max(h, h2) <= S32[1] else FULL))
        else: r = None
        if r is not None:
            if len(i.d) == 1: return (r,)
            q = (template(i),) + tuple(u); return (r,) + tuple(V.new(q + (j,)) for j in range(1, len(i.d)))
    q = (template(i),) + tuple(x if not l else (V.lb[x], V.lo_[x]) for x, l in zip(u, i.l)); d = i.d; c = i.c
    if len(d) == 1:
        lo, hi = MIN, MAX; w = i.w; o = w >> 26; one = False
        if o == 31:
            x = w >> 1 & 1023
            if x == 26: lo, hi = 0, 32
            elif x == 58: lo, hi = 0, 64
            elif x in (24, 536): lo, hi = U32
            elif x == 235: l, h, l2, h2 = V.lo[u[0]], V.hi[u[0]], V.lo[u[1]], V.hi[u[1]]; p = (l * l2, l * h2, h * l2, h * h2) if l >= S32[0] and h <= S32[1] and l2 >= S32[0] and h2 <= S32[1] else (-(1 << 62), 1 << 62); lo, hi = min(p), max(p)
        elif o == 59: one = True
        elif o == 63: x = w >> 1 & 1023; one = x == 12 or x in (40, 264, 136) and V.single[u[0]] or (w >> 1 & 31) == 23 and V.single[u[1]] and V.single[u[2]]
        return (V.new(q, lo, hi, single=one),)
    r = [V.new(q + (j,)) for j in range(len(d))]
    if c == 'srai' and len(d) == 2 and i.w >> 26 == 31 and (i.w >> 1 & 1023) == 824: n = i.w >> 11 & 31; V.lo[r[0]] = -(1 << 31 - n); V.hi[r[0]] = (1 << 31 - n) - 1
    if c == 'srai' and (i.w >> 2 & 511) == 413: n = i.w >> 11 & 31 | (i.w >> 1 & 1) << 5; V.lo[r[0]] = -(1 << 63 - n); V.hi[r[0]] = (1 << 63 - n) - 1
    return tuple(r)


def orrange(r, x): return (0, (1 << max(r[1], x).bit_length()) - 1) if r[0] >= 0 else FULL
