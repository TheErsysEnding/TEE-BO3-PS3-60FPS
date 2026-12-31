"""back.py: from the graph of a trace to machine code: order for both pipes, registers, exits"""
from ir import *
import heapq
MOVE = 1 << 20
class Op:
    __slots__ = ('op', 'd', 's', 'imm', 'pipe', 'lat', 'dep', 'succ', 'h', 'pos', 'node', 'k', 'cyc', 'alt', 'np')
    def __init__(o, op, d, s, imm=None, node=None, k='op', alt=None):
        o.op = op; o.d = d; o.s = tuple(s); o.imm = imm; o.pipe, o.lat = PL[op]; o.dep = []; o.succ = []; o.h = 0; o.pos = 0; o.node = node; o.k = k; o.cyc = -1; o.alt = alt; o.np = 0
class Full(Exception): pass
def lower(b, ids, vals, S, rom):
    """machine instructions for the nodes ids (in order).  vals: values that exist already"""
    N = b.N; ops = []; of = {}; tmp = [-10]
    def emit(o): o.pos = len(ops); ops.append(o); return o
    def const(n):
        q = N[n]; v = q.imm; g = constgen(v)
        if g: a = g[0]; alt = g[1] if len(g) > 1 and g[1][0] in ('fsmbi', 'il') and PL[g[1][0]][0] != PL[a[0]][0] else None; return emit(Op(a[0], n, (S,) if a[0] in MASKOP else (), a[1], n, alt=alt))
        w = W4(v)
        if w[1] == w[2] == w[3] == 0 and w[0] < 1 << 18: t = tmp[0]; tmp[0] -= 1; o1 = emit(Op('ila', t, (), w[0], n)); o2 = emit(Op('shlqbyi', n, (t,), 12, n)); o2.dep.append((o1, 2)); return o2
        if v in getattr(b, 'romaddr', {}): return emit(Op('lqa', n, (), b.romaddr[v] >> 2, n))
        assert w[0] == w[1] == w[2] == w[3], hex(v)
        t = tmp[0]; tmp[0] -= 1; o1 = emit(Op('ilhu', t, (), w[0] >> 16, n)); o2 = emit(Op('iohl', n, (t,), w[0] & 0xffff, n)); o2.dep.append((o1, 2)); return o2
    def data(o):
        for x in o.s:
            if x in of and x is not None: o.dep.append((of[x], of[x].lat))
    for n in ids:
        q = N[n]
        if q.k == 'const': of[n] = const(n); continue
        if q.k == 'op':
            if q.op == 'ai' and not -512 <= q.imm < 512:
                g = constgen(SP4(q.imm)); t = tmp[0]; tmp[0] -= 1
                if g: o1 = emit(Op(g[0][0], t, (), g[0][1], n))
                else: t2 = t; o0 = emit(Op('ilhu', t2, (), q.imm >> 16 & 0xffff, n)); t = tmp[0]; tmp[0] -= 1; o1 = emit(Op('iohl', t, (t2,), q.imm & 0xffff, n)); o1.dep.append((o0, 2))
                o = emit(Op('a', n, (q.a[0], t), None, n)); o.dep.append((o1, o1.lat)); 
                if q.a[0] in of: o.dep.append((of[q.a[0]], of[q.a[0]].lat))
                of[n] = o; continue
            if q.op in TWO: t = tmp[0]; tmp[0] -= 1; c = emit(Op('ori', t, (q.a[-1],), 0, n)); data(c); o = emit(Op(q.op, n, q.a[:-1] + (t,), q.imm, n)); data(o); o.dep.append((c, 2)); of[n] = o; continue
            o = emit(Op(q.op, n, q.a, q.imm, n)); data(o); of[n] = o; continue
        if q.k in ('load', 'store'):
            f = q.enc[0]; nm = {'a': 'lqa', 'd': 'lqd', 'x': 'lqx'}[f]; nm = nm if q.k == 'load' else 'st' + nm[1:]; imm = q.enc[1] >> 2 if f == 'a' else q.enc[2] if f == 'd' else None
            o = emit(Op(nm, n if q.k == 'load' else None, q.a, imm, n, q.k)); data(o); of[n] = o
            for t in q.dep:
                if t in of: o.dep.append((of[t], 1))
            continue
        if q.k == 'chan':
            o = emit(Op(q.op, n if q.op in ('rdch', 'rchcnt') else None, q.a, q.imm, n, 'chan')); data(o); of[n] = o
        elif q.k == 'halt': o = emit(Op(q.op, None, q.a, q.imm, n, 'halt')); data(o); of[n] = o
        elif q.k == 'exit': o = emit(Op(q.op, None, q.a, 0, n, 'exit')); data(o); of[n] = o
        elif q.k == 'end': o = emit(Op('br' if q.dyn is None else 'bi', None, (), 0, n, 'end')); of[n] = o
        else: raise Exception(q)
        for t in q.dep:
            if t in of: o.dep.append((of[t], 0 if of[t].pipe != o.pipe and of[t].pipe == 0 else 1))
    return ops, of
