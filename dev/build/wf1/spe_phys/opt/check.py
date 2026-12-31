"""check.py: proof that the new code of a trace does the same as the original instructions.  Written without the code of ir.py / back.py.
Both are carried out with symbols: every register is 16 bytes, a byte is a constant or (word symbol, place); every arithmetic instruction works word by word on symbols, equal work on equal symbols gives the same symbol.
At every way out (and at the end) these must be equal: the condition that leads there, every register that is still read behind it, all stores into normal memory in their order, all channel operations in their order, all halt tests, all stack places that are still read"""
from prog import *
PERW = set('''ah a sfh sf addx cg cgx sfx bg bgx mpy mpyu mpyi mpyui mpyh mpys mpyhh mpyhhu mpya mpyhha mpyhhau clz cntb xsbh xshw avgb absdb sumb ahi ai sfhi sfi andi andhi andbi ori orhi orbi xori xorhi xorbi and andc or orc xor nand nor eqv selb
 shlh shlhi shl shli roth rothi rot roti rothm rothmi rotm rotmi rotmah rotmahi rotma rotmai ceqb ceqbi ceqh ceqhi ceq ceqi cgtb cgtbi cgth cgthi cgt cgti clgtb clgtbi clgth clgthi clgt clgti fa fs fm fma fnms fms frest frsqest fi csflt cflts cuflt cfltu fceq fcmeq fcgt fcmgt iohl'''.split())
SAMEARG = {'a', 'and', 'or', 'xor', 'nor', 'nand', 'eqv', 'ceq', 'ceqb', 'ceqh', 'ah', 'mpy', 'mpyu'}
sg = lambda x: x - (1 << 32) if x >> 31 & 1 else x
F = 0xffffffff
def hw(f): return lambda *a: (f(*[x >> 16 & 0xffff if i < len(a) else x for i, x in enumerate(a)]) & 0xffff) << 16 | f(*[x & 0xffff for x in a]) & 0xffff
CW = {'a': lambda x, y: x + y, 'sf': lambda x, y: y - x, 'ai': lambda x, i: x + i, 'sfi': lambda x, i: i - x, 'and': lambda x, y: x & y, 'or': lambda x, y: x | y, 'xor': lambda x, y: x ^ y, 'nor': lambda x, y: ~(x | y), 'nand': lambda x, y: ~(x & y), 'andc': lambda x, y: x & ~y, 'orc': lambda x, y: x | ~y, 'eqv': lambda x, y: ~(x ^ y),
      'andi': lambda x, i: x & i, 'ori': lambda x, i: x | i, 'xori': lambda x, i: x ^ i, 'andbi': lambda x, i: x & (i & 255) * 0x1010101, 'orbi': lambda x, i: x | (i & 255) * 0x1010101, 'iohl': lambda x, i: x | i & 0xffff,
      'ceq': lambda x, y: -(x == y), 'ceqi': lambda x, i: -(x == i & F), 'cgt': lambda x, y: -(sg(x) > sg(y)), 'cgti': lambda x, i: -(sg(x) > i), 'clgt': lambda x, y: -(x > y), 'clgti': lambda x, i: -(x > i & F), 'selb': lambda a, b, c: a & ~c | b & c,
      'shli': lambda x, i: x << (i & 63) if i & 63 < 32 else 0, 'shl': lambda x, y: x << (y & 63) if y & 63 < 32 else 0, 'rotmi': lambda x, i: x >> (-i & 63) if -i & 63 < 32 else 0, 'rotmai': lambda x, i: sg(x) >> min(-i & 63, 31), 'roti': lambda x, i: x << (i & 31) | x >> 32 - (i & 31)}
