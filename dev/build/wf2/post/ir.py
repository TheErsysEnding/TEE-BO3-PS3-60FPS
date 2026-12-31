"""ir.py: pixel programs as lists of instructions that can be changed at random WITHOUT changing the result.
sem(prog) = what every component of the result is made of (numbered expressions); two programs with the same sem() calculate the same operations on the same numbers, so the bits are the same.
mutate(prog, rnd, regs) -> a program with the same sem(): other order, other registers, other components, operands swapped"""
import sys, random; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
from fx import OP, N, words, asm, text, SW
import struct
O = {n: i for i, n in enumerate(OP)}
COMP = {O[n] for n in ('MOV', 'MUL', 'ADD', 'MAD', 'MIN', 'MAX', 'SLT', 'SGE', 'SLE', 'SGT', 'SNE', 'SEQ', 'FRC', 'FLR', 'DDX', 'DDY', 'LRP') if n in O}; DOT = {O['DP3']: (3, 3, 0), O['DP4']: (4, 4, 0), O['DP2']: (2, 2, 0)}
if 'DP2A' in O: DOT[O['DP2A']] = (2, 2, 1)
SCAL = {O[n] for n in ('RCP', 'RSQ', 'EX2', 'LG2', 'COS', 'SIN') if n in O}; DIVS = {O[n] for n in ('DIV', 'DIVSQ') if n in O}; TEXS = {O[n] for n in ('TEX', 'TXL', 'TXP', 'TXB') if n in O}; NRMS = {O[n] for n in ('NRM',) if n in O}
COMMUT = {O[n] for n in ('MUL', 'ADD', 'MAD', 'MIN', 'MAX', 'DP3', 'DP4', 'DP2', 'DP2A', 'SNE', 'SEQ') if n in O}
class I:
    """one instruction: op, attributes of the result, up to three sources [type, register, half, (4 components), neg, abs, modifier]"""
    __slots__ = 'op pr sat sc tex attr persp dst half mask cc none cond cs src k'.split()
    def copy(s): t = I(); [setattr(t, x, getattr(s, x)) for x in s.__slots__]; t.src = [list(v) for v in s.src]; return t
def load(b):
    P = []
    for w, k in words(b)[0]:
        i = I(); i.op = w[0] >> 24 & 63; i.pr = w[0] >> 22 & 3; i.sat = w[0] >> 31; i.sc = w[2] >> 28 & 7; i.tex = w[0] >> 17 & 15; i.attr = w[0] >> 13 & 15; i.persp = w[3] >> 31; i.dst = w[0] >> 1 & 63; i.half = w[0] >> 7 & 1; i.mask = tuple(c for c in range(4) if w[0] >> 9 + c & 1); i.cc = w[0] >> 8 & 1; i.none = w[0] >> 30 & 1
        i.cond = w[1] >> 18 & 7; i.cs = tuple(w[1] >> 21 + 2 * c & 3 for c in range(4)); i.k = k; i.src = []
        for q in range(N[i.op]):
            v = w[1 + q]; i.src.append([v & 3, v >> 2 & 63, v >> 8 & 1, tuple(v >> 9 + 2 * c & 3 for c in range(4)), v >> 17 & 1, (w[1] >> 29, w[2] >> 18, w[3] >> 18)[q] & 1, w[2] >> 19 + 3 * q & 7])
        P.append(i)
    return P
def save(P):
    o = b''
    for n, i in enumerate(P):
        w = [i.op << 24 | i.pr << 22 | i.tex << 17 | sum(1 << 9 + c for c in i.mask) | i.cc << 8 | i.half << 7 | i.dst << 1 | i.none << 30 | i.sat << 31 | i.attr << 13 | (n == len(P) - 1), 0x1c800, 0x1c800, 0x1c800]; inp = 0
        for q, (t, r, h, s, ng, ab, md) in enumerate(i.src): w[1 + q] = w[1 + q] & ~0x3ffff | t | r << 2 | h << 8 | sum(c << 9 + 2 * j for j, c in enumerate(s)) | ng << 17; w[1] |= ab << 29 if q == 0 else 0; w[2] |= (ab << 18 if q == 1 else 0) | md << 19 + 3 * q; w[3] |= ab << 18 if q == 2 else 0; inp |= t == 1
        w[1] |= i.cond << 18 | sum(c << 21 + 2 * j for j, c in enumerate(i.cs)); w[2] |= i.sc << 28; w[3] |= (0x3fe00000 if inp else 0) | i.persp << 31; o += struct.pack('>4I', *[SW(x) for x in w]) + (i.k or b'')
    return o
