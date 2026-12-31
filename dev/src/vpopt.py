"""Shorter vertex programs for the figures (prototype of the later patch): the skinning part reads the bones from constants instead of a texture
vpopt.py show addr level | vpopt.py stat"""
import sys, struct, re; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from vpdis import dec, X, OUT
from vpasm import asm
from vpheap import load, parse, norm
f32 = lambda v: struct.unpack('>f', struct.pack('>I', v))[0]
NOP = (0x001f9c6c, 0x0000000d, 0x8106c083, 0x60401ffc)        # neither vector nor scalar part
class NoMatch(Exception): pass
C0 = lambda q, k: q[1][k]
def ins(p):
    """[(text, end, branch target or None)]"""
    O = []
    for w in p:
        t, en = dec(w); b = ((w[2] & 63) << 3 | w[3] >> 29) if w[1] >> 27 & 31 in (8, 9, 10, 11, 17, 18) else None; O.append([t, en, b, w])
    return O
def constval(C, t):
    m = re.match(r'c\[(\d+)\]\.([xyzw])$', t); return f32(C[int(m.group(1)) * 4 + X.index(m.group(2))])
def find(C, v):
    for k, x in C.items():
        if abs(f32(x) - v) < 1e-9: return 'c[%d].%s' % (k >> 2, X[k & 3])
    raise NoMatch('Konstante %g fehlt' % v)
def match(p, C):
    """checks the skinning part (instructions 0..98) and returns the registers with the rows a, b, c and the position"""
    I = ins(p); T = [i[0] for i in I]
    if len(p) < 100 or sum('TXL' in t for t in T[:99]) != 15 or any('TXL' in t for t in T[99:]): raise NoMatch('kein Knochenteil')
    if [k for k, i in enumerate(I) if i[2] is not None] != [17, 38, 46, 64, 82] or [I[k][2] for k in (17, 38, 46, 64, 82)] != [39, 99, 63, 81, 99]: raise NoMatch('Spruenge anders')
    g = lambda r, t: (re.match(r, t) or (_ for _ in ()).throw(NoMatch(t))).groups()
    x3, half = g(r'MAD R\d+\.x, v\.t7\.x, (c\[\d+\]\.\w), (c\[\d+\]\.\w)$', T[3])
    if constval(C, x3) != 3 or constval(C, half) != .5: raise NoMatch('Zeiger')
    b, c = g(r'MAD R\d+\.xy, v\.t7\.x, R\d+\.z, c\[(\d+)\]\.([xyzw])', T[5]); k = 4 * int(b) + X.index(c)
    if [f32(C[k]), f32(C[k + 1])] != [1.5, 2.5]: raise NoMatch('Zeilen')
    pos, = g(r'MAD R(\d+)\.xyz, v\.pos\.xyzx, c\[392\]\.w, c\[392\]\.xyzx$', T[13]); one, = g(r'MOV R%s\.w, (c\[\d+\]\.\w)$' % pos, T[14])
    if constval(C, one) != 1: raise NoMatch('w')
    a, = g(r'MAD R(\d+), v\.t6\.w, R\d+, R\1$', T[96]); r2, = g(r'MAD R(\d+), v\.t6\.w, R\d+, R\1$', T[97]); r1, = g(r'MAD R(\d+), v\.t6\.w, R\d+, R\1$', T[98])
    return dict(a=int(a), b=int(r2), c=int(r1), pos=int(pos), x3=x3, one=one)
def used(I): return {int(r) for i in I for r in re.findall(r'\bR(\d+)', i[0])}
def level1(p, C, base=0):
    M = match(p, C); I = ins(p); a, b, c, r = M['a'], M['b'], M['c'], M['pos']; t = r
    O = ['MUL R%d, v.t7, %s' % (t, M['x3']), 'ARL A0, R%d' % t]
    # rows: a at +0 (u + .5), b at +1 (u + 1.5), c at +2 (u + 2.5); the text order in the original is a, then the one read with b, then c
    for k, x in enumerate(X):
        for row, reg in ((0, a), (1, b), (2, c)): O.append(('MUL R%d, v.t6.%s, c[A0.%s+%d]' % (reg, x, x, base + row)) if not k else 'MAD R%d, v.t6.%s, c[A0.%s+%d], R%d' % (reg, x, x, base + row, reg))
    O += ['MAD R%d.xyz, v.pos.xyzx, c[392].w, c[392].xyzx' % r, 'MOV R%d.w, %s' % (r, M['one'])]
    return O + [i[0] for i in I[99:]], M