class Tab:
    """symbols of one trace, common to both programs"""
    def __init__(s): s.t = {}; s.k = [None]; s.lin = {}
    def sym(s, *k):
        i = s.t.get(k)
        if i is None: i = len(s.k); s.t[k] = i; s.k.append(k)
        return i
    def addc(s, w, c):
        """word w (tuple of 4 bytes) + constant"""
        x = s.cw(w)
        if x is not None: return cb(x + c)
        y = s.word(w); b, o = s.lin.get(y, (y, 0)); o = (o + c) & F
        if not o: return ws(b)
        z = s.sym('+', b, o); s.lin[z] = (b, o); return ws(z)
    def cw(s, w): return w[0] << 24 | w[1] << 16 | w[2] << 8 | w[3] if all(type(x) is int for x in w) else None
    def word(s, w):
        """number of the symbol of a word (constant words get one as well)"""
        if type(w[0]) is tuple and w == ws(w[0][0]): return w[0][0]
        c = s.cw(w); return s.sym('c', c) if c is not None else s.sym('mix', w)
def cb(x): x &= F; return (x >> 24, x >> 16 & 255, x >> 8 & 255, x & 255)
def ws(i): return ((i, 0), (i, 1), (i, 2), (i, 3))
DEBUG = 0; CONST = [0]
class Wrong(Exception): pass
class State:
    def __init__(s, T, side):
        s.T = T; s.R = {}; s.side = side; s.ev = []; s.priv = {}; s.halts = set(); s.nbar = 0
    def copy(s): q = State(s.T, s.side); q.R = dict(s.R); q.ev = list(s.ev); q.priv = dict(s.priv); q.halts = set(s.halts); q.nbar = s.nbar; return q
    def reg(s, r):
        if r not in s.R: s.R[r] = tuple(b for k in range(4) for b in ws(s.T.sym('in', r, k)))
        return s.R[r]
    def w0(s, r): return s.reg(r)[:4]
    def lin(s, w):
        """(base symbol, offset) of an address word, base 0 = constant"""
        c = s.T.cw(w)
        if c is not None: return 0, c
        y = s.T.word(w); return s.T.lin.get(y, (y, 0))
    def alu(s, i):
        T = s.T; o = i.op; a = [s.reg(r) for r in i.src]; imm = i.imm
        if o == 'il' or o == 'ila': return cb(imm) * 4
        if o == 'ilhu': return cb(imm << 16) * 4
        if o == 'ilh': return cb((imm & 0xffff) * 0x10001) * 4
        if o == 'fsmbi': return tuple(255 if imm >> 15 - k & 1 else 0 for k in range(16))
        if o in ('rotqbyi', 'rotqby', 'rotqbybi', 'shlqbyi', 'shlqby', 'shlqbybi', 'rotqmbyi', 'rotqmby', 'rotqmbybi'):
            if o.endswith('byi'): n = imm
            else:
                b, off = s.lin(a[1][:4])
                if o.endswith('bybi'): n = off >> 3 if b == 0 else None
                elif b == 0: n = off
                elif b == s.S and o == 'rotqby': n = off & 15
                else: n = None
                if n is None:
                    k = off & (15 if o == 'rotqby' else 31) if not o.endswith('bybi') else off
                    return s.quad(o, a[0], T.word(T.addc(ws(b), k)))
            x = a[0]
            if o.startswith('rotqm'): n = -n & 31; return ((0,) * n + x)[:16] if n < 16 else (0,) * 16
            if o.startswith('shlq'): n &= 31; return (x[n:] + (0,) * n) if n < 16 else (0,) * 16
            n &= 15; return x[n:] + x[:n]
        if o in ('cbd', 'chd', 'cwd', 'cdd', 'cbx', 'chx', 'cwx', 'cdx'):
            if o[2] == 'd': b, off = s.lin(a[0][:4]); off += imm
            else:
                b, off = s.lin(a[0][:4]); b2, o2 = s.lin(a[1][:4]); off += o2
                if b == 0: b = b2
                elif b2: b = T.sym('a', *sorted((b, b2)))
            n = {'b': 1, 'h': 2, 'w': 4, 'd': 8}[o[1]]
            if b in (0, s.S): k = off & 16 - n; m = list(range(16, 32)); m[k:k + n] = {1: [3], 2: [2, 3], 4: [0, 1, 2, 3], 8: list(range(8))}[n]; return tuple(m)
            return s.quad('mask%d' % n, (), T.word(T.addc(ws(b), off & 15)))
        if o == 'shufb':
            m = a[2]
            if all(type(x) is int for x in m): z = a[0] + a[1]; return tuple(0 if x >> 6 == 2 else 255 if x >> 5 == 6 else 128 if x >> 5 == 7 else z[x & 31] for x in m)
            return s.quad(o, a[0], a[1], m)
        if o == 'fsm': w = T.word(a[0][:4]); c = T.cw(a[0][:4]); return tuple(b for k in range(4) for b in (cb(-(c >> 3 - k & 1)) if c is not None else ws(T.sym('fsm', w, k))))
        if o == 'orx': return ws(T.sym('orx', *[T.word(a[0][4 * k:4 * k + 4]) for k in range(4)])) + (0,) * 12
        if o in ('gb', 'gbh', 'gbb'): return ws(T.sym(o, *[T.word(a[0][4 * k:4 * k + 4]) for k in range(4)])) + (0,) * 12
        if o in PERW:
            r = ()
            for k in range(4):
                w = [x[4 * k:4 * k + 4] for x in a]; c = [T.cw(x) for x in w]
                if o == 'ai': r += T.addc(w[0], imm); continue
                if o in ('a', 'sf') and None in c:
                    if o == 'a' and c[0] is not None: r += T.addc(w[1], c[0]); continue
                    if o == 'a' and c[1] is not None: r += T.addc(w[0], c[1]); continue
                    if o == 'sf' and c[0] is not None: r += T.addc(w[1], -c[0]); continue
                    (b1, o1), (b2, o2) = s.lin(w[0]), s.lin(w[1])
                    if o == 'a': r += T.addc(ws(T.sym('a', *sorted((b1, b2)))), o1 + o2)
                    else: r += T.addc(ws(T.sym('sf', b1, b2)), o2 - o1) if b2 else T.addc(ws(T.sym('neg', b1)), o2 - o1)
                    continue
                if None not in c and o in CW: r += cb(CW[o](*c, *([imm] if imm is not None and i.fmt != 'RR' else []))); continue
                bw = None
                if o in ('and', 'or', 'andc', 'selb') or (o in ('ori', 'andi') and imm in (0, -1)): bw = s.bits(o, w, imm)
                if bw: r += bw; continue
                q = [T.word(x) for x in w]
                if o == 'xor':                                                               # x ^ y ^ y = x (exchange of two registers)
                    z = set()
                    for y in q: z ^= set(T.k[y][2:]) if T.k[y] and T.k[y][0] == 'xor' and T.k[y][1] is None else {y}
                    if len(z) < 2: y = z.pop() if z else None; r += (0, 0, 0, 0) if y is None else T.k[y][1] if T.k[y] and T.k[y][0] == 'mix' else cb(T.k[y][1]) if T.k[y] and T.k[y][0] == 'c' else ws(y); continue
                    q = list(z)
                if o in SAMEARG: q.sort()
                r += ws(T.sym(o, imm, *q))
            return r
        if o in ('ori',): return a[0]
        return s.quad(o + ('' if imm is None else ':%d' % imm), *a)
    def bits(s, o, w, imm):
        """and/or/selb byte by byte where the mask is 0 or 255"""
        r = []
        for k in range(4):
            b = [x[k] for x in w]
            if o == 'ori': r.append(b[0] if imm == 0 else 255)
            elif o == 'andi': r.append(b[0] if imm == -1 else 0)
            elif b[0] == b[1] and o in ('and', 'or', 'selb'): r.append(b[0])
            elif o == 'selb':
                if b[2] == 0: r.append(b[0])
                elif b[2] == 255: r.append(b[1])
                else: return None
            elif o == 'andc':
                if b[1] == 0: r.append(b[0])
                elif b[1] == 255 or b[0] == 0: r.append(0)
                else: return None
            else:
                z = 0 if o == 'and' else 255; e = 255 - z
                if z in (b[0], b[1]): r.append(z)
                elif b[0] == e: r.append(b[1])
                elif b[1] == e: r.append(b[0])
                else: return None
        return tuple(r)
    def quad(s, o, *a):
        key = ('q', o) + tuple(a); return tuple(b for k in range(4) for b in ws(s.T.sym(key, k)))
    def place(s, i, pc):
        if i.op in ('lqr', 'stqr', 'lqa', 'stqa'): return 0, lsaddr(i, pc)
        if i.op in ('lqd', 'stqd'): b, o = s.lin(s.w0(i.ra)); o += 16 * i.imm
        else:
            (b, o), (b2, o2) = s.lin(s.w0(i.ra)), s.lin(s.w0(i.rb)); o += o2
            if not b: b = b2
            elif b2: b = s.T.sym('a', *sorted((b, b2)))
        o &= F; o = o - (1 << 32) if o >> 31 else o
        if not b: return 0, o & 0x3fff0
        return (b, o & ~15) if b == s.S else (b, o)
