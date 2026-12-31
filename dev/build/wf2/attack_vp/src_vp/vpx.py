"""Vertex programs: structured instructions, text <-> words, calculation with many vertices at once (numpy, 32 bit floats).
Text form as in src/vpdis.py. 'A ; B' = vector part and scalar part of one instruction."""
import sys, re, struct; sys.path.insert(0, '@BO3@/src')
import numpy as np
VO = 'NOP MOV MUL ADD MAD DP3 DPH DP4 DST MIN MAX SLT SGE ARL FRC FLR SEQ SFL SGT SLE SNE STR SSG ARR ARA TXL PSH POP'.split()
SO = 'NOP MOV RCP RCC RSQ EXP LOG LIT BRA BRI CAL CLI RET LG2 EX2 SIN COS BRB CLB PSHA POPA'.split()
IN = 'pos wgt nrm col0 col1 fog psz bidx t0 t1 t2 t3 t4 t5 t6 t7'.split(); OUT = 'HPOS COL0 COL1 BFC0 BFC1 FOGC PSZ TEX0 TEX1 TEX2 TEX3 TEX4 TEX5 TEX6 TEX7 TEX8 TEX9'.split(); X = 'xyzw'
ARGS = {'MOV': [0], 'ARL': [0], 'ARR': [0], 'FRC': [0], 'FLR': [0], 'SSG': [0], 'ADD': [0, 2], 'MAD': [0, 1, 2], 'SFL': [], 'STR': [], 'TXL': [0]}
BRANCH = ('BRA', 'BRI', 'CAL', 'CLI', 'RET', 'BRB', 'CLB')
CC = {'FL': 0, 'LT': 1, 'EQ': 2, 'LE': 3, 'GT': 4, 'NE': 5, 'GE': 6, 'TR': 7}
f32 = lambda v: struct.unpack('>f', struct.pack('>I', v & 0xffffffff))[0]
u32 = lambda f: struct.unpack('>I', struct.pack('>f', f))[0]
class Src:
    __slots__ = ('t', 'r', 'sw', 'neg', 'ab')          # t: 'R' register, 'v' input, 'c' constant
    def __init__(s, t, r, sw=(0, 1, 2, 3), neg=0, ab=0): s.t, s.r, s.sw, s.neg, s.ab = t, r, tuple(sw), neg, ab
    def __repr__(s): return src_text(s, None)
class Ins:
    """vo/so names or None; vd = temp register of the vector result or None, sd of the scalar result, out = output number or None, vout: the output gets the vector result"""
    def __init__(s): s.vo = s.so = None; s.vd = s.sd = s.out = None; s.vout = 0; s.vm = s.sm = 0; s.cond = 7; s.csw = (0, 1, 2, 3); s.test = 0; s.ccw = 0; s.sat = 0; s.src = [None, None, None]; s.inp = None; s.ci = None; s.ix = None; s.target = None; s.bit = 0; s.bval = 0; s.end = 0; s.raw = None; s.ccr = 0
    def copy(s): import copy; return copy.deepcopy(s)
