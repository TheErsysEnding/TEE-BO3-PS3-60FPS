"""fx.py: pixel programs as text and back.  text(bytes) -> list of lines (form of src/fpdis.py, plus ' @n' = read of an input without perspective correction), asm(text or list) -> bytes.
fnv(bytes) = hash that the simulator uses, sem(bytes) -> what every output component is made of (nested tuples; two programs with the same sem() give the same bits)"""
import sys, struct, re; sys.path.insert(0, '@BO3@/src')
from fpdis import OP, IN, X, N
import fpdis
SW = lambda x: x >> 16 | (x & 0xffff) << 16
CO = ['FL', 'LT', 'EQ', 'LE', 'GT', 'NE', 'GE', 'TR']; SCN = {'x2': 1, 'x4': 2, 'x8': 3, 'd2': 5, 'd4': 6, 'd8': 7}
def words(b):
    """[(4 words, constant bytes or None)]"""
    O, o = [], 0
    while o + 16 <= len(b):
        w = [SW(x) for x in struct.unpack_from('>4I', b, o)]; o += 16; op = w[0] >> 24 & 63; k = None
        if any(v & 3 == 2 for v in w[1:1 + max(1, N[op])]): k = b[o:o + 16]; o += 16
        O.append((w, k))
        if w[0] & 1: break
    return O, o
def text(b):
    L = fpdis.dec(b)[0]; W = words(b)[0]; assert len(L) == len(W); r = []
    for s, (w, k) in zip(L, W):
        s = s[4:] if s[3] == ' ' else s.strip().split(' ', 1)[1]
        mk = ''.join(X[i] for i in range(4) if w[0] >> 9 + i & 1)
        if w[0] >> 30 & 1 and w[0] >> 24 & 63 not in (0, 61, 62) and mk != 'xyzw': s = s.replace(' -,', ' -.%s,' % mk, 1)
        if w[2] >> 19 & 511: s += ' @m%x' % (w[2] >> 19 & 511)                    # three bits per source, 5 = value taken as fixed point
        if any(v & 3 == 1 for v in w[1:1 + max(1, N[w[0] >> 24 & 63])]) and w[3] >> 31: s += ' @n'
        if k:                                                    # exact numbers instead of the rounded ones
            q = [struct.unpack('>f', struct.pack('>I', SW(x)))[0] for x in struct.unpack('>4I', k)]; s = re.sub(r'\{[^}]*\}', '{' + ', '.join(repr(x) for x in q) + '}', s)
        r.append(s)
    return r
def _src(s, K):
    neg = s[0] == '-'; s = s[1:] if neg else s; ab = s[0] == '|'; s = s.strip('|'); m = re.fullmatch(r'(\{[^}]*\}|f\[\w+\]|[RH]\d+)(?:\.(\w+))?', s); assert m, s
    r, sw = m[1], m[2] or 'xyzw'; sw = sw * 4 if len(sw) == 1 else sw + sw[-1] * (4 - len(sw)); v = sum(X.index(c) << 9 + 2 * i for i, c in enumerate(sw)) | neg << 17; at = None
    if r[0] == '{': k = tuple(float(x) for x in r[1:-1].split(',')); k += (0.,) * (4 - len(k)); assert not K or K[0] == k, 'two sets of numbers'; K[:] = [k]; v |= 2
    elif r[0] == 'f': at = IN.index(r[2:-1]); v |= 1
    else: v |= int(r[1:]) << 2 | (r[0] == 'H') << 8
    return v, ab, at