class Mem:
    """rules which places can be the same"""
    def __init__(s, S, rom, prog): s.S = S; s.rom = rom; s.p = prog; s.flags = {}
    def alias(s, a, b, pa, pb):
        if a[0] == b[0]: return a[1] == b[1] if a[0] in (0, s.S) else abs(a[1] - b[1]) < 16 and (a[1] == b[1] or bool((a[1] | b[1]) & 15))
        if pa or pb: return False
        if {a[0], b[0]} == {0, s.S}: return False
        return not any(x[0] == 0 and s.rom[0] <= x[1] < s.rom[1] for x in (a, b))
def rdval(st, M, A, pr):
    """value at place A: the last store there, or a symbol made of the place and all stores that could have changed it"""
    if A[0] == 0 and M.rom[0] <= A[1] < M.rom[1]: k = (A[1] - M.p.base) >> 2; return tuple(b for w in M.p.W[k:k + 4] for b in cb(w))
    if A[0] == M.S and A[1] in st.priv and (pr or not any(e[0] == 's' and e[1] == A for e in st.ev)): return st.priv[A[1]]
    h = []
    for e in reversed(st.ev):
        if e[0] == 's':
            if e[1] == A:
                if not h: return e[2]
                h.append(e[1:]); break
            if M.alias(A, e[1], pr, False): h.append(e[1:])
        elif not pr: h.append(('bar', e[-1])); break
    key = ('ld', A, tuple(h)); return tuple(b for k in range(4) for b in ws(st.T.sym(key, k)))