def decode(w):
    d0, d1, d2, d3 = w; b = lambda v, s, n: v >> s & (1 << n) - 1; i = Ins(); i.raw = tuple(w)
    raw = [b(d1, 0, 8) << 9 | b(d2, 23, 9), b(d2, 6, 17), b(d2, 0, 6) << 11 | b(d3, 21, 11)]; ab = [b(d0, 21, 1), b(d0, 22, 1), b(d0, 23, 1)]
    vo, so = b(d1, 22, 5), b(d1, 27, 5); i.vo = VO[vo] if vo else None; i.so = SO[so] if so else None; i.end = d3 & 1
    i.ci, i.inp = b(d1, 12, 10), b(d1, 8, 4); i.ix = (b(d0, 24, 1), b(d0, 0, 2)) if b(d3, 1, 1) else None
    use = set(ARGS.get(i.vo, [0, 1]) if i.vo else [])
    if i.so in BRANCH: i.target = b(d2, 0, 6) << 3 | b(d3, 29, 3); i.bit = b(d3, 23, 5); i.bval = b(d3, 28, 1)
    elif i.so: use.add(2)
    for k in use:
        v = raw[k]; t = v & 3; sw = (v >> 14 & 3, v >> 12 & 3, v >> 10 & 3, v >> 8 & 3); i.src[k] = Src({1: 'R', 2: 'v', 3: 'c'}.get(t, '?'), v >> 2 & 63 if t == 1 else i.inp if t == 2 else i.ci, sw, v >> 16 & 1, ab[k])
    dst = b(d3, 2, 5); vt = b(d0, 15, 6); st = b(d3, 7, 6); vres = b(d0, 30, 1)
    # masks as bits: bit 0 = x ... bit 3 = w
    i.vm = b(d3, 16, 1) | b(d3, 15, 1) << 1 | b(d3, 14, 1) << 2 | b(d3, 13, 1) << 3; i.sm = b(d3, 20, 1) | b(d3, 19, 1) << 1 | b(d3, 18, 1) << 2 | b(d3, 17, 1) << 3
    i.vd = vt if i.vo and vt != 63 else None; i.sd = st if i.so and st != 63 and i.so not in BRANCH else None
    if dst != 31: i.out = dst; i.vout = vres
    i.ccr = b(d0, 25, 1); i.sat = b(d0, 26, 1); i.test = b(d0, 13, 1); i.cond = b(d0, 10, 3); i.csw = tuple(b(d0, q, 2) for q in (8, 6, 4, 2)); i.ccw = b(d0, 14, 1) | b(d0, 29, 1)
    return i
def encode(i, end=None):
    S = [0x1b02 >> 0] * 3; ab = 0; inp = None; ci = None
    S = [0x6c2 | 0 for _ in range(3)]; S = [(0 << 14 | 1 << 12 | 2 << 10 | 3 << 8) | 2 for _ in range(3)]
    for k in range(3):
        q = i.src[k]
        if q is None: continue
        v = {'R': 1, 'v': 2, 'c': 3}[q.t] | (q.r << 2 if q.t == 'R' else 0) | sum(q.sw[j] << 14 - 2 * j for j in range(4)) | q.neg << 16; S[k] = v; ab |= q.ab << 21 + k
        if q.t == 'v': assert inp in (None, q.r), 'two inputs'; inp = q.r
        if q.t == 'c': assert ci in (None, q.r), 'two constants'; ci = q.r
    if i.so in BRANCH: S[2] = (S[2] & ~0x1f800)                      # the target sits in the upper bits of the third operand
    vo = VO.index(i.vo) if i.vo else 0; so = SO.index(i.so) if i.so else 0
    if i.so and i.so not in BRANCH: assert i.vo not in ('ADD', 'MAD'), 'third operand used twice'
    d0 = ab | (i.vd if i.vd is not None else 63) << 15 | (1 << 13 if i.test else 0) | i.cond << 10 | i.csw[0] << 8 | i.csw[1] << 6 | i.csw[2] << 4 | i.csw[3] << 2 | (1 << 26 if i.sat else 0) | i.ccr << 25 | (1 << 14 | 1 << 29 if i.ccw else 0)
    if i.vout and i.out is not None: d0 |= 1 << 30
    if i.vo == 'ARL': d0 = d0 & ~(63 << 15) | (i.vd or 0) << 15
    if i.ix and ci is not None: d0 |= i.ix[0] << 24 | i.ix[1]
    d1 = so << 27 | vo << 22 | (ci or 0) << 12 | (inp or 0) << 8 | S[0] >> 9
    d2 = (S[0] & 0x1ff) << 23 | S[1] << 6 | S[2] >> 11
    m = lambda v: (v & 1) << 3 | (v & 2) << 1 | (v & 4) >> 1 | (v & 8) >> 3
    d3 = (S[2] & 0x7ff) << 21 | m(i.sm) << 17 | m(i.vm) << 13 | (i.sd if i.sd is not None else 63) << 7 | (i.out if i.out is not None else 31) << 2 | (2 if i.ix and ci is not None else 0) | (i.end if end is None else end)
    if i.so in BRANCH: d2 = d2 & ~63 | i.target >> 3; d3 = d3 & 0x1fffff | (i.target & 7) << 29 | (i.bval << 28 | i.bit << 23 if i.so in ('BRB', 'CLB') else 1 << 28 >> 28 << 28 & 0) | 1 << 22
    return d0, d1, d2, d3
