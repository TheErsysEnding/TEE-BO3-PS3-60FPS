"""func.py: one function of the game for the rewriter: what every register holds at every place (value numbers, vals.py).

analyse() goes over the blocks in an order in which a block comes behind at least one block that leads to it. A block with one predecessor goes on with what is known there. Where ways join, a register keeps its
number if it is the same on all ways (first assumed from the ways seen so far, checked at the end, repeated until everything fits), else it gets a new one with the range that covers all ways.
The numbers cannot get stale: every loop has a block that comes first in this order, and what the registers hold there is either older than the whole loop or a new number.

Private memory: the part of the function's own stack frame that nobody else can see. mode 'all': no address of the frame is ever computed into a register, so nobody else has one.
mode 'link': addresses of variables are given away; only the bytes 24..47 above r1 are private: they belong to the compiler by the ABI (no variable can lie there), the called function does not write them
(except that stubs of imported functions store r2 at 40)."""
from vals import *
from dec import dec, LR, CTR, CA
from needs import VOL, NONV, ARGS, LRB, FLAGS, bits
FALL, COND, JUMP, TAIL, CALL, ICALL, RET, CRET, SWITCH, IJUMP, STOP, CTAIL = range(12)
TOCVAL = 0xdf1e60


class Skip(Exception):
    """this function is left alone"""


class Rec:
    """one instruction with the numbers of its operands u and results d; m = (base, offset, size, store, private, B, o, A) of its memory cell; a = address; fw = the loaded value is known; r1, r2 = what these hold here"""
    __slots__ = ('i', 'u', 'd', 'm', 'a', 'fw', 'r1', 'r2')

    def __init__(s, i, u, d, m, a, fw, r1, r2): s.i = i; s.u = u; s.d = d; s.m = m; s.a = a; s.fw = fw; s.r1 = r1; s.r2 = r2


def split(i):
    """load / store with update -> the plain form and the addition behind it"""
    w = i.w; o = w >> 26; a = w >> 16 & 31
    if o == 31: return dec(w & ~0x40), dec(31 << 26 | a << 21 | a << 16 | (w & 0xf800) | 266 << 1)
    return (dec(w & ~1), dec(0x38000000 | a << 21 | a << 16 | w & 0xfffc)) if o in (58, 62) else (dec(w & ~0x04000000), dec(0x38000000 | a << 21 | a << 16 | w & 0xffff))


SENS = ('zx', 'sx', 'rlw', 'ext', 'and64')                                          # instructions that can turn out to do nothing when the range of the operand is known


