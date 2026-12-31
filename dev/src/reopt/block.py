"""block.py: new code for one block of a function.

make() gets the value numbers of the block (func.py) and what has to be in which register at its end, and
  1. goes backwards over the old instructions and keeps those whose effect or result is needed. Every operand is taken from the oldest place that holds the same value, addresses are written as
     register + displacement with the oldest register that fits: copies, zero extensions and additions that nobody needs any more simply are not kept,
  2. builds the order that has to be kept (values, fixed registers, memory),
  3. lets the list scheduler (model.py) choose an order and gives every value a register.
Result: words, the registers it needs at its begin, the private stack bytes it needs at its begin. When something does not work out: None, then the old instructions stay (old())."""
import numpy as np
from vals import *
from dec import dec, I, CR0, CR1, CR6, CA, CTR, LR
from needs import VOL, NONV, ARGS, LRB, bits
from model import C as CLS, NS, ND, simul, lsched, priority, LAT, KIND, AGEN, LDAGEN, CRV, VSU, SDATA, LHS, VQ
FIXED = bits(1, 2, 13, *range(96, 107)); FIXLIST = [1, 2, 13] + list(range(96, 107)); ALLOC = [r for r in range(96) if r not in (1, 2, 13)]; ALLOCM = bits(*ALLOC)
TEMPS = {0: [11, 12, 10, 9, 8, 7, 6, 5, 4, 3, 0], 32: list(range(45, 31, -1)), 64: [64 + i for i in range(19, -1, -1)]}; SAVED = {0: list(range(31, 13, -1)), 32: list(range(63, 45, -1)), 64: list(range(95, 83, -1))}
X2D = {23: (32, 0), 87: (34, 0), 279: (40, 0), 343: (42, 0), 535: (48, 0), 599: (50, 0), 151: (36, 0), 215: (38, 0), 407: (44, 0), 663: (52, 0), 727: (54, 0), 21: (58, 0), 149: (62, 0), 341: (58, 2)}      # indexed form -> form with displacement
D2X = {(o, x): k for k, (o, x) in X2D.items()}
OPT = dict(fold=1, forward=1, toc=1, deadstore=1, sched=1, index=0, own=1)           # the transformations that can be switched off; index = register + register addresses whose sum is not proven to stay below 2^32;
                                                                                     # own = also functions of the game that somebody has changed already or that lead into our own code and back (see reopt.py)
TOC = 0xdf1e60


class NoWay(Exception): pass


def bank(r): return r & 96


class Node:
    """an instruction of the new code: w word without register numbers; u [(value or register, bit position, may not be r0, fixed)]; d [(value, position)]; fu / fd fixed registers read / written; tie = (operand, result) in one register;
    m memory cell (base, offset, size, store, private) or None; ext = keeps its place among the loads and stores others can see; adr = numbers of the operands that make the address; pref = register of the old code; a = old address"""
    __slots__ = ('w', 'c', 'u', 'd', 'fu', 'fd', 'tie', 'm', 'ext', 'adr', 'pref', 'a', 'o')

    def __init__(s, w, c, u, d, fu=0, fd=0, tie=None, m=None, ext=False, adr=(), pref=(), a=0, o=0): s.w = w; s.c = c; s.u = u; s.d = d; s.fu = fu; s.fd = fd; s.tie = tie; s.m = m; s.ext = ext; s.adr = adr; s.pref = pref; s.a = a; s.o = o


def clsname(i):
    c = i.c
    return 'mc' if c == 'fxrc' and i.w >> 26 in (20, 21, 23, 30) else c


def cells(m): return ((1 << m[2]) - 1) << (m[1] + 4096)                              # private bytes as a set, offset -4096 .. (larger frames: see Block.__init__)


