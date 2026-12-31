"""Second step for the figure programs: the rows of the bone matrix are used directly (dot products) instead of turned around first, and the object matrix,
which for figures is always a pure shift, is only added.  level3(program, constants) -> (words, constants, how many instructions)
vpopt3.py stat | vpopt3.py show addr"""
import sys, struct, re, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from vpopt import *; from vpdis import VO, SO
b = lambda v, s, n: v >> s & (1 << n) - 1
class In:
    """one instruction, taken apart"""
    def __init__(s, w):
        d0, d1, d2, d3 = s.w = w; s.vo, s.so, s.vt, s.st, s.dst = b(d1, 22, 5), b(d1, 27, 5), b(d0, 15, 6), b(d3, 7, 6), b(d3, 2, 5); s.vres = b(d0, 30, 1); s.cond = b(d0, 13, 1); s.cc = b(d0, 14, 1) | b(d0, 29, 1); s.ci, s.inp, s.ix = b(d1, 12, 10), b(d1, 8, 4), b(d3, 1, 1)
        s.vm = b(d3, 13, 4); s.sm = b(d3, 17, 4); s.src = [b(d1, 0, 8) << 9 | b(d2, 23, 9), b(d2, 6, 17), b(d2, 0, 6) << 11 | b(d3, 21, 11)]; s.ab = b(d0, 21, 3)      # masks: bit 3 = x ... bit 0 = w
    def operands(s):
        """[(number, components read by the vector part)], [(number, components read by the scalar part)]"""
        n = {0: [], 1: [0], 2: [0, 1], 3: [0, 2], 4: [0, 1, 2], 13: [0], 14: [0], 15: [0], 17: [], 21: [], 22: [0], 25: [0]}.get(s.vo, [0, 1]); own = [k for k in range(4) if s.vm >> 3 - k & 1]
        V = [(k, {5: [0, 1, 2], 6: [0, 1, 2] if k == 0 else [0, 1, 2, 3], 7: [0, 1, 2, 3], 25: [0, 1, 2, 3]}.get(s.vo, own)) for k in n]
        return V, [(2, [0])] if s.so else []