INVK = {'brz': 'brnz', 'brnz': 'brz', 'brhz': 'brhnz', 'brhnz': 'brhz', 'biz': 'brnz', 'binz': 'brz', 'bihz': 'brhnz', 'bihnz': 'brhz'}
DIR = {'biz': 'brz', 'binz': 'brnz', 'bihz': 'brhz', 'bihnz': 'brhnz'}
def original(prog, T, M, pcs, endpc):
    """carry out the original path; list of ways out: (condition kind, symbol, target or ('bi', symbol), state, r1 offset)"""
    st = State(T, 'o'); st.S = M.S; outs = []; lvl = 0; top = 0; frames = []; nf = 0; esc = M.esc; dead = []; newesc = set(); taint = M.taint
    def private(A):
        if A[0] != M.S or A[1] >= top: return False
        o = A[1]
        if o < lvl: return nf not in esc and not any(lo <= o < hi for lo, hi in dead)
        for lo, hi, n in reversed(frames):
            if lo <= o < hi: return n not in esc
        return False
    def frames_(sy):
        """frames that a word symbol may point into"""
        b, o = T.lin.get(sy, (sy, 0))
        if b != M.S: return taint.get(sy) or taint.get(b) or set()
        o = o - (1 << 32) if o >> 31 else o
        if o >= top: return set()
        if o < lvl: return set() if any(lo <= o < hi for lo, hi in dead) else {nf}
        for lo, hi, n in reversed(frames):
            if lo <= o < hi: return {n}
        return set()
    def ptr(v):
        r = set()
        for b in set(b[0] for b in v if type(b) is tuple): r |= frames_(b)
        return r
    def out(kind, sym, to): outs.append((kind, sym, to, st.copy(), lvl))
    n = len(pcs)
    for k, pc in enumerate(pcs):
        i = prog.ins(pc); o = i.op; nx = pcs[k + 1] if k + 1 < n else endpc; f = pc + 4
        if o in ('nop', 'lnop', 'hbrr', 'hbr', 'hbra', 'br', 'bra'): continue
        if o in LOAD or o in STORE:
            A = st.place(i, pc)
            if A[0] and A[0] != M.S:
                if DEBUG and frames_(A[0]) - newesc: print('   base %x %s frames %s: %s' % (pc, text(i, pc), frames_(A[0]), T.k[A[0]]))
                newesc |= frames_(A[0])
            p = private(A)
            if A[0] == M.S: M.flags.setdefault(A[1], set()).add(p); p = p and M.oldflags.get(A[1], {True}) == {True}
            if o in LOAD:
                v = st.priv[A[1]] if p and A[1] in st.priv else rdval(st, M, A, p)
                st.R[i.rt] = v
            else:
                v = st.reg(i.rt)
                if not p and not (A[0] == M.S and i.ra == 1 and i.rt == 1):
                    if DEBUG and ptr(v) - newesc: print('   stored %x %s frames %s' % (pc, text(i, pc), ptr(v)))
                    newesc |= ptr(v)
                if p: st.priv[A[1]] = v
                else:
                    if A[0] == M.S: st.priv.pop(A[1], None)
                    st.ev.append(('s', A, v))
            continue
        if o in ('brsl', 'brasl'): st.R[i.rt] = cb(f) + (0,) * 12; continue
        if o in ('brz', 'brnz', 'brhz', 'brhnz') or o in DIR:
            w = st.w0(i.rt); d = DIR.get(o, o); t = target(i, pc) if o not in DIR else None; falls = nx == f
            if t == f: continue
            if T.cw(w) is None:
                sy = T.word(w)
                if falls: ra = T.cw(st.w0(i.ra)) if o in DIR else None; out(d, sy, t if o not in DIR else ra & ~3 if ra is not None else ('bi', T.word(st.w0(i.ra))))
                else: out(INVK[o], sy, f)
            else:
                c = T.cw(w); z = c == 0 if d in ('brz', 'brnz') else c & 0xffff == 0
                if ((d in ('brz', 'brhz')) == z) == falls: raise Wrong('path cannot happen at %x' % pc)
            if o not in DIR or falls: continue
        if o in ('bi', 'bisl') or o in DIR:
            if o == 'bi' and nx is None:
                if i.ra: raise Wrong('end with a jump through r%d' % i.ra)
                break
            w = st.w0(i.ra); c = T.cw(w)
            if c is None: sy = T.word(T.sym('ceq', None, *sorted((T.word(w), T.sym('c', nx)))) and ws(T.sym('ceq', None, *sorted((T.word(w), T.sym('c', nx)))))); out('brz', sy, pc if o == 'bisl' or i.ra else ('bi', T.word(w)))
            elif c & ~3 != nx: raise Wrong('return to another place at %x' % pc)
            if o == 'bisl': st.R[i.rt] = cb(f) + (0,) * 12
            continue
        if o in ('rdch', 'rchcnt', 'wrch', 'sync', 'dsync'):
            st.nbar += 1
            if o == 'wrch':
                v = st.reg(i.rt); st.ev.append(('c', o, i.imm, v, st.nbar))
                newesc |= ptr(v)
            else: st.ev.append(('c', o, i.imm, None, st.nbar))
            if o in ('rdch', 'rchcnt'): st.R[i.rt] = tuple(b for q in range(4) for b in ws(T.sym('ch', st.nbar, q)))
            continue
        if o in ('heq', 'heqi', 'hgt', 'hgti', 'hlgt', 'hlgti'):
            w = [st.w0(r) for r in i.src]
            if o == 'heqi' and T.cw(w[0]) is not None:
                if T.cw(w[0]) == i.imm & F: raise Wrong('halts at %x' % pc)
                continue
            st.halts.add((o, i.imm) + tuple(T.word(x) for x in w)); continue
        v = st.alu(i)
        if o != 'ai' and o[:2] not in ('cb', 'ch', 'cw', 'cd') and not (o in ('a', 'sf') and any(all(type(b) is int for b in st.reg(r)) for r in i.src)):
            f = set()
            for r in (i.src[:1] if o[:4] in ('rotq', 'shlq') else i.src): f |= ptr(st.reg(r))
            if f:
                old = set(b[0] for r in i.src for b in st.reg(r) if type(b) is tuple)
                for b in set(b[0] for b in v if type(b) is tuple) - old:
                    if DEBUG and 2 in f: print('   taint %x %s: %d %s frames %s from %s' % (pc, text(i, pc), b, T.k[b], f, [ptr(st.reg(r)) for r in i.src]))
                    if T.lin.get(b, (b, 0))[0] != M.S: taint[b] = taint.get(b, set()) | f; q = T.lin.get(b, (b, 0))[0]; taint[q] = taint.get(q, set()) | f
        if i.dst == 1:
            b, off = st.lin(v[:4])
            if b != M.S or off & 15: raise Wrong('r1 at %x' % pc)
            off = off - (1 << 32) if off >> 31 else off
            if off < lvl: frames.append((off, lvl, nf)); nf += 1
            else:
                for lo, hi, q in frames:
                    if q in esc or q in newesc: dead.append((lo, min(hi, off)))
                frames = [(max(lo, off), hi, q) for lo, hi, q in frames if hi > off]; top = max(top, off)
            lvl = off
        st.R[i.dst] = v
    outs.append(('end', None, endpc if endpc is not None else ('bi', T.word(st.w0(prog.ins(pcs[-1]).ra))), st, lvl)); return outs, newesc