def swt(sw): t = ''.join(X[c] for c in sw); return '' if t == 'xyzw' else '.' + (t[0] if len(set(t)) == 1 else t)
def mt(m): return '' if m == 15 else '.' + ''.join(X[c] for c in range(4) if m >> c & 1)
def src_text(q, i):
    n = 'R%d' % q.r if q.t == 'R' else 'v.' + IN[q.r] if q.t == 'v' else 'c[%d%s]' % (q.r, '+A%d.%s' % (i.ix[0], X[i.ix[1]]) if i is not None and i.ix else '')
    n += swt(q.sw); n = '|%s|' % n if q.ab else n; return ('-' if q.neg else '') + n
def text(i):
    P = []
    if i.vo:
        D = []
        if i.out is not None and i.vout: D.append(OUT[i.out] + mt(i.vm))
        if i.vd is not None: D.append(('A%d' if i.vo == 'ARL' else 'R%d') % i.vd + mt(i.vm))
        if i.ccw: D.append('CC' + mt(i.vm))
        P.append(i.vo + ('_sat' if i.sat else '') + ' ' + '/'.join(D or ['-']) + ''.join(', ' + src_text(i.src[k], i) for k in ARGS.get(i.vo, [0, 1])))
    if i.so in BRANCH: P.append('%s -> %d' % (i.so, i.target) + (' bit%d=%d' % (i.bit, i.bval) if i.so in ('BRB', 'CLB') else ''))
    elif i.so:
        D = []
        if i.out is not None and not i.vout: D.append(OUT[i.out] + mt(i.sm))
        if i.sd is not None: D.append('R%d' % i.sd + mt(i.sm))
        P.append(('s' if i.so == 'MOV' else '') + i.so + ('_sat' if i.sat and not i.vo else '') + ' ' + '/'.join(D or ['-']) + ', ' + src_text(i.src[2], i))
    t = ' ; '.join(P) or 'NOP'
    if i.test or i.so == 'BRI': t += ' (%s%s.%s)' % (list(CC)[i.cond], '1' if i.ccr else '', ''.join(X[c] for c in i.csw)) if i.test or i.cond != 7 else ''
    if i.ccw and i.ccr: t = t.replace('CC', 'CD')
    return t
def parse_src(t, i):
    t = t.strip(); neg = t[0] == '-'; t = t[1:] if neg else t; ab = t[0] == '|'; t = t.strip('|') if ab else t
    m = re.fullmatch(r'(R\d+|v\.\w+|c\[[^\]]+\])(?:\.([xyzw]+))?', t); assert m, t; n, sw = m[1], m[2] or 'xyzw'; sw = sw * 4 if len(sw) == 1 else sw + sw[-1] * (4 - len(sw)); sw = [X.index(c) for c in sw]
    if n[0] == 'R': return Src('R', int(n[1:]), sw, int(neg), int(ab))
    if n[0] == 'v': return Src('v', IN.index(n[2:]), sw, int(neg), int(ab))
    q = n[2:-1]; m = re.fullmatch(r'(\d+)(?:\+A([01])\.([xyzw]))?', q); assert m, t
    if m[2]: i.ix = (int(m[2]), X.index(m[3]))
    return Src('c', int(m[1]), sw, int(neg), int(ab))
def mask(t): return sum(1 << X.index(c) for c in t) if t else 15
def assemble(t):
    i = Ins(); t = t.split('#')[0].strip(); m = re.search(r'\((\w\w)(1?)\.([xyzw]+)\)\s*$', t)
    if m: i.test = int('BRI' not in t); i.cond = CC[m[1]]; i.ccr = int(m[2] or 0); c = m[3]; c = c * 4 if len(c) == 1 else c; i.csw = tuple(X.index(q) for q in c); t = t[:m.start()].strip()
    for part in [p.strip() for p in t.split(' ; ')]:
        if part == 'NOP': continue
        op, _, rest = part.partition(' '); sat = op.endswith('_sat'); op = op[:-4] if sat else op; sc = op == 'sMOV' or op in SO and op not in VO; op = 'MOV' if op == 'sMOV' else op
        if op in BRANCH: m = re.fullmatch(r'-> (\d+)(?: bit(\d+)=(\d))?', rest); i.so = op; i.target = int(m[1]); i.bit = int(m[2] or 0); i.bval = int(m[3] or 0); continue
        A = [x.strip() for x in rest.split(',')]
        for d in A[0].split('/'):
            r, _, mk = d.partition('.')
            if r == '-': continue
            if sc:
                i.sm = mask(mk)
                if r[0] == 'R': i.sd = int(r[1:])
                else: assert i.out is None; i.out = OUT.index(r); i.vout = 0
            else:
                i.vm = mask(mk)
                if r in ('CC', 'CD'): i.ccw = 1; i.ccr = int(r == 'CD')
                elif r[0] in 'RA' and r[1:].isdigit(): i.vd = int(r[1:])
                else: i.out = OUT.index(r); i.vout = 1
        if sc: i.so = op; i.sat |= int(sat); assert len(A) == 2, part; assert i.src[2] is None; i.src[2] = parse_src(A[1], i)
        else:
            i.vo = op; i.sat = int(sat); K = ARGS.get(op, [0, 1]); assert len(A) == 1 + len(K), part
            for k, a in zip(K, A[1:]): assert i.src[k] is None, part; i.src[k] = parse_src(a, i)
    return i