def used(i, q):
    """positions of the swizzle of source q that count"""
    if i.op in COMP: return i.mask
    if i.op in DOT: return tuple(range(DOT[i.op][q]))
    if i.op in SCAL: return (0,)
    if i.op in DIVS: return i.mask if q == 0 else (0,)
    if i.op in NRMS: return (0, 1, 2)
    if i.op in TEXS: return (0, 1, 2) if i.tex == 1 and q == 0 else (0, 1) if q == 0 else (0,)      # unit 1 = the colour cube (3 coordinates), the others are flat pictures
    raise ValueError(OP[i.op])
class Bad(Exception): pass
def sem(P, out=('H', 0), tab=None):
    """numbers of the expressions in the result register, plus the set of the KILs; tab = common table of the expressions (dict)"""
    T = tab if tab is not None else {}; R = {}; CCv = [None] * 4; kil = []
    def num(x): return T.setdefault(x, len(T))
    def rd(h, r, c):
        v = R.get((h, r, c))
        if v is None: raise Bad('register not set (or destroyed by the other view)')
        return v
    for t, i in enumerate(P):
        S = []
        for q, (ty, r, h, s, ng, ab, md) in enumerate(i.src):
            u = used(i, q)
            def val(p, ty=ty, r=r, h=h, s=s, ng=ng, ab=ab, md=md):
                c = s[p]; v = rd(h, r, c) if ty == 0 else ('in', i.attr, i.persp, c) if ty == 1 else struct.unpack('>I', i.k[4 * c:4 * c + 4])[0] if ty == 2 else None
                if ty == 2: v = ('k', SW(v))
                return (v, ng, ab, md)
            S.append(val)
        wr = []; key = (OP[i.op], i.pr, i.sat, i.sc, 2 if i.none else i.half)
        def com(a): return tuple(sorted(a[:2], key=repr)) + tuple(a[2:]) if i.op in COMMUT and len(a) > 1 else tuple(a)
        if i.op == O['MOV'] and not i.sat and not i.sc and i.half and i.src[0][0] == 0 and i.src[0][2] and not any(i.src[0][4:]): res = {c: S[0](c)[0] for c in i.mask}      # half to half: the same number
        elif i.op in COMP: res = {c: num(key + com([v(c) for v in S])) for c in i.mask}
        elif i.op in DOT: x = num(key + (tuple(sorted(tuple(sorted((S[0](c), S[1](c)), key=repr)) for c in used(i, 0))),) + ((S[2](0),) if len(S) > 2 else ())); res = {c: x for c in i.mask}
        elif i.op in SCAL: x = num(key + (S[0](0),)); res = {c: x for c in i.mask}
        elif i.op in DIVS: res = {c: num(key + (S[0](c), S[1](0))) for c in i.mask}
        elif i.op in NRMS: a = tuple(S[0](c) for c in range(3)); res = {c: num(key + (a, c)) for c in i.mask}
        elif i.op in TEXS: a = tuple(S[0](c) for c in used(i, 0)) + tuple(S[1](0) for _ in S[1:]); res = {c: num(key + ('t%d' % i.tex, a, c)) for c in i.mask}
        else: raise ValueError(OP[i.op])
        if i.cond != 7:
            for c in i.mask:
                if CCv[i.cs[c]] is None: raise Bad('no condition')
                old = rd(i.half, i.dst, c) if not i.none else None; res[c] = num(('if', i.cond, CCv[i.cs[c]], res[c], old))
        if i.cc:
            for c in i.mask: CCv[c] = res[c]
        if not i.none:
            for c in i.mask:                                     # H(2n) lies in R(n).xy, H(2n+1) in R(n).zw: a write destroys the other view of that half
                if i.half: [R.pop((0, i.dst >> 1, k), None) for k in ((0, 1), (2, 3))[i.dst & 1]]
                else: [R.pop((1, 2 * i.dst + (c >> 1), k), None) for k in range(4)]
                R[i.half, i.dst, c] = res[c]
    h = out[0] == 'H'; return tuple(R.get((int(h), out[1], c)) for c in range(4))
