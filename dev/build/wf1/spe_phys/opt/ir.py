"""ir.py: one trace (list of original instructions in the order they are executed) as a graph of values: every value once, stack pushes and pops followed, moves and constants resolved.
Memory rules (see README): S = r1 at the head of the trace.  Places in stack frames that were made inside of the trace are private as long as no pointer to them was stored or given to a channel"""
from prog import *
W4 = lambda v: [v >> 96 & 0xffffffff, v >> 64 & 0xffffffff, v >> 32 & 0xffffffff, v & 0xffffffff]
V4 = lambda w: (w[0] & 0xffffffff) << 96 | (w[1] & 0xffffffff) << 64 | (w[2] & 0xffffffff) << 32 | w[3] & 0xffffffff
M128 = (1 << 128) - 1
SP4 = lambda x: V4([x] * 4)
def s32(x): x &= 0xffffffff; return x - (1 << 32) if x >> 31 else x
def by(v): return list(v.to_bytes(16, 'big'))
def bv(b): return int.from_bytes(bytes(b), 'big')
def shufbytes(a, b, m):
    A = by(a) + by(b); o = []
    for x in by(m): o.append(0 if x & 0xc0 == 0x80 else 0xff if x & 0xe0 == 0xc0 else 0x80 if x & 0xe0 == 0xe0 else A[x & 31])
    return bv(o)
def cmask(n, k):
    """insertion masks of cbd/chd/cwd/cdd for size n at place k"""
    m = list(range(16, 32)); k &= 16 - n; s = {1: [3], 2: [2, 3], 4: [0, 1, 2, 3], 8: list(range(8))}[n]; m[k:k + n] = s; return bv(m)
def w1(f): return lambda a, i: V4([f(x, i) for x in W4(a)])
def w2(f): return lambda a, b: V4([f(x, y) for x, y in zip(W4(a), W4(b))])
EV1 = {'ai': w1(lambda x, i: x + i), 'sfi': w1(lambda x, i: i - x), 'andi': w1(lambda x, i: x & i), 'ori': w1(lambda x, i: x | i & 0xffffffff), 'xori': w1(lambda x, i: x ^ i & 0xffffffff), 'ceqi': w1(lambda x, i: -(x == i & 0xffffffff)), 'cgti': w1(lambda x, i: -(s32(x) > i)), 'clgti': w1(lambda x, i: -(x > i & 0xffffffff)),
    'shli': w1(lambda x, i: x << (i & 63) if i & 63 < 32 else 0), 'rotmi': w1(lambda x, i: x >> (-i & 63) if -i & 63 < 32 else 0), 'rotmai': w1(lambda x, i: s32(x) >> min(-i & 63, 31)), 'roti': w1(lambda x, i: x << (i & 31) | x >> (32 - (i & 31))),
    'rotqbyi': lambda a, i: (a << 8 * (i & 15) | a >> 128 - 8 * (i & 15)) & M128, 'shlqbyi': lambda a, i: a << 8 * (i & 31) & M128 if i & 31 < 16 else 0, 'rotqmbyi': lambda a, i: a >> 8 * (-i & 31) if -i & 31 < 16 else 0, 'andbi': lambda a, i: bv([x & i & 255 for x in by(a)]), 'orbi': lambda a, i: bv([x | i & 255 for x in by(a)])}
EV2 = {'a': w2(lambda x, y: x + y), 'sf': w2(lambda x, y: y - x), 'and': lambda a, b: a & b, 'or': lambda a, b: a | b, 'xor': lambda a, b: a ^ b, 'nor': lambda a, b: ~(a | b) & M128, 'nand': lambda a, b: ~(a & b) & M128, 'andc': lambda a, b: a & ~b & M128, 'orc': lambda a, b: (a | ~b) & M128,
    'ceq': w2(lambda x, y: -(x == y)), 'cgt': w2(lambda x, y: -(s32(x) > s32(y))), 'clgt': w2(lambda x, y: -(x > y))}