def schedule(ops, window=400, endlat=True):
    """list scheduling for the two pipes; result: list of [even, odd] per cycle"""
    n = len(ops); end = ops[-1]
    for o in ops[:-1]: o.np = 0; end.dep.append((o, 0 if o.pipe == 0 and not o.alt else 1))
    end.np = 0
    for o in ops:
        seen = {}
        for p, l in o.dep: seen[id(p)] = (p, max(l, seen.get(id(p), (p, 0))[1]))
        o.dep = list(seen.values())
        for p, l in o.dep: p.succ.append((o, l)); o.np += 1
    for o in reversed(ops):
        h = o.lat if o.d is not None and endlat and not o.succ else 0
        for q, l in o.succ: h = max(h, q.h + (l if q is not end else o.lat if o.d is not None else l))
        o.h = h
    ready = []; future = []; est = {id(o): 0 for o in ops}; cyc = []; t = 0; left = n; done = [False] * n; low = 0
    E = []; O = []                                                                             # ready instructions per pipe
    import bisect
    for o in ops:
        if o.np == 0: heapq.heappush(future, (0, o.pos, o))
    while left:
        while future and future[0][0] <= t:
            _, _, o = heapq.heappop(future); (E if o.pipe == 0 else O).append(o)
        slot = [None, None]
        for pp in (0, 1):
            L = E if pp == 0 else O; best = None
            for o in L:
                if o.pos > low + window: continue
                if best is None or (o.h, -o.pos) > (best.h, -best.pos): best = o
            other = O if pp == 0 else E
            for o in other:                                                                    # constants that both pipes can make
                if o.alt and o.pos <= low + window and best is None: best = o
            if best is None: continue
            if best in L: L.remove(best)
            else: other.remove(best); best.op, best.imm = best.alt; best.alt = None; best.pipe, best.lat = PL[best.op]
            slot[pp] = best; best.cyc = t; done[best.pos] = True; left -= 1
            for q, l in best.succ:
                l = best.lat if best.d is not None and best.d in q.s else l
                est[id(q)] = max(est[id(q)], t + l); q.np -= 1
                if q.np == 0:
                    if est[id(q)] <= t and not (pp == 0 and q.pipe == 1): est[id(q)] = t + 1
                    if est[id(q)] <= t: O.append(q)
                    else: heapq.heappush(future, (est[id(q)], q.pos, q))
        cyc.append(slot); t += 1
        while low < n and done[low]: low += 1
        if not E and not O and future and future[0][0] > t:
            while t < future[0][0]: cyc.append([None, None]); t += 1
    return cyc