def newside(prog, T, M, code, at, back, exp):
    """carry out the new code from address at; exp = ways out of the original"""
    def ins(a): return dec(code[a])
    def run(st, a, k):
        """until the next jump; k = number of the way out that comes next (its stores must match)"""
        while True:
            i = ins(a); o = i.op; e = exp[k]
            if o in ('nop', 'lnop', 'hbrr', 'hbr', 'hbra'): a += 4; continue
            if o == 'br': return 'br', target(i, a), a
            if o == 'bi': return 'bi', T.word(st.w0(i.ra)), a
            if o in ('brz', 'brnz', 'brhz', 'brhnz'):
                c = T.cw(st.w0(i.rt))
                if c is None: return o, (T.word(st.w0(i.rt)), target(i, a)), a
                a = target(i, a) if ((c == 0 if o in ('brz', 'brnz') else c & 0xffff == 0) == (o in ('brz', 'brhz'))) else a + 4; CONST[0] += 1; continue      # decided: no way out
            if o in LOAD:
                A = st.place(i, a); pr = A[0] == M.S and M.flags.get(A[1], {False}) == {True}; st.R[i.rt] = rdval(st, M, A, pr)
            elif o in STORE:
                A = st.place(i, a); v = st.reg(i.rt); n = len(st.ev); ref = exp[-1][3].ev; me = ('s', A, v)
                if n < len(ref) and ref[n] == me and n < len(exp[min(k, len(exp) - 1)][3].ev): st.ev.append(me); st.priv.pop(A[1], None) if A[0] == M.S else None
                elif A[0] == M.S: st.priv[A[1]] = v
                else: raise Wrong('store at %x %s (number %d in front of way out %d, that has %d of %d) is not the next one of the original: place %s / %s, value %s / %s' % (a, text(i, a), n, k, len(exp[k][3].ev), len(ref), (show(T, ws(A[0]) * 4), A[1]), (show(T, ws(ref[n][1][0]) * 4), ref[n][1][1]) if n < len(ref) and ref[n][0] == 's' else None, show(T, v), show(T, ref[n][2]) if n < len(ref) and ref[n][0] == 's' else None))
            elif o in ('rdch', 'rchcnt', 'wrch', 'sync', 'dsync'):
                st.nbar += 1; st.ev.append(('c', o, i.imm, st.reg(i.rt) if o == 'wrch' else None, st.nbar))
                if o in ('rdch', 'rchcnt'): st.R[i.rt] = tuple(b for q in range(4) for b in ws(T.sym('ch', st.nbar, q)))
            elif o in ('heq', 'heqi', 'hgt', 'hgti', 'hlgt', 'hlgti'): st.halts.add((o, i.imm) + tuple(T.word(st.w0(r)) for r in i.src))
            elif o in BR or o in ('stop', 'bad', 'stopd'): raise Wrong('unexpected %s at %x' % (o, a))
            else: st.R[i.dst] = st.alu(i)
            a += 4
    def compare(st, e, dest, what):
        kind, sy, to, so, lvl = e
        if type(to) is tuple:
            if dest[0] != 'bi' or dest[1] != to[1]: raise Wrong(what + ': other jump %s %s' % (dest, to))
            L = prog.retlive | 1 | 2
        else:
            t = back.get(dest[1], dest[1]) if dest[0] == 'br' else None
            if t != to: raise Wrong(what + ': goes to %s instead of %x' % (dest, to))
            L = prog.livein(to) | 2
            if e[0] != 'end' and prog.isret.get(to) and what.endswith('r'): L &= prog.retregs | 2
        for r in range(128):
            if L >> r & 1 and st.reg(r) != so.reg(r): raise Wrong(what + ': r%d differs: %s / %s' % (r, show(T, st.reg(r)), show(T, so.reg(r))))
        if st.ev != so.ev: raise Wrong(what + ': other stores or channel operations (%d / %d)' % (len(st.ev), len(so.ev)))
        if st.halts != so.halts: raise Wrong(what + ': other halt tests')
        rb = prog.reads_below(to) if type(to) is not tuple else set()
        for o in set(st.priv) | set(so.priv):
            if o >= lvl or rb is None or o - lvl in rb:
                if st.priv.get(o) != so.priv.get(o): raise Wrong(what + ': stack place %d differs (r1 %d): %s / %s' % (o, lvl, show(T, st.priv[o]) if o in st.priv else None, show(T, so.priv[o]) if o in so.priv else None))
    st = State(T, 'n'); st.S = M.S; a = at; k = 0; n = 0
    while True:
        o, x, b = run(st, a, k); e = exp[k]
        if o in ('br', 'bi'):
            if e[0] != 'end': raise Wrong('end reached in front of way out %d' % k)
            compare(st, e, (o, x), 'end'); return n
        if e[0] == 'end': raise Wrong('more ways out than in the original at %x' % b)
        if (o, x[0]) != (e[0], e[1]): raise Wrong('way out %d at %x: condition %s instead of %s' % (k, b, (o, T.k[x[0]]), (e[0], T.k[e[1]])))
        q = st.copy(); q.S = M.S; dest = ('br', x[1]); isret = ''
        if x[1] in code and x[1] not in back: o2, x2, b2 = run(q, x[1], k); dest = (o2, x2)
        compare(q, e, dest, 'way out %d at %x' % (k, b) + ('r' if e[2] in prog.isret else '')); n += 1; k += 1; a = b + 4