class Block:
    def __init__(s, F, b, LO, PL, allowed, opt=OPT, stat=None):
        """LO = {register: value} at the end, PL = private bytes needed at the end, allowed = registers whose old content may be used at the begin"""
        s.F = F; s.b = b; s.LO = LO; s.PL = PL; s.allowed = allowed; s.opt = opt; s.V = F.V; s.recs = F.recs[b]; s.facts = F.facts[b]; s.inn = F.inn[b]; s.age = F.age[b]; s.stat = stat if stat is not None else {}
        V = s.V; inn = s.inn; s.inr = {}; s.junkin = {}
        for r in ALLOC:
            if allowed >> r & 1:
                if inn[r] in F.junk: s.junkin[inn[r]] = r
                else: s.inr.setdefault(inn[r], []).append(r)
        s.first = {v: -1 for v in s.inr}; s.who = {}; s.fdef = []; cur = {r: -1 for r in FIXLIST}
        for k, q in enumerate(s.recs):
            s.fdef.append({r: cur[r] for r in q.i.u if FIXED >> r & 1})
            for j, (r, v) in enumerate(zip(q.i.d, q.d)):
                if FIXED >> r & 1: cur[r] = k
                elif v not in s.first: s.first[v] = k; s.who[v] = (k, j)
        s.cur = cur; s.base = {}
        for v in s.first: s.base.setdefault(V.lb[v], []).append(v)
        s.need = set(); s.needf = set(); s.lif = 0; s.nodes = []; s.pas = {}; s.homes = []; s.syn = -1; s.tocs = 0

    # ---- 1. which instructions, which operands ---------------------------------------------------------------------------------------------
    def key(s, v):
        k = s.first[v]
        if k >= 0: return (3, k)
        return (0, 0) if v in s.need else (1, min(s.age[r] for r in s.inr[v]))

    def pick(s, v, low, k, r):
        """operand with the value v (low: only the low 32 bits count) for old instruction k, that takes it from register r -> (value, fixed register or -1)"""
        V = s.V; q = s.recs[k] if k < len(s.recs) else None
        if FIXED >> r & 1: return v, r
        best = None
        if low:
            for x in s.base.get(V.lb[v], ()):
                if V.lo_[x] == V.lo_[v] and s.first[x] < k:
                    y = s.key(x)
                    if best is None or y < best[0]: best = y, x
        elif v in s.first and s.first[v] < k: best = 0, v
        if best is None:
            if v in s.junkin and s.junkin[v] == r: s.need.add(v); return v, -1
            raise NoWay('value without a place')
        s.need.add(best[1]); return best[1], -1

    def fold(s, A, w, form):
        """displacement that makes the address A out of the value w, or None"""
        V = s.V
        if V.b[w] == V.b[A]: d = s64(V.o[A] - V.o[w])
        else:
            d = s32(V.lo_[A] - V.lo_[w]); lo, hi = V.iv(w, s.facts)
            if lo + d < -0x8000 or hi + d > 0x10000ffff:
                if -32768 <= d <= 32767: s.stat['range'] = s.stat.get('range', 0) + 1
                return None
        return d if -32768 <= d <= 32767 and (form != 'ds' or not d & 3) else None

    def address(s, q, k, form):
        """best register + displacement for the memory access q -> (value, fixed, displacement) or None"""
        V = s.V; A = q.m[7]; best = None; ds = form == 'ds'
        for r, v in ((1, q.r1), (2, q.r2), (13, s.inn[13])):
            if V.lb[v] == V.lb[A]:
                if r == 2 and (s.fdef2(k, 2) >= 0 or V.b[v]): continue
                d = s.fold(A, v, form)
                if d is not None and (best is None or best[0] > (0, 0, 0)): best = (0, 0, 0), v, r, d
        for w in s.base.get(V.lb[A], ()):
            if s.first[w] < k:
                d = s.fold(A, w, form)
                if d is not None:
                    y = s.key(w) + (abs(d),)
                    if best is None or y < best[0]: best = y, w, -1, d
        return best and best[1:]

    def fdef2(s, k, r):
        """number of the old instruction that wrote fixed register r last before instruction k, -1 = none in this block"""
        for j in range(k - 1, -1, -1):
            if r in s.recs[j].i.d: return j
        return -1

    def fix(s, node, r, k):
        """node reads the fixed register r as it is in front of old instruction k"""
        node.fu |= 1 << r; j = s.fdef2(k, r)
        if j < 0: s.lif |= 1 << r
        else: s.needf.add((j, r))

    def live(s, q): return bool(s.PL >> (q.m[1] + s.shift) & ((1 << q.m[2]) - 1))

    def select(s):
        F, V, opt = s.F, s.V, s.opt; recs = s.recs; n = len(recs); s.shift = F.shift; junk = F.junk; term = F.term[s.b]
        for r in FIXLIST:
            if term is not None and term.um >> r & 1:
                if s.cur[r] < 0: s.lif |= 1 << r
                else: s.needf.add((s.cur[r], r))
        for r, v in sorted(s.LO.items()):
            if FIXED >> r & 1:
                if s.cur[r] < 0: s.lif |= 1 << r
                else: s.needf.add((s.cur[r], r))
            elif v in junk: continue
            elif s.inn[r] == v and s.allowed >> r & 1: s.pas[r] = v; s.need.add(v)
            else: s.homes.append((r, v))
        for r, v in s.homes:
            if v not in s.first: raise NoWay('value for r%d without a place' % r)
            s.need.add(v)
        for k in range(n - 1, -1, -1):
            q = recs[k]; i = q.i; kk = i.k; alive = []
            for j, v in enumerate(q.d):
                r = i.d[j]
                if FIXED >> r & 1:
                    if (k, r) in s.needf: alive.append(j)
                elif v in s.need and s.who.get(v) == (k, j): alive.append(j)
            r1w = i.dm & 2
            if kk == 'st':
                if q.m[4] and not r1w and q.m[1] < 0 and not s.live(q) and opt['deadstore']: s.stat['store'] = s.stat.get('store', 0) + 1; continue
            elif kk == 'ld':
                if not alive and (q.m[4] or q.fw is not None and opt['forward']): continue
            elif kk == 'op' and not alive and not r1w: continue
            s.node(k, q, alive)
        s.nodes.reverse()

    def node(s, k, q, alive):
        V = s.V; i = q.i; w = i.w; t = i.t; opt = s.opt; low = i.l
        # results
        d = []; pref = []; fd = 0; own = 0
        for j, v in enumerate(q.d):
            r = i.d[j]
            if FIXED >> r & 1:
                fd |= 1 << r
                if i.ds[j] >= 0: own |= r << i.ds[j]
                continue
            if j not in alive: v = s.syn; s.syn -= 1                                    # nobody needs it, but it has to go somewhere
            d.append((v, i.ds[j])); pref.append(r); w &= ~(31 << i.ds[j]) if i.ds[j] >= 0 else -1
        if i.w == 0xe8410028 and opt['toc'] and not V.b[q.d[0]] and V.o[q.d[0]] == TOC:             # r2 is always the same number: no way over the stack
            x = min((x for x in s.base.get(0, ()) if s.first[x] < k and -32768 <= TOC - V.o[x] <= 32767), key=s.key, default=None); s.stat['toc'] = s.stat.get('toc', 0) + 1; s.tocs += 1
            if x is not None: s.need.add(x); s.nodes.append(Node(0x38400000 | TOC - V.o[x] & 0xffff, 'fx', [(x, 16, 1, -1)], [], 0, 4, a=q.a, o=k)); return
            x = s.syn; s.syn -= 1; s.nodes.append(Node(0x38401e60, 'fx', [(x, 16, 1, -1)], [], 0, 4, a=q.a, o=k)); s.nodes.append(Node(0x3c0000df, 'fx', [], [(x, 21)], pref=[11], a=q.a, o=k)); return
        N = Node(0, clsname(i), [], d, 0, fd, None, None, False, (), pref, q.a, k); s.nodes.append(N)
        if i.m:
            lb, off, size, isst, priv, B, o, A = q.m; ib, disp, ix, sz, ty, iv, form = i.m; N.m = q.m[:5]; N.ext = not priv
            if priv:
                m = ((1 << size) - 1) << (off + s.shift)
                if isst: s.PL &= ~m
                else: s.PL |= m
            if i.dm & 2:                                                               # stdu r1: stays as it is
                N.w = w & ~(31 << 21); v, f = s.pick(q.u[iv], low[iv], k, i.u[iv]); N.u.append((v, 21, 0, f))
                if f >= 0: s.fix(N, f, k)
                s.fix(N, 1, k); return
            w = w & ~(31 << 21) | own
            if isst:
                r = i.u[iv]; v, f = s.pick(q.u[iv], low[iv], k, r); N.u.append((v, 21, 0, f))
                if f >= 0: s.fix(N, f, k)
            xo = w >> 1 & 1023; got = None
            if form:
                if opt['fold']: got = s.address(q, k, form)
                f2, w2 = form, w & ~(0xfffc if form == 'ds' else 0xffff)
            elif xo in X2D and ty in 'zsfd' and opt['fold']:
                op, x2 = X2D[xo]; f2 = 'ds' if op in (58, 62) else 'd'; w2 = op << 26 | x2 | own; got = s.address(q, k, f2)
            if got is not None:
                v, f, dd = got; N.w = w2 & ~(31 << 16) | dd & 0xffff; N.adr = (len(N.u),)
                if f2 == 'ds': N.w = w2 & ~(31 << 16) | dd & 0xfffc
                if f >= 0: N.u.append((v, 16, 0, f)); s.fix(N, f, k)
                else: N.u.append((v, 16, 1, -1)); s.need.add(v)
                return
            if not form and ib >= 0 and opt['fold'] and ty in 'veu':                      # one register that holds the whole address
                best = None
                for x in s.base.get(V.lb[A], ()):
                    if s.first[x] < k and V.lo_[x] == V.lo_[A] and s.fold(A, x, 'd') == 0:
                        y = s.key(x)
                        if best is None or y < best[0]: best = y, x
                if best and best[0][0] < 3:
                    N.w = w & ~(31 << 16) & ~(31 << 11); N.adr = (len(N.u),); N.u.append((best[1], 11, 0, -1)); s.need.add(best[1]); return
            if not form and ib < 0 and opt['fold']:                                       # 0 + register: any register that holds the address
                best = None
                for x in s.base.get(V.lb[A], ()):
                    if s.first[x] < k and s.fold(A, x, 'd') == 0:
                        y = s.key(x)
                        if best is None or y < best[0]: best = y, x
                if best: N.w = w & ~(31 << 11); N.adr = (len(N.u),); N.u.append((best[1], 11, 0, -1)); s.need.add(best[1]); return
            adr = []
            if ib >= 0:
                v, f = s.pick(q.u[ib], False, k, i.u[ib]); w &= ~(31 << 16); adr.append(len(N.u)); N.u.append((v, 16, 1, f))
                if f >= 0: s.fix(N, f, k)
            if ix >= 0:
                v, f = s.pick(q.u[ix], False, k, i.u[ix]); w &= ~(31 << 11); adr.append(len(N.u)); N.u.append((v, 11, 0, f))
                if f >= 0: s.fix(N, f, k)
            N.w = w; N.adr = tuple(adr); return
        if i.k == 'side': N.ext = True
        if t is not None and t[0] in ('addi', 'add', 'sub', 'li') and d and len(d) == 1 and d[0][0] >= 0 and not (fd >> CA & 1 and (k, CA) in s.needf) and not fd >> CR0 & 1 and not i.dm & 2:
            N.fd = 0; N.c = 'fx'; v = d[0][0]; N.d = [(v, 21)]
            # value = base + displacement with the oldest base
            best = None
            for r, x in ((1, q.r1), (2, q.r2), (13, s.inn[13])):
                if V.b[x] == V.b[v] and not (r == 2 and s.fdef2(k, 2) >= 0):
                    dd = s64(V.o[v] - V.o[x])
                    if -32768 <= dd <= 32767 and opt['fold']: best = (0, 0), x, r, dd
            if not V.b[v] and -32768 <= V.o[v] <= 32767: N.w = 14 << 26 | V.o[v] & 0xffff; return
            if not V.b[v] and not V.o[v] & 0xffff and -(1 << 31) <= V.o[v] < 1 << 31: N.w = 15 << 26 | V.o[v] >> 16 & 0xffff; return
            if opt['fold']:
                for x in s.base.get(V.lb[v], ()):
                    if s.first[x] < k and V.b[x] == V.b[v]:
                        dd = s64(V.o[v] - V.o[x])
                        if -32768 <= dd <= 32767 or not dd & 0xffff and -(1 << 31) <= dd < 1 << 31:
                            y = s.key(x)
                            if best is None or y < best[0]: best = y, x, -1, dd
            if best:
                _, x, r, dd = best; N.w = 14 << 26 | dd & 0xffff if -32768 <= dd <= 32767 else 15 << 26 | dd >> 16 & 0xffff; N.u.append((x, 16, 0 if r >= 0 else 1, r))
                if r >= 0: s.fix(N, r, k)
                else: s.need.add(x)
                return
            if t[0] == 'addi':
                x, f = s.pick(q.u[0], False, k, i.u[0]); N.w = 14 << 26 | t[1] & 0xffff if i.w >> 26 != 15 else 15 << 26 | i.w & 0xffff; N.u.append((x, 16, 1, f))
                if f >= 0: s.fix(N, f, k)
                return
            x, f = s.pick(q.u[0], False, k, i.u[0]); y, g = s.pick(q.u[1], False, k, i.u[1]); N.w = 31 << 26 | (266 if t[0] == 'add' else 40) << 1; N.u += [(x, 16, 0, f), (y, 11, 0, g)]
            if f >= 0: s.fix(N, f, k)
            if g >= 0: s.fix(N, g, k)
            return
        for j, (v, r) in enumerate(zip(q.u, i.u)):
            if FIXED >> r & 1:
                p = i.s[j]
                if r >= 96: s.fix(N, r, k); continue
                N.u.append((v, p, 0, r)); s.fix(N, r, k); w &= ~(31 << p) if p >= 0 else -1; continue
            x, f = s.pick(v, low[j], k, r); p = i.s[j]
            if p >= 0: w &= ~(31 << p)
            if i.tie and i.tie[0] == j: N.tie = (len(N.u), 0)
            N.u.append((x, p, 1 if i.z[j] else 0, -1))
        if i.t is not None and i.t[0] == 'copy' and w >> 26 == 31: w = 24 << 26                                             # or -> ori (or rx,rx,rx can be a hint)
        N.w = w
        if i.k == 'side' and i.c in ('dcbt', 'dcbz', 'resv'): N.adr = tuple(j for j, x in enumerate(N.u) if x[1] in (16, 11))
        if (fd >> CR0 & 1) and i.t is not None and (k, CR0) not in s.needf and i.w >> 26 != 13: N.w &= ~1; N.fd &= ~(1 << CR0); N.c = 'fx'

    # ---- 2. order that has to be kept ---------------------------------------------------------------------------------------------------------
    def copy(s, v, home):
        """instruction that puts the value v into the register home"""
        b = bank(home); x = s.syn; s.syn -= 1; w, p, q = ((24 << 26, 21, 16), (0xfc000090, 11, 21), (0x10000484, 16, 21))[b >> 5]; N = Node(w, 'fx' if b == 0 else 'fmr' if b == 32 else 'vs', [(v, p, 0, -1)], [(x, q)], pref=[home], o=len(s.recs))
        if b == 64: N.u = [(v, 16, 0, -1), (v, 11, 0, -1)]
        return N, x

    def order(s):
        """edges, homes; the terminating instruction becomes the last node"""
        F, V = s.F, s.V; term = F.term[s.b]; T = Node(term.w, term.c, [], [], term.um & FIXED, 0) if term is not None else Node(0x60000000, 'nop', [], [])
        s.term = term is not None; fl = 0
        for r in s.LO:
            if FIXED >> r & 1: fl |= 1 << r
        s.home = {}; home = s.home; prov = {}
        N = s.nodes
        for j, n in enumerate(N):
            for v, p in n.d: prov[v] = n
        # which register for the values needed at the end
        by = {}
        for r, v in s.homes: by.setdefault(v, []).append(r)
        s.start = {}                                                                                       # value at the begin -> register
        for r, v in s.pas.items():
            if v not in s.start or s.age[r] < s.age[s.start[v]]: s.start[v] = r
        for v in s.need:
            if s.first.get(v, 0) < 0 and v not in s.start: s.start[v] = min(s.inr[v], key=lambda r: s.age[r])
            elif v in s.junkin and v not in s.start and v not in s.first: s.start[v] = s.junkin[v]
        extra = []
        for v, R in by.items():
            c = V.o[v] if v >= 0 and not V.b[v] and R[0] < 32 else None; cheap = c is not None and (-32768 <= c <= 32767 or not c & 0xffff and -(1 << 31) <= c < 1 << 31)
            if v in s.start: rest = R
            else:
                k, j = s.who[v]; r = s.recs[k].i.d[j]
                if r not in R: r = R[0]
                home[v] = r; rest = [x for x in R if x != r]
            for r in rest:
                if cheap: x = s.syn; s.syn -= 1; n = Node(14 << 26 | c & 0xffff if -32768 <= c <= 32767 else 15 << 26 | c >> 16 & 0xffff, 'fx', [], [(x, 21)], pref=[r], o=len(s.recs))
                else: n, x = s.copy(v, r)
                home[x] = r; extra.append(n); prov[x] = n
        N += extra; N.append(T); s.fixlast = fl
        # one register for operand and result (rlwimi): the operand must die there, all its other readers come first
        s.same = {}; s.X = []; s.edges(N, prov)
        for n in [n for n in N if n.tie]:
            iu, idd = n.tie; x = n.u[iu][0]; y = n.d[idd][0]; others = [m for m in N if m is not n and any(q[0] == x and q[3] < 0 for q in m.u)]; twice = sum(1 for q in n.u if q[0] == x and q[3] < 0) > 1; ok = not twice and x not in home and x not in s.same.values()
            if x in s.start: ok = ok and s.start[x] not in s.pas and home.get(y, s.start[x]) == s.start[x]
            if ok and others: R = s.reach(n); ok = not any(id(m) in R for m in others)
            if ok: s.X += [(m, n, 0) for m in others]
            else:
                c, z = s.copy(x, home.get(y, n.pref[idd])); c.o = n.o; c.fu = 0; N.insert(N.index(n), c); n.u[iu] = (z,) + n.u[iu][1:]; prov[z] = c; x = z
            s.same[y] = x; s.edges(N, prov)
        for y in list(home):
            t = y
            while t in s.same: t = s.same[t]
            if t != y and t not in s.start: home[t] = home[y]
        # a value that has to end in register h has to wait for the last reader of what is in h at the begin
        inh = {r: v for v, r in s.start.items()}
        for v, h in list(home.items()):
            w = inh.get(h)
            if v in s.same or w is None or w == v: continue                                          # tied: its register is taken where the chain begins
            if h in s.pas: raise NoWay('register %d needed twice' % h)
            d = prov[v]; readers = [m for m in N if m is not d and any(q[0] == w and q[3] < 0 for q in m.u)]
            if not readers: continue
            R = s.reach(d); late = [m for m in readers if id(m) in R]
            if late:
                if any(m.tie and m.u[m.tie[0]][0] == w for m in late): raise NoWay('tied')
                c = next((m for m in extra if m in N and len(m.d) == 1 and m.u and m.u[0][0] == w and m.w in (24 << 26, 0xfc000090, 0x10000484) and id(m) not in R and home.get(m.d[0][0]) != h and m not in late), None)
                if c is not None: z = c.d[0][0]; readers = [m for m in readers if id(m) not in R]       # there is a copy already (a register that has to hold it at the end)
                else: c, z = s.copy(w, h); N.insert(0, c); c.o = -1; prov[z] = c; readers = [m for m in readers if id(m) not in R] + [c]
                for m in late: m.u = [(z,) + q[1:] if q[0] == w and q[3] < 0 else q for q in m.u]
            s.X += [(m, d, 0) for m in readers]; s.edges(N, prov)

    def reach(s, a):
        out = {}; R = {id(a)}; st = [a]
        for e in s.E: out.setdefault(id(e[0]), []).append(e[1])
        while st:
            for y in out.get(id(st.pop()), ()):
                if id(y) not in R: R.add(id(y)); st.append(y)
        return R

    def edges(s, N, prov):
        """(from, to, kind): 0 order only, 1 value, 2 value that makes an address, 3 memory (load behind a store to the same place)"""
        s.E = E = list(s.X)
        for n in N:
            for j, (v, p, z, f) in enumerate(n.u):
                if f < 0 and v in prov and prov[v] is not n: E.append((prov[v], n, 2 if j in n.adr else 1))
        read = 0
        for n in N: read |= n.fu
        read |= s.fixlast; last = {}; use = {}; T = N[-1]
        for n in N:
            fu = n.fu | (s.fixlast if n is T else 0)
            for r in FIXLIST:
                m = 1 << r
                if fu & m:
                    if r in last: E.append((last[r], n, 1 if n.fu & m else 0))
                    use.setdefault(r, []).append(n)
            for r in FIXLIST:
                m = 1 << r
                if n.fd & m and read & m:
                    for x in use.get(r, ()):
                        if x is not n: E.append((x, n, 0))
                    if r in last and last[r] is not n: E.append((last[r], n, 0))
                    last[r] = n; use[r] = []
        pe = None; P = []
        for n in N:
            if n.ext:
                if pe is not None: E.append((pe, n, 0))
                pe = n
            if n.m and n.m[4]:
                for x in P:
                    if (x.m[3] or n.m[3]) and x.m[1] < n.m[1] + n.m[2] and n.m[1] < x.m[1] + x.m[2]: E.append((x, n, 3 if x.m[3] and not n.m[3] else 0))
                P.append(n)

    # ---- 3. order and registers -----------------------------------------------------------------------------------------------------------------
    def arrays(s):
        N = s.nodes; n = len(N); vi = {}; s.vi = vi
        ix = lambda v: vi.setdefault(v, len(vi))
        cls = np.array([CLS[x.c] for x in N], np.int64); src = np.full((n, NS), -1, np.int64); adr = np.zeros((n, NS), np.int64); dst = np.full((n, ND), -1, np.int64); crd = np.zeros((n, ND), np.int64); cb = np.zeros(n, np.int64); co = np.zeros(n, np.int64); cs = np.zeros(n, np.int64)
        last = {}
        for j, x in enumerate(N):
            q = 0
            for y, (v, p, z, f) in enumerate(x.u):
                if q < NS: src[j, q] = ix(('F', f, last.get(f, -1))) if f >= 0 else ix(v); adr[j, q] = y in x.adr; q += 1
            for r in range(96, 107):
                if x.fu >> r & 1 and q < NS: src[j, q] = ix(('F', r, last.get(r, -1))); q += 1
            q = 0
            for v, p in x.d: dst[j, q] = ix(v); q += 1
            for r in FIXLIST:
                if x.fd >> r & 1:
                    last[r] = j
                    if q < ND: dst[j, q] = ix(('F', r, j)); crd[j, q] = 96 <= r < 104; q += 1
            if x.m: cb[j], co[j], cs[j] = x.m[0], x.m[1], x.m[2]
        pos = {id(x): j for j, x in enumerate(N)}; E = [(pos[id(a)], pos[id(b)], k) for a, b, k in s.E]
        s.A = (cls, src, adr, dst, crd, cb, co, cs); s.out = np.array([vi[v] for v in s.home if v in vi], np.int64); s.nv = len(vi); return E

    def schedule(s, odd):
        """-> list of (cycles, order), the fastest first"""
        N = s.nodes; n = len(N); E = s.arrays(); ps = np.array([e[0] for e in E], np.int64); pe = np.array([e[1] for e in E], np.int64); pl = np.zeros(len(E)); cls = s.A[0]
        for j, (a, b, k) in enumerate(E):
            if k == 0: continue
            c = cls[a]; l = LAT[c]
            if k == 3: l = LHS
            elif k == 2: l += AGEN if KIND[c] == 0 else LDAGEN
            elif KIND[c] == 2 and not VSU[cls[b]] and not SDATA[cls[b]]: l += CRV
            pl[j] = l
        prio, ok = priority(n, cls, ps, pe, pl + 1.3)
        if not ok: raise NoWay('ring')
        res = []; seen = set()
        for mode in (0, 1, 2) if s.opt['sched'] else ():
            o, ok = lsched(n, s.nv, *s.A, ps, pe, prio, odd, mode)
            if not ok: raise NoWay('ring')
            t = tuple(o.tolist())
            if t not in seen: seen.add(t); res.append((simul(o, n, s.nv, *s.A, s.out, odd), t))
        o = s.topo(n, E)
        if o not in seen: res.append((simul(np.array(o, np.int64), n, s.nv, *s.A, s.out, odd), o))
        res.sort(key=lambda x: x[0]); return res

    def topo(s, n, E):
        """the old order as far as possible"""
        import heapq
        c = [0] * n; to = [[] for _ in range(n)]
        for a, b, k in E: c[b] += 1; to[a].append(b)
        h = [i for i in range(n) if not c[i] and i < n - 1]; heapq.heapify(h); o = []
        while h:
            i = heapq.heappop(h); o.append(i)
            for j in to[i]:
                c[j] -= 1
                if not c[j] and j < n - 1: heapq.heappush(h, j)
        if len(o) != n - 1: raise NoWay('ring')
        return tuple(o) + (n - 1,)

    def registers(s, order):
        """gives every value a register -> list of words (without the terminating instruction) or None"""
        N = s.nodes; n = len(order); at = {j: p for p, j in enumerate(order)}; END = 2 * n + 2; D = {}; U = {}; Z = set(); prefs = {}; root = lambda v: s.same.get(v) if v in s.same else v
        def top(v):
            while v in s.same: v = s.same[v]
            return v
        for v, r in s.start.items(): D[v] = -1; U[v] = -1
        for j, x in enumerate(N):
            p = at[j]
            for q, (v, bp, z, f) in enumerate(x.u):
                if f >= 0: continue
                t = top(v); U[t] = max(U.get(t, -1), 2 * p)
                if z: Z.add(t)
            for q, (v, bp) in enumerate(x.d):
                t = top(v); D[t] = min(D.get(t, 1 << 30), 2 * p + 1); U[t] = max(U.get(t, -1), 2 * p + 2)
                if t not in prefs and q < len(x.pref): prefs[t] = x.pref[q]
        reg = {}; busy = {}
        for v, h in s.home.items():
            t = top(v)
            if t in reg and reg[t] != h: return None
            reg[t] = h; U[t] = END
        for v, r in s.start.items():
            t = top(v)
            if t in reg and reg[t] != r: return None
            reg[t] = r
        for r, v in s.pas.items():
            if s.start.get(v) == r: U[v] = END
            else: busy.setdefault(r, []).append((-1, END))
        for t, r in reg.items(): busy.setdefault(r, []).append((D.get(t, -1), U[t]))
        for r, l in busy.items():
            l.sort()
            for a, b in zip(l, l[1:]):
                if b[0] < a[1]: return None
        for t in sorted((t for t in D if t not in reg), key=lambda t: D[t]):
            a, e = D[t], U[t]; p = prefs.get(t); b = bank(p) if p is not None else 0; got = None
            for r in ([p] if p is not None and p in ALLOC else []) + TEMPS[b] + SAVED[b]:
                if r == 0 and t in Z: continue
                if all(e <= x[0] or a >= x[1] for x in busy.get(r, ())): got = r; break
            if got is None: return None
            reg[t] = got; busy.setdefault(got, []).append((a, e))
        out = []; wr = 0
        for j in order[:-1]:
            x = N[j]; w = x.w
            for v, p, z, f in x.u:
                r = f if f >= 0 else reg[top(v)]
                if z and r == 0: return None
                if p >= 0: w |= (r & 31) << p
            for v, p in x.d:
                r = reg[top(v)]; wr |= 1 << r
                if p >= 0: w |= (r & 31) << p
            out.append(w)
        s.wr = wr; return out

    def make(s, odd=0):
        s.select(); s.order(); s.LI = s.lif
        for r in s.pas: s.LI |= 1 << r
        for v, r in s.start.items(): s.LI |= 1 << r
        return s.best(odd)

    def best(s, odd):
        for c, o in s.schedule(odd):
            w = s.registers(o)
            if w is not None: s.cyc = c; return w
        raise NoWay('not enough registers')