def brb(w, index, true, target):
    """adds 'jump to target if branch bit index is true/false' to an instruction without scalar part"""
    d0, d1, d2, d3 = w; assert not d1 >> 27 and not d3 >> 7 & 63 ^ 63 and d1 >> 22 & 31 in (0, 1, 2)   # the target lies in the bits of the third operand
    return d0, d1 | 17 << 27, d2 & ~63 | target >> 3, d3 & 0x7fffff & ~(1 << 22) | 1 << 22 | (target & 7) << 29 | true << 28 | index << 23
def bri(w, target):
    """adds an unconditional jump to an instruction without scalar part and without third operand"""
    d0, d1, d2, d3 = w; assert not d1 >> 27 and not d3 >> 7 & 63 ^ 63 and d1 >> 22 & 31 in (0, 1, 2)
    return d0, d1 | 9 << 27, d2 & ~63 | target >> 3, d3 & 0x7fffff | 1 << 22 | (target & 7) << 29
def level2(p, C):
    """both ways in one program: branch bit 1 set = bones in the constants 0.., otherwise from the texture as before; returns words, changed constants
    (only the kind of jump the game itself uses: taken if the bit is 0)"""
    M = match(p, C); I = ins(p); T = [i[0] for i in I]; a, b, c, r = M['a'], M['b'], M['c'], M['pos']; F = sorted(used(I[:99]) - {a, b, c, r}); assert len(F) >= 4, F; q, u, v, w = F[:4]
    x3, half = re.match(r'MAD R\d+\.x, v\.t7\.x, (c\[\d+\]\.\w), (c\[\d+\]\.\w)$', T[3]).groups()
    cb, cc = re.match(r'MAD R\d+\.xy, v\.t7\.x, R\d+\.z, c\[(\d+)\]\.([xyzw])', T[5]).groups(); k = 4 * int(cb); j = X.index(cc); N = dict(C); s = 1 / 1024.
    rest = ' '.join(T[99:])
    for t in re.findall(r'c\[%s\]\.([xyzw]+)' % cb, rest):
        if X[j] in t or X[j + 1] in t: raise NoMatch('Zeilenkonstante wird noch gebraucht')
    if re.search(r'c\[%s\](?!\.)' % cb, rest): raise NoMatch('Zeilenkonstante wird ganz gebraucht')
    i32 = lambda f: struct.unpack('>I', struct.pack('>f', f))[0]
    if j == 1 and abs(f32(C[k]) - s) < 1e-9: N[k + 1] = 0; N[k + 2] = i32(2 * s); scale, off = 'x', 'yxzz'       # (s, 0, 2s, .)
    elif j == 1 and C[k] == 0: N[k + 1] = i32(s); N[k + 2] = i32(2 * s); scale, off = 'y', 'xyzz'                 # (0, s, 2s, .)
    else: raise NoMatch('Zeilenkonstante anders')
    zero = re.match(r'MOV R\d+\.y, (c\[\d+\]\.\w)$', T[0]).group(1)                  # the zero the original uses itself
    if constval(C, zero) != 0: raise NoMatch('Null')
    one = 'MOV R%d.w, %s' % (r, M['one']); O = ['MUL R%d, v.t7, %s' % (r, x3), 'ARL A0, R%d' % r]
    for n, y in enumerate(X):
        for row, reg in ((0, a), (1, b), (2, c)): O.append(('MUL R%d, v.t6.%s, c[A0.%s+%d]' % (reg, y, y, row)) if not n else 'MAD R%d, v.t6.%s, c[A0.%s+%d], R%d' % (reg, y, y, row, reg))
    O.append(one); n1 = len(O); O += ['ADD R%d, R%d, %s' % (r, r, half), 'MOV R%d.w, %s' % (q, zero)]
    for n, y in enumerate(X):
        O += ['MAD R%d.xyz, R%d.%s, c[%s].%s, c[%s].%s' % (q, r, y, cb, scale, cb, off), 'TXL R%d, R%d.xxxw' % (u, q), 'TXL R%d, R%d.yyyw' % (v, q), 'TXL R%d, R%d.zzzw' % (w, q)]
        O += [('MUL R%d, v.t6.%s, R%d' % (d, y, e)) if not n else 'MAD R%d, v.t6.%s, R%d, R%d' % (d, y, e, d) for d, e in ((a, u), (b, v), (c, w))]
    O.append(one); n2 = len(O); O.append('MAD R%d.xyz, v.pos.xyzx, c[392].w, c[392].xyzx' % r)
    W = [asm(t) for t in O]; W[0] = brb(W[0], 1, 0, n1); W[n1 - 1] = bri(W[n1 - 1], n2)
    R = []; d = len(W) - 99                                                        # branches behind the bone part move along
    for t in I[99:]:
        w_ = t[3]
        if t[2] is not None: n = t[2] + d; w_ = (w_[0], w_[1], w_[2] & ~63 | n >> 3, w_[3] & 0x1fffffff | (n & 7) << 29)
        R.append(w_)
    return W + R, N, O