MASKOP = {'cbd': 1, 'chd': 2, 'cwd': 4, 'cdd': 8, 'cbx': 1, 'chx': 2, 'cwx': 4, 'cdx': 8}
COMM = {'a', 'and', 'or', 'xor', 'nor', 'nand', 'eqv', 'ceq', 'ceqb', 'ceqh', 'ah', 'mpy', 'mpyu', 'mpyhh', 'mpyhhu', 'avgb', 'absdb'}
BYTESHIFT = {'rotqby': 'rotqbyi', 'shlqby': 'shlqbyi', 'rotqmby': 'rotqmbyi'}
def constgen(v):
    """instructions that make the constant v: list of (op, imm) of the shortest way, first alternative first; None = too long"""
    w = W4(v); r = []
    if w[0] == w[1] == w[2] == w[3]:
        x = w[0]
        if -32768 <= s32(x) < 32768: r.append(('il', s32(x)))
        elif x < 1 << 18: r.append(('ila', x))
        elif not x & 0xffff: r.append(('ilhu', x >> 16))
        elif x >> 16 == x & 0xffff: r.append(('ilh', x & 0xffff))
    b = by(v)
    if all(x in (0, 255) for x in b): r.append(('fsmbi', sum(1 << 15 - i for i in range(16) if b[i])))
    for n, o in ((4, 'cwd'), (2, 'chd'), (1, 'cbd'), (8, 'cdd')):
        for k in range(0, 16, n):
            if cmask(n, k) == v: r.append((o, k))
    return r
class Node:
    __slots__ = ('i', 'k', 'op', 'imm', 'a', 'pc', 'pos', 'base', 'off', 'priv', 'dep', 'regs', 'pend', 'to', 'dyn', 'cnt', 'enc', 'lvl', 'pb')
    def __init__(s, i, k, op, imm, a, pc, pos): s.i = i; s.k = k; s.op = op; s.imm = imm; s.a = a; s.pc = pc; s.pos = pos; s.base = s.off = None; s.priv = False; s.dep = []; s.regs = s.pend = s.to = s.dyn = None; s.cnt = 0; s.enc = None; s.lvl = None; s.pb = None
    def __repr__(s): return 'n%d:%s %s %s%s' % (s.i, s.k, s.op, s.imm if s.imm is not None else '', list(s.a))