def allocate(b, cyc, inmap, need, outmap, exitneed, extra=(), avoid=(), wish={}):
    """registers for the values in the final order.  inmap value -> register at the start; outmap register -> value at the end; exitneed {exit node: set of values}"""
    seq = [(t, k, o) for t, c in enumerate(cyc) for k, o in enumerate(c) if o]; last = {}
    for p, (t, k, o) in enumerate(seq):
        for v in o.s: last[v] = p
        if o.k == 'exit':
            for v in exitneed[o.node]: last[v] = p
    n = len(seq)
    for r, v in outmap.items(): last[v] = n
    own = [None] * 128; loc = {}; busy = [-1] * 128
    for v, r in inmap.items():
        if v in last: loc[v] = r; own[r] = v
    want = {}
    for r, v in outmap.items(): want.setdefault(v, []).append(r)
    homes = {r for r, v in outmap.items() if loc.get(v) != r}; snaps = {}; R = {}
    for v, c in wish.items():                                                                  # registers that the ways out want
        for r in sorted(c, key=lambda r: -c[r]):
            if r not in want.get(v, ()): want.setdefault(v, []).append(r)
    free = [r for r in list(range(3, 80)) + list(range(80, 128)) + [2, 0] if r not in avoid]
    for p, (t, k, o) in enumerate(seq):
        R[id(o)] = [tuple(loc[v] for v in o.s), None]
        if o.k == 'exit': snaps[o.node] = {v: loc[v] for v in exitneed[o.node]}
        for v in set(o.s) | (exitneed[o.node] if o.k == 'exit' else set()):
            if last[v] == p: own[loc[v]] = None; busy[loc[v]] = p
        if o.d is not None:
            g = None
            if o.op in TWO: g = loc[o.s[-1]]; assert own[g] is None
            for r in want.get(o.d, ()) if g is None else ():
                if own[r] is None: g = r; break
            if g is None:
                for r in free:
                    if own[r] is None and r not in homes: g = r; break
            if g is None:
                for r in free:
                    if own[r] is None: g = r; break
            if g is None: raise Full()
            loc[o.d] = g; R[id(o)][1] = g; own[g] = o.d
            if o.d not in last: own[g] = None; busy[g] = p
            else: busy[g] = n
    mv = {r: loc[v] for r, v in outmap.items() if loc[v] != r}; fr = [r for r in free if own[r] is None and r not in outmap]
    return R, snaps, mv, own, busy, fr, loc
def moves(mv, fr):
    """parallel moves as a list (to, from)"""
    mv = dict(mv); L = []
    while mv:
        src = set(mv.values()); g = [r for r in mv if r not in src]
        if g:
            for r in g: L.append((r, mv.pop(r)))
        else:
            r = next(iter(mv))
            if fr:
                t = fr[0]; L.append((t, r))
                for k in mv:
                    if mv[k] == r: mv[k] = t
            else:                                                                            # no register is free: exchange two of them
                q = mv.pop(r); L += [(r, q, 'xor'), (q, r, 'xor'), (r, q, 'xor')]
                for k in list(mv):
                    mv[k] = {r: q, q: r}.get(mv[k], mv[k])
                    if mv[k] == k: del mv[k]
    return L
def block(b, ids, inmap, outmap, S, rom, exits, window=400, prefix=()):
    """complete way for one block.  Result: list of cycles with (op, registers) ready for output, places of the values at the exits"""
    N = b.N; ops, of = lower(b, ids, inmap, S, rom); cyc = schedule(ops, window); posn = {}
    for t, c in enumerate(cyc):
        for k, o in enumerate(c):
            if o: posn[id(o)] = 2 * t + k
    exitneed = {}; lazy = {}
    for e in exits:
        p = posn[id(of[e])]; q = N[e]; have = lambda v: v in inmap or v in of and posn[id(of[v])] < p
        want = set(q.regs.values()) | {v for o, v in q.pend} | {S}; leaf = set(); lz = set(); st = list(want)
        while st:
            v = st.pop()
            if v in leaf or v in lz: continue
            if N[v].k == 'const': lz.add(v); continue
            if have(v): leaf.add(v); continue
            assert N[v].k in ('op', 'load'), (N[v], N[e], b.pcs[0]); lz.add(v); st += list(N[v].a)
        exitneed[e] = leaf; lazy[e] = lz
    end = N[ids[-1]]; wish = {}
    for e in exits:
        for r, v in N[e].regs.items():
            if N[v].k != 'in' or N[v].imm != r: z = wish.setdefault(v, {}); z[r] = z.get(r, 0) + 1
    R, snaps, mv, own, busy, fr, loc = allocate(b, cyc, inmap, None, outmap, exitneed, wish=wish)
    out = [[None, None] for _ in cyc]
    for t, c in enumerate(cyc):
        for k, o in enumerate(c):
            if o: out[t][k] = (o, R[id(o)][0], R[id(o)][1])
    # moves at the end: into free places in front of the last jump
    endop = out[-1][1]; assert endop[0].k == 'end' and len(out) - 1 == posn[id(of[ids[-1]])] // 2; defc = {}; lastt = {}; ml = moves(mv, fr)
    if ml and out[-1][0]: last = out[-1][0]; out[-1][0] = None; out.insert(len(out) - 1, [last, None])     # nothing but the jump in the last cycle
    for t, c in enumerate(out):
        for k, o in enumerate(c):
            if not o: continue
            for r in o[1]: lastt[r] = t
            if o[2] is not None: lastt[o[2]] = t; defc[o[2]] = t + o[0].lat
            if o[0].k == 'exit':
                for v, r in snaps[o[0].node].items(): lastt[r] = t
    for d, s_, *x in ml:
        t = max(lastt.get(d, -1) + 1, defc.get(s_, 0)); t = max(t, defc.get(d, 0)) if x else t
        while True:
            while t >= len(out) - 1: out.insert(len(out) - 1, [None, None])
            c = out[t]
            if c[0] is None: k = 0; break
            if c[1] is None and not x: k = 1; break
            t += 1
        o = Op('xor' if x else 'ori' if k == 0 else 'shlqbyi', None, (), 0, None, 'move'); out[t][k] = (o, (d, s_) if x else (s_,), d); lastt[d] = t; lastt[s_] = max(lastt.get(s_, -1), t); defc[d] = t + o.lat
    return out, snaps, lazy