def regs(P): return 1 + max([i.dst >> 1 if i.half else i.dst for i in P if not i.none] + [r >> 1 if h else r for i in P for t, r, h, *_ in i.src if t == 0] + [0])
def _reads(i, h, r): return [q for q, v in enumerate(i.src) if v[0] == 0 and v[1] == r and v[2] == h]
def m_move(P, R):
    n = len(P); a = R.randrange(n); b = max(0, min(n - 1, a + R.choice((-1, 1)) * (1 + int(R.expovariate(.35))))); x = P.pop(a); P.insert(b, x)
def m_swap(P, R):
    L = [i for i in P if i.op in COMMUT and len(i.src) > 1]
    if L: i = R.choice(L); i.src[0], i.src[1] = i.src[1], i.src[0]
def m_rename(P, R, mx):
    """another register for one value (from its first write to its last read)"""
    a = R.randrange(len(P)); i = P[a]
    if i.none: return
    h, r = i.half, i.dst; y = R.randrange(2 * mx if h else mx)
    if y == r: return
    e = [b for b in range(a + 1, len(P)) if _reads(P[b], h, r)]
    if not e: return
    e = R.choice(e[-3:]) if R.random() < .3 else e[-1]; i.dst = y
    for b in range(a + 1, e + 1):
        for q in _reads(P[b], h, r): P[b].src[q][1] = y
        if b < e and not P[b].none and P[b].half == h and P[b].dst == r: P[b].dst = y
def m_comp(P, R, mx):
    """a single component moves to another register and component"""
    L = [a for a, i in enumerate(P) if not i.none and len(i.mask) == 1 and i.cond == 7]
    if not L: return
    a = R.choice(L); i = P[a]; h, r, c = i.half, i.dst, i.mask[0]; y, d = R.randrange(2 * mx if h else mx), R.randrange(4)
    if (y, d) == (r, c): return
    for b in range(a + 1, len(P)):
        j = P[b]
        for q in _reads(j, h, r):
            u = used(j, q); s = j.src[q][3]
            if any(s[p] == c for p in u):
                if any(s[p] != c for p in u): return
                j.src[q][1] = y; j.src[q][3] = (d,) * 4
        if not j.none and j.half == h and j.dst == r and c in j.mask: break
    if i.op in COMP or i.op in DIVS:
        for q, v in enumerate(i.src):
            if i.op in DIVS and q: continue
            v[3] = (v[3][c],) * 4
    elif i.op in TEXS and d != c: return
    i.dst, i.mask = y, (d,)
def mutate(P, R, mx, out=('H', 0), want=None, tab=None, tries=400, moves=None):
    """random change with the same result; None when nothing was found"""
    for _ in range(tries):
        Q = [i.copy() for i in P]
        for _ in range(moves or R.choice((1, 1, 1, 2, 2, 3, 4))):
            z = R.random()
            if z < .55: m_move(Q, R)
            elif z < .72: m_rename(Q, R, mx)
            elif z < .9: m_comp(Q, R, mx)
            else: m_swap(Q, R)
        try:
            if regs(Q) <= mx and sem(Q, out, tab) == want:
                b = save(Q)
                if b != save(P): return Q
        except Bad: pass
    return None
if __name__ == '__main__':
    import pbsets, time
    for a in (pbsets.FX, pbsets.CC, pbsets.FZ):
        o = pbsets.orig(a, pbsets.LEN[a]); o = o[:words(o)[1]]; P = load(o); print('%x' % a, len(P), 'read and written the same:', text(save(P)) == text(o), 'registers', regs(P), 'sem', sem(P, ('R', 0) if a == pbsets.FZ else ('H', 0)))
    for n, w in pbsets.SETS['all1']():
        T = {}
        for a, d in w:
            o = pbsets.orig(a, pbsets.LEN[a]); out = ('R', 0) if a == pbsets.FZ else ('H', 0); s0 = sem(load(o[:words(o)[1]]), out, T); s1 = sem(load(d[:words(d)[1]]), out, T); print('%-60s %x same operations as the original: %s' % (n[:60], a, s0 == s1))
    P = load(asm(pbsets.FXA)); T = {}; w = sem(P, tab=T); print('registers', regs(P)); R = random.Random(1); t = time.time(); n = 0; Q = P
    for _ in range(200):
        q = mutate(Q, R, 5, want=w, tab=T)
        if q: Q = q; n += 1
    print(n, 'changes in %.1f s' % (time.time() - t)); print('\n'.join(text(save(Q))))