sw = lambda v, k: v >> 14 - 2 * k & 3
ZERO, ONE = ('0',), ('1',)
OPT = set()                                                                        # noco = no paired MOV, nomat = object matrix as before, up8 = only other register numbers
def tail(p, C, M, F, one):
    """the part behind the bone part, rewritten. M = registers of the original (rows a, b, c, position), F = the new ones. Returns the new words"""
    A = {M['a']: 0, M['b']: 1, M['c']: 2, M['pos']: 3}; T = {}; D = {}; I = [In(w) for w in p[99:]]
    for r, n in A.items():
        for j in range(4): T[r, j] = ('R', n, j) if n < 3 else ('V', 'P', j); D[r, j] = -1
    def val(i, k, c):
        """what operand k holds in component c"""
        v = i.src[k]; t = v & 3; j = sw(v, c)
        if v >> 16 or i.ab >> k & 1: return None
        if t == 1: return T.get((v >> 2 & 63, j))
        if t == 2: return ('V', i.inp, j)
        if t == 3 and not i.ix:
            if 376 <= i.ci < 380: return ('C', i.ci - 376, j)
            x = C.get(4 * i.ci + j); return ZERO if x in (0, 0x80000000) else ONE if x == 0x3f800000 else None
    full = lambda t, s=None: t and t[0] == 'S' and t[2] == (15 if t[1] == 'P' else 7)
    def prod(x, y, c):
        """vector component times matrix element -> partial sum"""
        for x, y in ((x, y), (y, x)):
            if not x or not y: continue
            if x[0] == 'V' and y[0] == 'R' and y[1] == c and x[2] == y[2] and x[2] < 3: return ('S', x[1], 1 << x[2])
            if 'nomat' not in OPT and full(x) and y[0] == 'C' and y[2] == c and x[3] == y[1]: return ('W', x[1], 1 << y[1])
            if 'nomat' not in OPT and (x == ('V', 'P', 3) or x == ONE) and y == ('C', 3, c): return ('W', 'P', 8)
        return None
    def plus(s, z, c): return (s[0], s[1], s[2] | z[2]) if s and z and z[0] == s[0] and z[1] == s[1] and not z[2] & s[2] and z[3] == c else None
    R = {}                                                                         # instruction -> (kind, source) = computed directly
    for n, i in enumerate(I):
        new = {}
        for c in range(4):
            if not i.vm >> 3 - c & 1 or i.vt == 63 and not i.vres: continue
            t = None; o = VO[i.vo]
            if not i.cond and not b(i.w[0], 26, 1):
                if o == 'MOV': t = val(i, 0, c)
                elif o == 'MUL': t = prod(val(i, 0, c), val(i, 1, c), c); t = t and t + (c,)
                elif o == 'MAD': t = plus(prod(val(i, 0, c), val(i, 1, c), c), val(i, 2, c), c); t = t and t + (c,)
                elif o == 'ADD':
                    x, y = val(i, 0, c), val(i, 2, c); x, y = (y, x) if x == ZERO or x and x[0] == 'R' else (x, y)
                    if y == ZERO: t = x
                    elif x and x[0] == 'S' and x[1:3] == ('P', 7) and y == ('R', c, 3): t = ('S', 'P', 15, c)
            new[c] = t
        if len(new) >= 3 and all(c in new for c in range(3)):
            q = {t and t[:3] + (t[-1] == c,) for c, t in new.items()}
            if len(q) == 1:
                t = q.pop()
                if t and t[0] in 'SW' and t[3] and t[2] == (15 if t[1] == 'P' else 7) and (3 not in new or t[:2] == ('W', 'P')) and VO[i.vo] != 'MOV': R[n] = (t[0], t[1], 3 in new)
        if i.vt != 63 and VO[i.vo] != 'ARL':
            for c, t in new.items(): T[i.vt, c] = t; D[i.vt, c] = n
        if i.so and i.st != 63:
            for c in range(4):
                if i.sm >> 3 - c & 1: T[i.st, c] = None; D[i.st, c] = n
        i.defs = None
    # which value every operand reads (from the bone part = -1); needed for the new names
    D = {(r, j): -1 for r in A for j in range(4)}
    for i in I:
        i.live = {}
        for part in i.operands():
            for k, cs in part:
                if i.src[k] & 3 == 1: r = i.src[k] >> 2 & 63; i.live.setdefault(k, set()).update(D.get((r, sw(i.src[k], c)), None) for c in cs)
        for m, t in ((i.vm, i.vt if VO[i.vo] != 'ARL' and i.vo else 63), (i.sm, i.st if i.so else 63)):
            for c in range(4):
                if t != 63 and m >> 3 - c & 1: D[t, c] = 0
    # dead code, from the end
    L = set(); keep = {}
    for n in range(len(I) - 1, -1, -1):
        i = I[n]; V, S = i.operands(); vd = {(i.vt, c) for c in range(4) if i.vm >> 3 - c & 1} if i.vt != 63 and VO[i.vo] != 'ARL' else set(); sd = {(i.st, c) for c in range(4) if i.sm >> 3 - c & 1} if i.st != 63 else set()
        va = bool(i.vo) and (bool(vd & L) or i.vres and i.dst < 31 or i.cc or VO[i.vo] == 'ARL'); sa = bool(i.so) and (bool(sd & L) or not i.vres and i.dst < 31 or i.st == 63)
        if va and not i.cond: L -= vd
        if sa and not i.cond: L -= sd
        keep[n] = (va, sa)
        if n in R and va:
            if type(R[n][1]) is int: pass                                          # reads only the vertex and the rows
        elif va: L |= {(i.src[k] >> 2 & 63, sw(i.src[k], c)) for k, cs in V if i.src[k] & 3 == 1 for c in cs}
        if sa: L |= {(i.src[k] >> 2 & 63, sw(i.src[k], c)) for k, cs in S if i.src[k] & 3 == 1 for c in cs}
        if va and i.cond: L |= vd
    O = []; tr = {r: F[n] for r, n in A.items()}
    def reg(n, comp='xyzx'): return 1 | n << 2 | swz(comp)
    from vpasm import swz
    for n, i in enumerate(I):
        va, sa = keep[n]
        if not va and not sa: continue
        if n in R and va:
            if sa or i.so: raise NoMatch('Skalarteil am Ergebnis')
            kind, s, w4 = R[n]; d0, d1, d2, d3 = i.w; pos = s == 'P'; op = 'DPH' if pos else 'DP3'; dst = 'R%d' % i.vt; two = kind == 'W' and pos
            if two and (i.vres or i.vt == 63): raise NoMatch('Lage geht direkt hinaus')
            for c in range(3):
                t = '%s %s.%s, %s, R%d' % (op, dst, X[c], 'R%d.xyzx' % F[3] if pos else 'v.%s.xyzx' % __import__('vpdis').IN[s], F[c]) + ('' if pos else '.xyzx')
                if i.vres or i.vt == 63: raise NoMatch('Richtung geht direkt hinaus')
                if c == 0 and w4 and 'noco' in OPT: O.append(asm('MOV %s.w, %s' % (dst, one)))
                elif c == 0 and w4: t += ' ; MOV %s.w, %s' % (dst, one)
                O.append(asm(t))
            if two: O.append(asm('ADD %s.xyz, %s.xyzx, c[379].xyzx' % (dst, dst)))
            continue
        d0, d1, d2, d3 = i.w; src = list(i.src)
        for k, defs in i.live.items():
            if -1 in defs:
                if defs != {-1}: raise NoMatch('gemischte Quelle')
                r = src[k] >> 2 & 63; src[k] = src[k] & ~0xfc | tr[r] << 2
            if None in defs: raise NoMatch('unbekanntes Register')
        if not va and i.vo:                                                        # only the scalar part is still needed
            d0 = d0 & ~(63 << 15 | 1 << 30 | 1 << 14 | 1 << 29) | 63 << 15 | (0 if not i.vres else 0); d1 &= ~(31 << 22); d3 &= ~(15 << 13)
            if i.vres: d3 |= 31 << 2
        if not sa and i.so: d1 &= ~(31 << 27); d3 = d3 & ~(15 << 17) | 63 << 7
        d1 = d1 & ~0xff | src[0] >> 9; d2 = (src[0] & 0x1ff) << 23 | src[1] << 6 | src[2] >> 11; d3 = d3 & 0x1fffff & ~1 | (src[2] & 0x7ff) << 21; O.append((d0, d1, d2, d3))
    O[-1] = O[-1][:3] + (O[-1][3] | 1,); return O