TWO = {'iohl', 'addx', 'sfx', 'cgx', 'bgx', 'mpyhha', 'mpyhhau', 'dfma', 'dfnms', 'dfms', 'dfnma'}
def encode(o, s, d):
    """instruction word (branches get their distance later)"""
    op = o.op; f = OPC[op][1]; k = o.k
    if k == 'store': return enc(op, s[0], s[1] if len(s) > 1 else 0, s[2] if len(s) > 2 else 0, imm=o.imm)
    if k == 'load': return enc(op, d, s[0] if s else 0, s[1] if len(s) > 1 else 0, imm=o.imm)
    if k == 'chan': return enc(op, d if d is not None else s[0] if s else 0, imm=o.imm or 0)
    if k == 'halt': return enc(op, 0, s[0], s[1] if len(s) > 1 else 0, imm=o.imm)
    if k == 'exit': return enc(op, s[0], imm=0)
    if k == 'end': return enc(op, ra=s[0]) if op == 'bi' else enc('br', imm=0)
    if f == 'RRR': return enc(op, d, s[0], s[1], s[2])
    if op == 'iohl' or op in TWO: assert s[-1] == d; return enc(op, d, s[0], s[1], imm=o.imm) if op != 'iohl' else enc(op, d, imm=o.imm)
    if f == 'RR': return enc(op, d, s[0], s[1])
    if f in ('RI16', 'RI18'): return enc(op, d, imm=o.imm)
    return enc(op, d, s[0], imm=o.imm)
NOP = 0x40200000; LNOP = 0x00200000
def layout(out, hint):
    """words of one block (begins at a multiple of 8) and the branches in it: (index, op tuple).  hint = True: put a branch hint in front of the last jump"""
    if hint:
        T = len(out) - 1; e = out[T][1]; lo = 0
        if e[0].op == 'bi':
            for t, c in enumerate(out):
                for o in c:
                    if o and o[2] == e[1][0]: lo = t + o[0].lat
        best = None
        for t in range(T - 16, lo - 1, -1):
            if t >= 0 and out[t][1] is None and T - t < 110: best = t; break
        if best is None:
            if lo > T - 16: best = None if e[0].op == 'bi' and T - lo < 6 else 'new'
            else: best = 'new'
            if best == 'new': t = max(lo, T - 16, 0); out.insert(t, [None, None]); best = t
        if best is not None: out[best][1] = (Op('hbrr', None, (), 0, None, 'hint'), (), None)
    W = []; br = []; n = len(out); cyc = [c for c in out if c[0] or c[1]]
    def put(o):
        if o[0].k in ('exit', 'end', 'hint'): br.append((len(W), o)); W.append(0 if o[0].k == 'hint' else encode(*o))
        else: W.append(encode(*o))
    for t, c in enumerate(cyc):
        nxt2 = t + 1 < len(cyc) and cyc[t + 1][0] and cyc[t + 1][1]
        if c[0] and c[1]:
            if len(W) & 1: W.append(LNOP)
            put(c[0]); put(c[1])
        elif c[0]:
            put(c[0])
            if len(W) & 1 and nxt2: W.append(LNOP)
        else:
            if not len(W) & 1 and nxt2: W.append(NOP)
            put(c[1])
    return W, br