class Func:
    def __init__(s, G, L, f, own):
        """f = index of the function in G.entry, own = its blocks (sorted by address)"""
        s.G, s.L, s.f, s.own = G, L, f, own; s.entry = int(G.entry[f]); B = set(own); s.succ = {}; s.pred = {b: [] for b in own}
        for b in own:
            s.succ[b] = [int(x) for x in G.succ(b)]
            for x in s.succ[b]:
                if x not in B: raise Skip('leads into another function')
                if b not in s.pred[x]: s.pred[x].append(b)
        s.first = L.blk[s.entry]; s.order(); s.ins = {}; s.term = {}; s.kind = {b: int(G.kind[b]) for b in own}; s.written = 0; s.mode = 'all'; s.two = {}
        for b in own:
            I = [dec(w) for w in G.W[(int(G.start[b]) - 0x10000) >> 2:(int(G.end[b]) - 0x10000) >> 2].tolist()]; k = s.kind[b]; s.term[b] = None if k == FALL else I[-1]; s.ins[b] = body = I if k == FALL else I[:-1]
            for i in body:
                if i.k == 'nop': continue
                if i.k not in ('op', 'ld', 'st', 'side'): raise Skip('instruction %08x' % i.w)
                s.written |= i.dm; d, u = i.dm, i.um
                if d & 1 << 13: raise Skip('writes r13')
                if d & 2 and not (i.w >> 16 in (0xf821, 0x3821, 0x3021)): raise Skip('stack pointer changed in another way (%08x)' % i.w)
                if d & 4 and not (i.w >> 26 == 32 and i.w & 0xffff == 4 or i.w == 0xe8410028): raise Skip('writes r2')
                if u & 2 and not d & 2:
                    m = i.m; j = i.u.index(1)
                    if m is None or i.u.count(1) > 1 or not (j == m[0] or j == m[2]): s.mode = 'link'           # an address of the frame goes into a register
                if i.k == 'side' and u & 2: s.mode = 'link'
            if k != FALL and I[-1].k not in ('bc', 'b', 'bl', 'blr', 'bclr', 'bctr', 'bctrl', 'trap'): raise Skip('end %08x' % I[-1].w)
            s.two[b] = any(i.m for i in body) and any(i.t and i.t[0] in SENS for i in body)
        s.forward = True

    def order(s):
        """blocks in reverse postorder"""
        seen = {s.first}; st = [(s.first, iter(s.succ[s.first]))]; po = []
        while st:
            b, it = st[-1]
            for x in it:
                if x not in seen: seen.add(x); st.append((x, iter(s.succ[x]))); break
            else: po.append(b); st.pop()
        if len(seen) != len(s.own): raise Skip('blocks that the entry does not reach')
        s.rpo = po[::-1]; s.pos = {b: i for i, b in enumerate(s.rpo)}

    # ---- value numbers -------------------------------------------------------------------------------------------------------------------
    def analyse(s):
        s.known = {}; s.phi = set(); s.hard = set(); s.loops()
        for rounds in range(60):
            if s.one(): return rounds + 1
        raise Skip('ranges do not settle')

    def one(s):
        """one round over all blocks; True = everything assumed at the joins was right"""
        V = s.V = Vals(); sp = V.new(('sp',), LOWEST, HIGHEST - 1); s.sp = sp; s.junk = set(); s.recs = {}; s.inn = {}; s.out = {}; s.facts = {}; s.age = {}; s.wild = False; used = {}; st = {}; fin = {}
        for b in s.rpo:
            p = s.pred[b]
            if b == s.first:
                if p: raise Skip('jump to the entry')
                R = [V.new(('in', r)) for r in range(107)]; R[1] = sp; R[2] = V.const(TOCVAL); V.lo[R[13]], V.hi[R[13]] = LOWEST, HIGHEST - 1; F = {}; C = {}; S = {}; T = [-1] * 107
            elif len(p) == 1:
                R, F, C, S, T = st[p[0]]; R = R[:]; F = dict(F); C = dict(C); S = dict(S); T = T[:]
            else:
                P = [st[q] for q in p if q in st]; R = [0] * 107; C = {}; S = {}; T = [max(q[4][r] for q in P) for r in range(107)]
                F = {}
                if b not in s.hard:
                    for v, (lo, hi) in P[0][1].items():
                        for q in P[1:]:
                            x = q[1].get(v)
                            if x is None: break
                            lo = min(lo, x[0]); hi = max(hi, x[1])
                        else: F[v] = lo, hi
                fin[b] = dict(F)
                for r in range(107):
                    v = P[0][0][r]
                    if (b, r) not in s.phi and (b not in s.hard or r in (1, 2, 13)) and all(q[0][r] == v for q in P): R[r] = v; continue
                    if r in (1, 2, 13): raise Skip('r%d differs where ways join' % r)
                    lo, hi = FULL
                    if r < 32:
                        x = [V.iv(q[0][r], q[1]) for q in P]; lo, hi = min(y[0] for y in x), max(y[1] for y in x); k = s.known.get((b, r))
                        if k: lo = min(lo, k[0]); hi = max(hi, k[1])
                        lo, hi = widen(lo, hi); used[b, r] = lo, hi
                    R[r] = V.new(('phi', b, r), lo, hi, single=False)
            s.inn[b] = R[:]; s.age[b] = T[:]
            if s.two[b]: s.block(b, R[:], F, dict(C), dict(S), T[:])                                                              # first time for the facts that hold in the whole block
            s.block(b, R, F, C, S, T); s.out[b] = R; s.facts[b] = F; st[b] = (R, F, C, S, T); i = s.term[b]
            if i is not None and i.k in ('bc', 'bclr') and i.dm: R = R[:]; R[CTR] = V.new(('dec', b)); st[b] = (R, F, C, S, T)
            if s.kind[b] in (CALL, ICALL): st[b] = s.called(b, R, F, C, T)
        good = True
        for b in s.rpo:
            p = s.pred[b]
            if len(p) < 2: continue
            for q in p:
                R, F = st[q][:2]; I = s.inn[b]
                if b not in s.hard:
                    for v, (lo, hi) in fin[b].items():
                        x = F.get(v)
                        if x is None or x[0] < lo or x[1] > hi: s.hard.add(b); good = False; break
                for r in range(107):
                    if (b, r) in used:
                        lo, hi = V.iv(R[r], F); u = used[b, r]
                        if lo < u[0] or hi > u[1]:
                            s.known[b, r] = widen(min(lo, u[0]), max(hi, u[1]), 3) if (b, r) not in s.known else FULL; good = False
                    elif R[r] != I[r] and V.key.get(('phi', b, r)) != I[r]: s.phi.add((b, r)); good = False
        if s.wild and s.mode == 'all': s.mode = 'link'; return False
        return good

    def called(s, b, R, F, C, T):
        """what is known behind the call at the end of block b"""
        V = s.V; keep = s.L.carried(int(s.G.call[b])) | (FLAGS | 1 if s.L.isown(int(s.G.call[b])) else 0); o = V.o[R[1]]; c = (s.pos[b] << 12) + 4095; R = R[:]; T = T[:]
        for r in range(107):
            if VOL >> r & 1 or r == LR:
                v = V.new(('ret', b, r)); R[r] = v; T[r] = c
                if not keep >> r & 1: s.junk.add(v)
        return R, F, {x: y for x, y in C.items() if x[0] == o + 40 or x[0] >= o + 112}, {}, T

    def loops(s):
        """registers that are written on the way round a loop get a new number at its first block at once (saves rounds)"""
        for h in s.rpo:
            back = [q for q in s.pred[h] if s.pos[q] >= s.pos[h]]
            if not back: continue
            B = {h}; st = list(back); m = 0
            while st:
                q = st.pop()
                if q in B: continue
                B.add(q); st += [x for x in s.pred[q] if s.pos[x] >= s.pos[h]]
            for q in B:
                for i in s.ins[q]: m |= i.dm
                i = s.term[q]
                if i is not None: m |= i.dm
                if s.kind[q] in (CALL, ICALL): m |= VOL | LRB
            for r in range(107):
                if m >> r & 1 and r not in (1, 2, 13): s.phi.add((h, r))

    def stackish(s, v):
        """does this value contain the stack pointer plus something unknown"""
        V = s.V; v = V.b[v]
        if V.lb[v] == s.sp: return True
        a = V.arg[v]
        if a is None: return V.zxof[v] >= 0 and s.stackish(V.zxof[v])
        return s.stackish(a[1]) or a[0] != '<' and s.stackish(a[2])

    def block(s, b, R, F, C, S, T):
        """value numbers of one block; changes R (registers), F (facts), C (private cells: (offset, size) -> value, type), S (other cells: (base, offset, size) -> ..), T (when a register was written)"""
        V = s.V; recs = []; a = int(s.G.start[b]) - 4; sp = s.sp; tm = s.pos[b] << 12
        for i in s.ins[b]:
            a += 4; kk = i.k; tm += 1
            if kk == 'nop': continue
            u = [R[r] for r in i.u]; r1, r2 = R[1], R[2]
            if kk == 'op':
                if i.w >> 16 == 0x3821 or i.w >> 16 == 0x3021: d = (V.addi(u[0], sx16(i.w)),) + (() if len(i.d) == 1 else (V.new(('op', a, 1)),))
                else: d = compute(V, i, u, F)
                recs.append(Rec(i, u, d, None, a, None, r1, r2))
                for r, v in zip(i.d, d): R[r] = v; T[r] = tm
                continue
            if kk == 'side':
                S.clear()
                for x in u:
                    if s.stackish(x): s.wild = True
                d = tuple(V.new(('op', a, j)) for j in range(len(i.d))); recs.append(Rec(i, u, d, None, a, None, r1, r2))
                for r, v in zip(i.d, d): R[r] = v; T[r] = tm
                continue
            up = None
            if i.tie and not i.dm & 2: i, up = split(i)
            ib, disp, ix, size, ty, iv, form = i.m
            if form: A = V.addi(u[ib], disp) if ib >= 0 else V.const(disp)
            else: A = V.add(u[ib], u[ix]) if ib >= 0 else u[ix]
            B, o = V.b[A], V.o[A]
            if ty != 'u' and B:                                                    # this address exists
                lo, hi = V.iv(B, F); F[B] = (max(lo, LOWEST - o), min(hi, HIGHEST - 1 - o))
            lb, lo = V.lb[A], V.lo_[A]; priv = False
            if lb == sp:
                off = s32(lo); al = 16 if ty in 'vu' else size if ty == 'e' else 1; off &= -al; cell = (off, 16 if al == 16 else size)
                if s.mode == 'all': priv = True
                else: q = V.o[r1]; priv = q < 0 and q + 24 <= off and off + size <= q + 48
            else:
                if s.stackish(A): s.wild = True
                off = s32(lo); cell = (off, size)
            if kk == 'st':
                v = u[iv]; fw = None
                if priv:
                    for c in [c for c in C if c[0] < cell[0] + cell[1] and cell[0] < c[0] + c[1]]: del C[c]
                    if ty in 'zfdv': C[cell] = (v, ty)
                else:
                    w = 32 if ty in 'veu' else 0
                    for c in [c for c in S if c[0] != lb or c[1] < cell[0] + cell[1] + w and cell[0] - w < c[1] + c[2]]: del S[c]
                    if ty in 'zfd' or ty == 'v' and lb == sp: S[(lb,) + cell] = (v, ty)
                d = (A,) if i.d else ()
            else:
                q = C.get(cell) if priv else S.get((lb,) + cell); v = None; fw = None
                if q is not None and ty not in 'eur' and s.forward:
                    x, t = q; fw = q
                    if ty in 'zs' and t == 'z': v = x if size == 8 else V.zx(x, F) if size == 4 and ty == 'z' else V.sx(x, F) if size == 4 else None
                    elif ty == t == 'd' or ty == t == 'v' or ty == t == 'f' and V.single[x]: v = x
                    if v is None: fw = None
                if v is None:
                    v = V.new(('op', a, 0), *LOADRANGE.get((size, ty), FULL), single=ty == 'f')
                    if ty == 'z' and size == 8:
                        q = C.get((off, 4)) if priv else S.get((lb, off, 4))
                        if q is not None and q[1] == 'z': V.key['cat', v] = V.zx(q[0], F)
                    if priv and ty in 'zfdv': C[cell] = (v, ty)
                d = (v,)
            recs.append(Rec(i, u, d, (lb, off, cell[1], kk == 'st', priv, B, o, A), a, fw, r1, r2))
            for r, v in zip(i.d, d): R[r] = v; T[r] = tm
            if up is not None:
                x = u[ib:ib + 1] + (u[ix:ix + 1] if not form else []); recs.append(Rec(up, x, (A,), None, a, None, r1, r2)); R[up.d[0]] = A; T[up.d[0]] = tm
        s.recs[b] = recs