def show(T, v, d=2):
    def f(i, d):
        k = T.k[i]
        if k is None: return 'fixed'
        return str(i) if not d else '(' + ' '.join(f(x, d - 1) if type(x) is int and 0 < x < len(T.k) and n and k[0] not in ('in', 'c', 'ch') else str(x)[:60] for n, x in enumerate(k)) + ')'
    r = []
    for k in range(4):
        w = v[4 * k:4 * k + 4]; c = T.cw(w); r.append('%x' % c if c is not None else f(T.word(w), d))
    return r[0] if r[0] == r[1] == r[2] == r[3] else str(r)
def check(prog, pcs, endpc, code, at, back, rom):
    """code: {address: word} of the whole new code, back: {address of new code of a trace: its original address}"""
    if not hasattr(prog, 'isret'): prog.isret = {prog.base + 4 * k + 4: 1 for k, i in enumerate(prog.I) if i.op in ('brsl', 'bisl')}
    esc = set(); flags = {}
    for q in range(8):
        T = Tab(); S = T.sym('in', 1, 0); M = Mem(S, rom, prog); M.esc = esc; M.taint = {}; M.oldflags = flags; exp, ne = original(prog, T, M, pcs, endpc)
        if ne <= esc and M.flags == flags: break
        esc = esc | ne; flags = M.flags
    else: raise Wrong('frames not stable')
    return newside(prog, T, M, code, at, back, exp)