def rename(p, d):
    """all registers moved up by d"""
    O = []
    for w in p:
        i = In(w); d0, d1, d2, d3 = w; src = [v + (d << 2) if v & 3 == 1 and not (k == 2 and i.so in (9, 17)) else v for k, v in enumerate(i.src)]
        if i.vt != 63 and VO[i.vo] != 'ARL' and i.vo: d0 = d0 & ~(63 << 15) | i.vt + d << 15
        if i.so and i.st != 63: d3 = d3 & ~(63 << 7) | i.st + d << 7
        O.append((d0, d1 & ~0xff | src[0] >> 9, (src[0] & 0x1ff) << 23 | src[1] << 6 | src[2] >> 11, d3 & 0x1fffff | (src[2] & 0x7ff) << 21))
    return O
def level3(p, C):
    W, N, O = level2(p, C)
    if 'up8' in OPT: return rename(W, 8), N, [8, 9, 10, 11]
    W, N, O = level2(p, C); I = ins(p); M = match(p, C)
    if any(t[2] is not None for t in I[99:]): raise NoMatch('Sprung hinter dem Knochenteil')
    U = used(I); F = [r for r in range(32) if r not in U][:4]
    if len(F) < 4: raise NoMatch('Register')
    tr = {M['a']: F[0], M['b']: F[1], M['c']: F[2], M['pos']: F[3]}; head = []
    for w in W[:47]:                                                               # the bone part writes into fresh registers
        i = In(w); d0, d1, d2, d3 = w; src = [v & ~0xfc | tr.get(v >> 2 & 63, v >> 2 & 63) << 2 if v & 3 == 1 else v for v in i.src]
        if VO[i.vo] != 'ARL' and i.vt in tr: d0 = d0 & ~(63 << 15) | tr[i.vt] << 15
        if i.so in (9, 17): src[2] = i.src[2]                                      # the jump target lies in the third operand
        head.append((d0, d1 & ~0xff | src[0] >> 9, (src[0] & 0x1ff) << 23 | src[1] << 6 | src[2] >> 11, d3 & 0x1fffff | (src[2] & 0x7ff) << 21))
    return head + tail(p, N, M, F, M['one']), N, F
if __name__ == '__main__':
    P = load(); T = {a: q for a, q in P.items() if any(w[1] >> 22 & 31 == 25 for w in q[0])}
    if sys.argv[1] == 'stat':
        ok = 0; S = collections.Counter()
        for a, q in sorted(T.items()):
            try: W, N, F = level3(q[0], q[1]); ok += 1; S[len(q[0]), len(q[0]) - 52, len(W)] += 1
            except NoMatch as x: print('%x %d Befehle: %s' % (a, len(q[0]), x))
        print(ok, 'von', len(T), '(Original, Stufe 2, Stufe 3):', sorted(S))
    else:
        q = T[int(sys.argv[2], 16)]; W, N, F = level3(q[0], q[1]); print(F); print('\n'.join('%3d %s' % (n, dec(w)[0]) for n, w in enumerate(W)))