ONLY = {True}
class Cut(Exception): pass
INV = {'brz': 'brnz', 'brnz': 'brz', 'brhz': 'brhnz', 'brhnz': 'brhz'}
IND = {'biz': 'brz', 'binz': 'brnz', 'bihz': 'brhz', 'bihnz': 'brhnz'}
class Build:
    """graph of the path pcs, then at endpc.  rom = (from, to) read only data of the program (values known), glob = (from, to) all fixed addresses of the program"""
    def __init__(s, prog, pcs, endpc, cnt=None, rom=None, esc=frozenset(), opt=None, oldflags={}):
        s.p = prog; s.pcs = pcs; s.endpc = endpc; s.N = []; s.vn = {}; s.rom = rom; s.escaped = esc; s.newesc = set(); s.opt = opt or {}; s.cntl = cnt or [0] * (len(pcs) + 1)
        s.R = [None] * 128; s.S = s.reg(1); s.lvl = 0; s.top = 0; s.frames = []; s.nframe = 0; s.known = {}; s.stores = []; s.loads = []; s.bar = None; s.lastexit = None; s.lasthalt = []; s.pend = {}; s.popesc = []; s.order = []; s.pc = pcs[0]; s.pos = 0; s.exits = []; s.flags = {}; s.oldflags = oldflags; s.taint = {}; s.barn = 0
        for s.pos, s.pc in enumerate(pcs): s.step(prog.ins(s.pc), pcs[s.pos + 1] if s.pos + 1 < len(pcs) else endpc)
        s.finish()
    # values
    def new(s, k, op, imm, a): n = Node(len(s.N), k, op, imm, tuple(a), s.pc if s.N else 0, s.pos if s.N else 0); s.N.append(n); return n.i
    def reg(s, r):
        if s.R[r] is None:
            key = ('in', r)
            if key not in s.vn: s.vn[key] = s.new('in', 'in', r, ()) if s.N else s.first(r)
            s.R[r] = s.vn[key]
        return s.R[r]
    def first(s, r): n = Node(0, 'in', 'in', r, (), 0, 0); s.N.append(n); return 0
    def const(s, v):
        key = ('const', v)
        if key not in s.vn: s.vn[key] = s.new('const', 'const', v, ())
        return s.vn[key]
    def cv(s, n): n = s.N[n]; return n.imm if n.k == 'const' else None
    def bo(s, n):
        """(base, offset) of word 0"""
        q = s.N[n]
        if q.k == 'const': return -1, W4(q.imm)[0]
        if q.op == 'ai': return q.a[0], q.imm
        return n, 0
    def val(s, op, imm, a):
        key = (op, imm, tuple(sorted(a)) if op in COMM else tuple(a))
        if key not in s.vn:
            s.vn[key] = s.new('op', op, imm, a)
            t = set()
            for x in a: t |= s.points(x)
            if t and not (op == 'ai' and a[0] == s.S): s.taint[s.vn[key]] = t
        return s.vn[key]
    def mk(s, op, imm, a):
        c = [s.cv(x) for x in a]
        if op in ('il', 'ila'): return s.const(SP4(imm))
        if op == 'ilhu': return s.const(SP4(imm << 16))
        if op == 'ilh': return s.const(SP4(imm << 16 | imm))
        if op == 'fsmbi': return s.const(bv([255 if imm >> 15 - i & 1 else 0 for i in range(16)]))
        if op == 'iohl' and c[0] is not None: return s.const(c[0] | SP4(imm))
        if op in MASKOP:                                                                     # insertion masks: only the low four bits of the address count
            if op[2] == 'd': b, o = s.bo(a[0]); o += imm
            else:
                b, o = s.bo(a[0]); b2, o2 = s.bo(a[1])
                if b == -1: b, o = b2, o + o2
                elif b2 == -1: o += o2
                else: b = None
            if b in (-1, s.S): return s.const(cmask(MASKOP[op], o & 15))
            if b is not None: imm = o; op = op[:2] + 'd'; a = (b,)
            if b is not None and not -64 <= imm < 64: imm = ((o & 15) if o & 15 < 64 else 0)
            return s.val(op, imm, a)
        if op in BYTESHIFT:
            b, o = s.bo(a[1])
            if b == -1 or (b == s.S and op == 'rotqby'): op = BYTESHIFT[op]; imm = o & (15 if op == 'rotqbyi' else 31); a = a[:1]; c = c[:1]
            elif op == 'rotqby' and s.N[a[1]].op == 'ai' and o & ~15: a = (a[0], s.mk('ai', o & 15, (b,)) if o & 15 else b); c = [s.cv(x) for x in a]
        if op == 'a':
            for x, y in ((0, 1), (1, 0)):
                if c[y] is not None:
                    w = W4(c[y])
                    if w[0] == w[1] == w[2] == w[3]: op, imm, a = 'ai', s32(w[0]), (a[x],); c = [s.cv(a[0])]; break
        if op == 'sf' and c[0] is not None:
            w = W4(c[0])
            if w[0] == w[1] == w[2] == w[3]: op, imm, a = 'ai', -s32(w[0]), (a[1],); c = [s.cv(a[0])]
        if op == 'ai':
            b, o = s.bo(a[0])
            if b >= 0 and s.N[a[0]].op == 'ai': a = (b,); imm = s32(o + imm); c = [s.cv(b)]
            if imm == 0: return a[0]
        if op in ('ori', 'orbi', 'orhi', 'xori', 'roti', 'shli', 'rotmi', 'rotmai', 'rotqbii', 'shlqbii') and imm == 0: return a[0]
        if op == 'andi' and imm == -1: return a[0]
        if op == 'rotqbyi':
            imm &= 15; q = s.N[a[0]]
            if q.op == 'rotqbyi': imm = (imm + q.imm) & 15; a = q.a; c = [s.cv(a[0])]
            if imm == 0: return a[0]
        if op in ('shlqbyi', 'rotqmbyi') and imm & 31 == 0: return a[0]
        if op in ('or', 'and') and a[0] == a[1]: return a[0]
        if op == 'or':
            if c[0] == 0: return a[1]
            if c[1] == 0: return a[0]
        if op == 'selb' and c[2] is not None:
            if c[2] == 0: return a[0]
            if c[2] == M128: return a[1]
        if op == 'shufb' and c[2] is not None:
            m = by(c[2])
            if m == list(range(16)): return a[0]
            if m == list(range(16, 32)): return a[1]
            if all(x < 16 for x in m): a = (a[0], a[0], a[2]); k = m[0]
            elif all(16 <= x < 32 for x in m): a = (a[1], a[1], s.const(bv([x - 16 for x in m]))); k = m[0] - 16; m = [x - 16 for x in m]
            else: k = None
            if k is not None and all(m[i] == (k + i) & 15 for i in range(16)): return s.mk('rotqbyi', k, a[:1])
            c = [s.cv(x) for x in a]
            if None not in c:
                v = shufbytes(*c)
                if constgen(v): return s.const(v)
        if a and None not in c:
            v = None
            if op in EV1 and len(a) == 1: v = EV1[op](c[0], imm)
            elif op in EV2 and len(a) == 2: v = EV2[op](c[0], c[1])
            elif op == 'selb': v = c[0] & ~c[2] | c[1] & c[2]
            if v is not None and (constgen(v) or len(set(W4(v))) == 1): return s.const(v)
        return s.val(op, imm, a)
    # memory
    def addr(s, i, pc):
        """(base, offset, form): form = ('a', address) | ('d', value, places of 16 bytes) | ('x', value, value)"""
        if i.op in ('lqr', 'stqr', 'lqa', 'stqa'): o = lsaddr(i, pc); return -1, o, ('a', o)
        if i.op in ('lqd', 'stqd'): b, o = s.bo(s.reg(i.ra)); o += 16 * i.imm
        else:
            x, y = s.reg(i.ra), s.reg(i.rb); b, o = s.bo(x); b2, o2 = s.bo(y)
            if b == -1: b, o = b2, o + o2
            elif b2 == -1: o += o2
            else:
                b = s.val('sum', None, tuple(sorted((b, b2)))); o += o2                      # word 0 of the sum: only a name, never computed by itself
                s.escape(b)
                return b, o, ('x', x, y)
        if b == -1: o &= 0x3fff0; return b, o, ('a', o)
        o = s32(o)
        if b == s.S: o &= ~15
        else: s.escape(b)
        lo = o & 15; k = (o - lo) >> 4
        if not -512 <= k < 512: return b, o, ('d', s.mk('ai', o, (b,)), 0)
        return b, o, ('d', s.mk('ai', lo, (b,)) if lo else b, k)
    def frame_of(s, o):
        """number of the stack frame made in this trace that holds offset o, None = older memory"""
        if o < s.lvl: return -1 if any(lo <= o < hi for lo, hi in s.popesc) else s.nframe                                                          # below r1: belongs to the frame that will be made next
        for lo, hi, n in reversed(s.frames):
            if lo <= o < hi: return n
        return None
    def rawprivate(s, b, o):
        if b != s.S or o >= s.top: return False
        f = s.frame_of(o); return f is not None and f >= 0 and f not in s.escaped
    def private(s, b, o):
        """a place that only this trace can see; an address that is normal memory at some other time of the trace (older or later frame) is normal memory all the time"""
        return s.oldflags.get(o, ONLY) == ONLY and s.rawprivate(b, o)
    def alias(s, x, y):
        """may the two places (base, offset, private) be the same memory?"""
        b1, o1, p1 = x; b2, o2, p2 = y
        if b1 == b2: return o1 == o2 if b1 in (-1, s.S) else abs(o1 - o2) < 16 and (o1 == o2 or o1 & 15 or o2 & 15)
        if p1 or p2: return False
        if {b1, b2} == {-1, s.S}: return False
        if s.rom:
            for b, o in ((b1, o1), (b2, o2)):
                if b == -1 and s.rom[0] <= o < s.rom[1]: return False
        return True
    def load(s, i):
        b, o, w = s.addr(i, s.pc)
        if b == -1 and s.rom and s.rom[0] <= o < s.rom[1]:
            k = (o - s.p.base) >> 2; v = V4(s.p.W[k:k + 4]); s.romaddr = getattr(s, 'romaddr', {}); s.romaddr.setdefault(v, o); return s.const(v)
        pr = s.private(b, o); key = (b, o)
        if b == s.S: s.flags.setdefault(o, set()).add(s.rawprivate(b, o))
        if key in s.known: return s.known[key]
        n = s.new('load', 'lqd', None, ()); q = s.N[n]; q.base = b; q.off = o; q.priv = pr; q.enc = w; q.a = tuple(x for x in w[1:] if w[0] == 'x') or ((w[1],) if w[0] == 'd' else ())
        q.dep = [t for t in s.stores if s.alias((b, o, pr), (s.N[t].base, s.N[t].off, s.N[t].priv))]
        if not pr and s.bar is not None: q.dep.append(s.bar)
        s.loads.append(n); s.known[key] = n; s.order.append(n)
        return n
    def points(s, v):
        """numbers of the stack frames of this trace that the value v may point into"""
        b, o = s.bo(v)
        if b == s.S:
            if o >= s.top: return set()
            f = s.frame_of(o); return {f} if f is not None and f >= 0 else set()
        return s.taint.get(v) or s.taint.get(b) or set()
    def store(s, i):
        b, o, w = s.addr(i, s.pc); v = s.reg(i.rt); pr = s.private(b, o); key = (b, o); me = (b, o, pr)
        for k in [k for k in s.known if k != key and s.alias(me, (k[0], k[1], s.private(*k)))]: del s.known[k]
        if b == s.S: s.flags.setdefault(o, set()).add(s.rawprivate(b, o))
        s.known[key] = v
        if not pr and not (b == s.S and i.ra == 1 and i.rt == 1): s.escape(v)
        if pr: s.pend[o] = (v, s.pos, s.pc); return
        if b == s.S: s.pend.pop(o, None)
        s.realstore(b, o, v, w)
    def realstore(s, b, o, v, w):
        n = s.new('store', 'stqd', None, (v,) + (w[1:] if w[0] == 'x' else (w[1],) if w[0] == 'd' else ())); q = s.N[n]; q.base = b; q.off = o; q.enc = w; me = (b, o, False)
        q.dep = list(s.stores) + [t for t in s.loads if s.alias(me, (s.N[t].base, s.N[t].off, s.N[t].priv))] + ([s.bar] if s.bar is not None else []) + ([s.lastexit] if s.lastexit is not None else [])
        s.stores.append(n); s.order.append(n); return n
    def escape(s, v):
        """a pointer into the stack leaves the trace (or is used in a way that cannot be followed): the frames it can point into are normal memory"""
        s.newesc |= s.points(v)
    def barrier(s, op, imm, a):
        n = s.new('chan', op, imm, a); q = s.N[n]; q.dep = list(s.stores) + [t for t in s.loads if not s.N[t].priv] + ([s.bar] if s.bar is not None else []) + ([s.lastexit] if s.lastexit is not None else []) + s.lasthalt
        if a: s.escape(a[0])
        s.known = {k: v for k, v in s.known.items() if s.private(*k)}; s.stores = []; s.loads = [t for t in s.loads if s.N[t].priv]; s.bar = n; s.order.append(n); return n
    # steps
    def setr1(s, v):
        b, o = s.bo(v)
        if b != s.S or o & 15: raise Cut(s.pos)
        if o < s.lvl: s.frames.append((o, s.lvl, s.nframe)); s.nframe += 1
        elif o > s.lvl:
            f = []
            for lo, hi, n in s.frames:
                if n in s.escaped or n in s.newesc: s.popesc.append((lo, min(hi, o)))
                if hi <= o: continue
                f.append((max(lo, o), hi, n))
            s.frames = f; s.top = max(s.top, o)
            s.popped = o
        s.lvl = o
    def exit(s, op, c, to, dyn=None, ret=0):
        """branch that leaves the trace: op on value c, going to the original address to (or to the value of register dyn)"""
        k = s.cv(c)
        if k is not None:                                                                    # decided
            w = W4(k)[0]; z = w == 0 if op in ('brz', 'brnz') else w & 0xffff == 0
            if (op in ('brz', 'brhz')) == z: raise Cut(s.pos)                              # always leaves: this way cannot happen
            return
        n = s.new('exit', op, None, (c,)); q = s.N[n]; q.dep = list(s.stores) + ([s.lastexit] if s.lastexit is not None else []) + ([s.bar] if s.bar is not None else []) + s.lasthalt; s.lasthalt = []
        q.to = to; q.dyn = dyn; q.lvl = s.lvl; s.snap(q, to, ret); s.lastexit = n; s.exits.append(n); s.order.append(n); q.cnt = s.cntl[s.pos] - (s.cntl[s.pos + 1] if s.pos + 1 < len(s.cntl) else 0)
    def snap(s, q, to, ret=0):
        L = s.p.livein(to) & (s.p.retregs if ret else ALL) if to is not None else s.p.retlive | 1 | ((1 << q.dyn) if q.dyn is not None else 0); q.regs = {}
        for r in range(128):
            if L >> r & 1: q.regs[r] = s.reg(r)
        q.regs[1] = s.reg(1); rb = s.p.reads_below(to) if to is not None else (); q.pend = []
        for o, (v, pos, pc) in s.pend.items():
            if o >= s.lvl or rb is None or o - s.lvl in rb: q.pend.append((o, v))
    def halt(s, i):
        a = tuple(s.reg(x) for x in i.src); c = [s.cv(x) for x in a]
        if c[0] is not None and i.op == 'heqi' and W4(c[0])[0] != i.imm & 0xffffffff: return
        key = ('halt', i.op, i.imm, a)
        if key in s.vn: return                                                               # the same test was made before
        if s.opt.get('nohalt'): return
        n = s.new('halt', i.op, i.imm, a); s.vn[key] = n; q = s.N[n]; q.dep = [s.lastexit] if s.lastexit is not None else []; s.lasthalt.append(n); s.order.append(n)
    def step(s, i, nx):
        o = i.op; pc = s.pc; f = pc + 4
        if o in ('nop', 'lnop', 'hbrr', 'hbr', 'hbra'): return
        if o in LOAD: v = s.load(i); return s.set(i.rt, v)
        if o in STORE: return s.store(i)
        if o in ('br', 'bra'): return
        if o in ('brsl', 'brasl'): return s.set(i.rt, s.const((pc + 4) << 96))
        if o == 'bisl': t = s.reg(i.ra); s.guard(t, nx, i.ra, pc); return s.set(i.rt, s.const((pc + 4) << 96))
        if o in ('brz', 'brnz', 'brhz', 'brhnz'):
            t = target(i, pc)
            if t == f: return
            if nx == f: s.exit(o, s.reg(i.rt), t)
            else: s.exit(INV[o], s.reg(i.rt), f)
            return
        if o == 'bi':
            if nx is None: return
            t = s.reg(i.ra)
            if s.pos == len(s.pcs) - 1 and s.cv(t) is None: s.endpc = None; return            # a return to an unknown place at the end of the trace
            return s.guard(t, nx, i.ra, pc if i.ra else None)                                # a jump through another register than r0 is no return: its place reads arguments, so the original jump is carried out by the original
        if o in IND:
            t = s.reg(i.ra); c = s.reg(i.rt); b = s.cv(t)
            if nx == f: s.exit(IND[o], c, W4(b)[0] & ~3 if b is not None else None, None if b is not None else i.ra, ret=1)
            else: s.exit(INV[IND[o]], c, f); s.guard(t, nx, i.ra, pc if i.ra else None)
            return
        if o in ('rdch', 'rchcnt'): return s.set(i.rt, s.barrier(o, i.imm, ()))
        if o == 'wrch': s.barrier(o, i.imm, (s.reg(i.rt),)); return
        if o in ('sync', 'dsync'): s.barrier(o, None, ()); return
        if o in ('heq', 'heqi', 'hgt', 'hgti', 'hlgt', 'hlgti'): return s.halt(i)
        if o in ('stop', 'stopd', 'iret', 'bisled', 'bad', 'mfspr', 'mtspr', 'fscrrd', 'fscrwr'): raise Cut(s.pos)
        s.set(i.dst, s.mk(o, i.imm, tuple(s.reg(x) for x in i.src)))
    def guard(s, t, nx, r, at=None):
        b = s.cv(t)
        if b is not None:
            if W4(b)[0] & ~3 != nx: raise Cut(s.pos)
            return
        s.exit('brz', s.val('ceq', None, (t, s.const(SP4(nx)))), at, None if at is not None else r)
    def set(s, r, v):
        if r == 1: s.setr1(v)
        s.R[r] = v
    def finish(s):
        n = s.new('end', 'end', None, ()); q = s.N[n]; q.to = s.endpc; q.dyn = None
        if s.endpc is None:                                                                  # ends with a return to an unknown place
            i = s.p.ins(s.pcs[-1])
            if i.op != 'bi' or i.ra: raise Cut(len(s.pcs) - 1)
            q.dyn = i.ra
        q.lvl = s.lvl; s.snap(q, s.endpc); s.end = q; keep = q.pend; q.pend = []
        s.pc = s.pcs[-1]
        # private places that are still alive at the end: real stores, at the end (behind the last exit)
        for o, v in sorted(keep): s.realstore(s.S, o, v, ('d', s.S, o >> 4))
        q.dep = list(s.stores) + ([s.lastexit] if s.lastexit is not None else []) + ([s.bar] if s.bar is not None else []) + s.lasthalt; s.order.append(n)
def build(prog, pcs, endpc, cnt=None, rom=None, opt=None):
    """repeat until the set of escaped frames is stable; shorten the path when something cannot be followed"""
    esc = frozenset(); flags = {}
    while True:
        try:
            b = Build(prog, pcs, endpc, cnt, rom, esc, opt, flags)
        except Cut as e:
            k = e.args[0]
            if k < 4: return None
            endpc = pcs[k]; pcs = pcs[:k]; esc = frozenset(); flags = {}; continue
        if b.newesc <= esc and b.flags == flags: return b
        esc = esc | b.newesc; flags = b.flags