# ---------------------------------------------------------------- calculation
def run(P, V, C, bits=0, tex=None, dtype=np.float32, trace=None, st=None):
    """P = list of Ins, V = {input number: array (n,4)}, C = array (512,4) or (n,512,4) of constants; returns ({output: (n,4)}, executed instructions). Unwritten components = nan"""
    n = len(next(iter(V.values()))); nan = np.full((n, 4), np.nan, dtype)
    if st is None: R = {}; O = {}; A = [np.zeros((n, 4), int), np.zeros((n, 4), int)]; CCR = [np.zeros((n, 4), dtype), np.zeros((n, 4), dtype)]; pc = 0; cnt = 0
    else: R, O, A, CCR, pc, cnt = st
    own = C.ndim == 3                                      # constants of their own per vertex
    def get(q, i):
        if q.t == 'R': v = R.get(q.r, nan)
        elif q.t == 'v': v = V[q.r]
        elif i.ix: k = np.clip(q.r + A[i.ix[0]][:, i.ix[1]], 0, 511); v = C[np.arange(n), k] if own else C[k]
        else: v = C[:, q.r] if own else np.broadcast_to(C[q.r], (n, 4))
        v = v[:, list(q.sw)]
        if q.ab: v = np.abs(v)
        return -v if q.neg else v
    dot = lambda a, b, k: sum_(a, b, k)
    def sum_(a, b, k):
        r = a[:, 0] * b[:, 0]
        for j in range(1, k): r = r + a[:, j] * b[:, j]
        return r
    rep = lambda x: np.repeat(np.asarray(x, dtype)[:, None], 4, 1)
    with np.errstate(all='ignore'):
        while True:
            i = P[pc]; pc += 1; cnt += 1; assert cnt < 2000; jump = None
            if trace is not None: trace.append(pc - 1)
            ok = np.ones((n, 4), bool)
            if i.test or i.so == 'BRI':
                cv = CCR[i.ccr][:, list(i.csw)]; ok = ((cv < 0) & bool(i.cond & 1)) | ((cv == 0) & bool(i.cond & 2)) | ((cv > 0) & bool(i.cond & 4))
            W = []
            if i.vo:
                S = [get(i.src[k], i) for k in ARGS.get(i.vo, [0, 1])]; op = i.vo
                if op == 'MOV': r = S[0]
                elif op == 'MUL': r = S[0] * S[1]
                elif op == 'ADD': r = S[0] + S[1]
                elif op == 'MAD': r = S[0] * S[1] + S[2]
                elif op == 'DP3': r = rep(dot(S[0], S[1], 3))
                elif op == 'DPH': r = rep(dot(S[0], S[1], 3) + S[1][:, 3])
                elif op == 'DP4': r = rep(dot(S[0], S[1], 4))
                elif op == 'MIN': r = np.minimum(*S)
                elif op == 'MAX': r = np.maximum(*S)
                elif op == 'SLT': r = (S[0] < S[1]).astype(dtype)
                elif op == 'SGE': r = (S[0] >= S[1]).astype(dtype)
                elif op == 'SEQ': r = (S[0] == S[1]).astype(dtype)
                elif op == 'SGT': r = (S[0] > S[1]).astype(dtype)
                elif op == 'SLE': r = (S[0] <= S[1]).astype(dtype)
                elif op == 'SNE': r = (S[0] != S[1]).astype(dtype)
                elif op == 'FRC': r = S[0] - np.floor(S[0])
                elif op == 'FLR': r = np.floor(S[0])
                elif op == 'SSG': r = np.sign(S[0])
                elif op == 'ARL': r = np.floor(S[0]).astype(int)
                elif op == 'TXL': r = tex(S[0], i)
                else: raise Exception(op)
                if i.sat: r = np.clip(r, 0, 1)
                W.append((r, i.vm, i.vd, i.out if i.vout else None, i.ccw, op == 'ARL'))
            if i.so in BRANCH:
                if i.so == 'BRB': jump = (bits >> i.bit & 1) == i.bval
                elif i.so == 'BRI':
                    q = ok[:, 0]; ok = ok if i.test else np.ones((n, 4), bool)
                    if q.all() or not q.any(): jump = bool(q.all())
                    else: jump = q
                else: raise Exception(i.so)
            elif i.so:
                s = get(i.src[2], i); x = s[:, 0]
                if i.so == 'MOV': r = s
                elif i.so == 'RCP': r = rep(1 / x)
                elif i.so == 'RSQ': r = rep(1 / np.sqrt(np.abs(x)))
                elif i.so == 'EX2': r = rep(np.exp2(x))
                elif i.so == 'LG2': r = rep(np.log2(np.abs(x)))
                elif i.so == 'SIN': r = rep(np.sin(x))
                elif i.so == 'COS': r = rep(np.cos(x))
                else: raise Exception(i.so)
                if i.sat: r = np.clip(r, 0, 1)
                W.append((r, i.sm, i.sd, i.out if not i.vout else None, 0, False))
            for r, m, rd, od, cw, addr in W:
                sel = [c for c in range(4) if m >> c & 1]
                def put(D, k, fresh):
                    if k not in D: D[k] = fresh.copy()
                    for c in sel: D[k][:, c] = np.where(ok[:, c], r[:, c], D[k][:, c])
                if addr:
                    for c in sel: A[rd][:, c] = r[:, c]
                    continue
                if rd is not None: put(R, rd, nan)
                if od is not None: put(O, od, nan)
                if cw:
                    CCR = [x.copy() for x in CCR]
                    for c in sel: CCR[i.ccr][:, c] = np.where(ok[:, c], r[:, c], CCR[i.ccr][:, c])
            if jump is not None and not isinstance(jump, bool) and not isinstance(jump, (int, np.bool_)):
                res = []
                for sel, to in ((np.flatnonzero(jump), i.target), (np.flatnonzero(~jump), pc)):
                    res.append((sel,) + run(P, {k: v[sel] for k, v in V.items()}, C[sel] if own else C, bits, tex, dtype, None, ({k: v[sel] for k, v in R.items()}, {k: v[sel] for k, v in O.items()}, [v[sel] for v in A], [v[sel] for v in CCR], to, cnt)))
                T = {}
                for sel, o, c in res:
                    for k, v in o.items(): T.setdefault(k, nan.copy())[sel] = v
                return T, max(r[2] for r in res)
            if jump: pc = i.target; continue
            if i.end: return O, cnt
if __name__ == '__main__':
    # self test: decode -> text -> assemble -> words must give the same words for all programs of the snapshot (fields without meaning excepted)
    from vplib import *; from scanall import findall
    P = findall(Mem().snap('fire')); n = bad = same = 0; seen = set(); D = {}
    for a, p in P.items():
        for w in p[0]:
            if w in seen: continue
            seen.add(w); i = decode(w); t = text(i); q = encode(assemble(t), i.end); n += 1
            if q == tuple(w): same += 1
            elif text(decode(q)) != t or decode(q).end != i.end: bad += 1; print('BAD', t, '|', text(decode(q)))
            else:
                k = tuple('%08x' % (x ^ y) for x, y in zip(w, q)); D.setdefault(k, []).append((t, ['%08x' % x for x in w], ['%08x' % x for x in q]))
    print(n, 'instructions,', same, 'word for word the same,', bad, 'wrong')
    for k, L in sorted(D.items(), key=lambda t: -len(t[1]))[:12]: print(len(L), k, L[0])