def one(s):
    s = s.strip(); p = s.endswith('@n'); s = s[:-2].strip() if p else s; mm = re.search(r' @m([0-9a-f]+)$', s); s = s[:mm.start()] if mm else s; cc = re.search(r' \((\w\w)(?:\.(\w+))?\)$', s); cond, cs = (CO.index(cc[1]), cc[2] or 'xyzw') if cc else (7, 'xyzw'); s = s[:cc.start()] if cc else s; cs = cs * 4 if len(cs) == 1 else cs + cs[-1] * (4 - len(cs))
    t = re.search(r' tex(\d+)$', s); tex = int(t[1]) if t else 0; s = s[:t.start()] if t else s; o, _, rest = s.partition(' '); wcc = rest.startswith('CC '); rest = rest[3:] if wcc else rest
    o, _, pr = o.partition('.'); pr = {'': 0, 'X': 1, 'H': 2, 'B': 3}[pr]; q = o.split('_'); op = OP.index(q[0]); sat = 'sat' in q; sc = sum(SCN.get(x, 0) for x in q[1:])
    A = re.findall(r'^-(?:\.\w+)?(?=,)|-?\|[^|]*\|(?:\.\w+)?|-?\{[^}]*\}(?:\.\w+)?|[^\s,]+', rest); d, src = A[0], A[1:]; no = d[0] == '-'; r, _, m = ('R0' + d[1:] if no else d).partition('.'); m = m or 'xyzw'; K = []; w = [0, 0xe4 << 9, 0xe4 << 9, 0xe4 << 9]; ab = [0, 0, 0]; at = None
    for i, x in enumerate(src): v, ab[i], a = _src(x, K); w[1 + i] = v; assert a is None or at in (None, a), 'two inputs'; at = a if a is not None else at
    w[0] = (op & 63) << 24 | pr << 22 | tex << 17 | sum(1 << 9 + X.index(c) for c in m) | wcc << 8 | (r[0] == 'H') << 7 | (63 if no else int(r[1:])) << 1 | no << 30 | sat << 31 | (at or 0) << 13
    w[1] |= ab[0] << 29 | cond << 18 | sum(X.index(c) << 21 + 2 * i for i, c in enumerate(cs)); w[2] |= ab[1] << 18 | sc << 28 | (int(mm[1], 16) << 19 if mm else 0); w[3] |= ab[2] << 18 | (0x3fe00000 if at is not None else 0) | p << 31
    return w, (K[0] if K else None)
def asm(t):
    L = [x for x in (t.split('\n') if isinstance(t, str) else t)]; L = [re.sub(r'#.*', '', x).strip() for x in L]; L = [x for x in L if x]; o = b''
    for i, s in enumerate(L):
        w, k = one(s); w[0] |= i == len(L) - 1; o += struct.pack('>4I', *[SW(x) for x in w])
        if k: o += struct.pack('>4I', *[SW(struct.unpack('>I', struct.pack('>f', v))[0]) for v in k])
    return o
def fnv(b):
    b = b[:words(b)[1]]; h = 0xcbf29ce484222325
    for x in b: h = (h ^ x) * 0x100000001b3 & 0xffffffffffffffff
    return h
if __name__ == '__main__':
    from pm import *
    m = M('frame1', None); seen = {}; bad = 0
    for a, st, kind, G, x in full(m):
        if kind == 'DRAW' and st and st[-1] in (2, 15, 23, 45, 46) and G[0x8e4] not in seen:
            p = G[0x8e4]; b = m.rd((0xc0000000 if p & 3 == 1 else 0x30000000) + (p & ~3), 8192); n = words(b)[1]; b = b[:n]; seen[p] = b; t = text(b); c = asm(t); W = lambda q: [([w[0]] + [y if not (y & 0x3ffff) in (0, 0x1c800) or i < N[w[0] >> 24 & 63] else y & 0xf0000000 for i, y in enumerate(w[1:])], k) for w, k in [(w, k and b''.join(x if x != b'\xff\xff\xff\xff' else b'\0\0\x7f\xc0' for x in (k[:4], k[4:8], k[8:12], k[12:]))) for w, k in words(q)[0]]]
            if W(c) != W(b):
                bad += 1
                if bad < 6:
                    for (w, k), (v, q), s in zip(W(b), W(c), t):
                        if w != v: print('%x' % p, s, ' '.join('%08x' % x for x in w), '|', ' '.join('%08x' % x for x in v)); break
    print(len(seen), 'programs,', bad, 'not the same after text and back')