def words(F, b):
    """the old instructions of a block (without nops and without the last one)"""
    return [i.w for i in F.ins[b] if i.k != 'nop']


def old(F, b, LO, PL):
    """needs of the old instructions: registers and private bytes at the begin"""
    d = u = 0
    for i in F.ins[b]:
        if i.k == 'nop': continue
        u |= i.um & ~d; d |= i.dm
    t = F.term[b]
    if t is not None: u |= t.um & ~d & FIXED
    for r in LO:
        if not d >> r & 1 and LO[r] not in F.junk: u |= 1 << r
    for q in reversed(F.recs[b]):
        if q.m and q.m[4]:
            m = ((1 << q.m[2]) - 1) << (q.m[1] + F.shift); PL = PL & ~m if q.m[3] else PL | m
    return u, PL


def cycles(F, b, W, odd, out):
    """time of the words W (old or new) of a block, last instruction included; out = registers needed at the end"""
    n = len(W); vi = {}; cur = {}; ix = lambda v: vi.setdefault(v, len(vi)); cls = np.zeros(n, np.int64); src = np.full((n, NS), -1, np.int64); adr = np.zeros((n, NS), np.int64); dst = np.full((n, ND), -1, np.int64); crd = np.zeros((n, ND), np.int64); z = np.zeros(n, np.int64)
    cb, co, cs = z.copy(), z.copy(), z.copy()
    for j, w in enumerate(W):
        i = dec(w); cls[j] = CLS[clsname(i)]; q = 0; a = [i.m[0], i.m[2]] if i.m else []
        for y, r in enumerate(i.u):
            if q < NS: src[j, q] = ix(cur.get(r, (r, -1))); adr[j, q] = y in a and y >= 0; q += 1
        if i.m and i.m[6] and i.m[0] >= 0 and i.u[i.m[0]] in (1, 2, 13): cb[j] = i.u[i.m[0]] + 1; co[j] = i.m[1]; cs[j] = i.m[3]            # only accesses with the same unchanged base are compared here
        elif i.m and i.m[6] and i.m[0] >= 0: cb[j] = ix(cur.get(i.u[i.m[0]], (i.u[i.m[0]], -1))) + 1000; co[j] = i.m[1]; cs[j] = i.m[3]
        for q, r in enumerate(i.d[:ND]): cur[r] = (r, j); dst[j, q] = ix(cur[r]); crd[j, q] = 96 <= r < 104
    o = np.array([vi[cur[r]] for r in range(96) if out >> r & 1 and r in cur], np.int64)
    return simul(np.arange(n), n, len(vi), cls, src, adr, dst, crd, cb, co, cs, o, odd)