def block2(W, N, raw):
    """new block in the size of the old one: program, changed constants, return; the rest is filled with empty commands behind the return"""
    F = [x for t in W for x in t]; B = block(F, raw); i = B.index(0x1efc | (13 << 18)) if (0x1efc | 13 << 18) in B else None
    j = 3
    while j < len(B):                                                              # find the constants behind the program and write the changed ones
        c = B[j] >> 18 & 0x7ff; me = B[j] & 0xfffc
        if B[j] == 0x20000: break
        if me == 0x1efc:
            for n in range(1, c): B[j + 1 + n] = N[B[j + 1] * 4 + n - 1]
        j += 1 + c
    assert B[-1] == 0x20000 and 4 * len(B) <= len(raw); n = len(raw) // 4 - len(B)
    return B + [0] * (n - 1) + [0x20000] * (n > 0)                                 # a second return at the old end: the chip never runs past the block
def rows_ok(p, C):
    """which row lands in which register: follow the coordinates of the first three reads"""
    T = [i[0] for i in ins(p)]; return T[3:18]
def collapse(O):
    """same work, but every vertex lands on one point (timing test)"""
    k = [i for i, t in enumerate(O) if 'HPOS' in t]; assert len(k) == 1 and ' ; ' not in O[k[0]], [O[i] for i in k]; O = list(O); O[k[0]] = re.sub(r'^\w+ HPOS, .*', 'MOV HPOS, c[467].y', O[k[0]]); return O
def words(O):
    W = []
    for i, t in enumerate(O): W += asm(t, 1 if i == len(O) - 1 else 0)
    return W
def block(W, raw):
    """program words + the original's tail (attribute mask, constants, return)"""
    B = [0x81e9c, 0, 0]
    for i in range(0, len(W), 32): B += [len(W[i:i + 32]) << 18 | 0xb80] + W[i:i + 32]
    n = len(raw) // 4; R = struct.unpack('>%dI' % n, raw); i = 0
    while i < n:                                     # skip the original's program words
        c = R[i] >> 18 & 0x7ff; me = R[i] & 0xfffc
        if R[i] == 0x20000 or not (me == 0x1e9c or 0xb80 <= me < 0xc00): break
        i += 1 + c
    return B + list(R[i:])
if __name__ == '__main__':
    P = load(); T = {a: q for a, q in P.items() if any(w[1] >> 22 & 31 == 25 for w in q[0])}
    if sys.argv[1] == 'stat':
        ok = 0
        for a, q in sorted(T.items()):
            try: O, M = level1(q[0], q[1]); words(O); ok += 1
            except NoMatch as x: print('%x %d Befehle: %s' % (a, len(q[0]), x))
        print(ok, 'von', len(T), 'umgeschrieben'); ok = 0; L = []
        for a, q in sorted(T.items()):
            try: W, N, O = level2(q[0], q[1]); B = block2(W, N, q[3]); ok += 1; L.append((len(q[0]), len(W))); r = parse(struct.pack('>%dI' % len(B), *B), 0); assert r[0] == [tuple(x) for x in W] and {k: v for k, v in r[1].items() if q[1][k] != v}.keys() <= {k for k in N if N[k] != C0(q, k)}
            except NoMatch as x: print('%x %d Befehle: %s' % (a, len(q[0]), x))
        print('beide Wege:', ok, 'von', len(T), sorted(set(L)))
    else:
        q = T[int(sys.argv[2], 16)]; O, M = level1(q[0], q[1]); print(M); print('\n'.join('%3d %s' % t for t in enumerate(O))); print(len(q[0]), '->', len(O))
