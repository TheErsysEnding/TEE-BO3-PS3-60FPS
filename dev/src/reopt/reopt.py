"""reopt.py: rewrites hot functions of the finished program at their old place, with fewer instructions and fewer waits.

    python reopt.py in.elf out.elf [what] [options]

what (default 1500): a number        the N hottest functions of the stored profile hot.json (six threads, full horde, recordings k0 and k1; it holds all 3843 functions that were ever seen in a sample: 4000 = all)
                     ms=0.01         all functions with at least so many ms per picture
                     file            text file with function addresses (hex, one per line, # = comment)
                     5f9834,327d3c   addresses
options:  -name / +name   switches a transformation off / on: fold forward toc deadstore sched index (OPT in block.py)
          gain=MS         functions that save not more than so many ms per picture by the cost model stay as they are (default 0.0002; 0 = everything that saves something, -1 = all)
          -own            functions that somebody has changed already (against orig) or that lead into our own code and back are left alone
          room=ADDR-END   writes also out.room.json: the same new functions as a separate piece of code for the free place ADDR..END and the list of places (calls, first instructions) that lead there. The old
                          functions stay as they are, so this one can be switched on and off at any time in the running game (a thread inside an old or a new function simply goes on there).
          leave=FILES     part.json files of partlive.py (comma separated, * allowed): functions in which one of these parts changes a word are left alone, so that they can be used together in the running game
          orig=FILE       original program: functions that somebody has changed already are left alone (default input/EBOOT.elf)
          cache=DIR       where the block graph and the finished functions are kept (default: folder reopt.cache next to out.elf)
          jobs=N          processes (default 2)
Written:  out.elf, out.elf.words.json [["addr","old","new"], ...] (all changed words), out.elf.reopt.txt (report)

How it works: cfg.py (blocks, calls, jump tables) -> needs.py (which registers are needed where, through all calls) -> func.py + vals.py (what every register holds, as numbers of values) -> block.py (new code for one block:
only what is needed, addresses folded into loads and stores, order for the Cell PPE) -> gen.py (whole function, layout) -> check.py (independent proof, block by block; a function that is not proven stays as it is).
The new function lies in the range of the old one, begins at the same address and is never longer; the rest is filled with nops. Nothing outside of the functions changes.

Our own code (parts, hooks; everything behind the code of the game) belongs to the program that is looked at, but it stays as it is. Where the game calls it, all registers it reads hold the same as before (flags, r0 and
preserved registers too), and it has to follow the rules for a called function (Prog.rules: preserved registers, r1, r2, return address, stack of the caller); where it jumps back into a function of the game that belongs
to this function alone, only the word of this jump may change.

Left alone: functions with jump tables, with jumps from other functions into them, places of the test tools, setjmp and what calls it, functions with own rules for registers (they use non-volatile registers of their
caller) and what calls them, system calls, alloca."""
import sys, os, json, struct, time, collections, hashlib, pickle, re, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [p for p in (HERE, ROOT + '/src/layout') if p not in sys.path]
import cfg, needs, func, gen, block, check
from cfg import FALL, COND, JUMP, TAIL, CALL, ICALL, RET, CRET, SWITCH, IJUMP, STOP, CTAIL
from dec import dec
import numpy as np
B = 0x10000; TEXT = (0x10200, 0xa39a34); OPD = (0xdd40d0, 0x15d90)
OWNEND, OWN2 = 0xd2f780, 0xdc3700                                                        # end of that place, begin of the other one
OWN = 0xd15580                                                                          # from here on there may be code of our own (until version 19 it begins at dc3700, later also in the old place of the first SPE program)
# test tools switch single words here (list TOOLS in src/layout/verify.py); addresses that are used as numbers: return addresses that are compared, setjmp, longjmp, the entry
TOOLS = (0x18528, 0x1875c, 0x19430, 0x118e54, 0x119334, 0x16e030, 0x284b18, 0x28b3d0, 0x3d3414, 0x3ebd38, 0x3ebea8, 0x431990, 0x4324d8, 0x433650, 0x433828, 0x4336b8, 0x4ace7c, 0x58c8f4, 0x5ee854, 0x5f4288,
         0x6296b8, 0x795ca8, 0x796f7c, 0x797018, 0x985580, 0x985658)
KNOWN = (0x962834, 0x9628b8, 0x962f10, 0x963344, 0x953364, 0x953304, 0x953428, 0x10200)
SETJMP = (0x953304, 0x953428)
NV = needs.bits(*range(14, 32), *range(46, 64), *range(84, 96), 98, 99, 100)


class Prog:
    """the program with its block graph and needs"""
    def __init__(s, path, orig=None):
        s.path = path; s.f = open(path, 'rb').read(); keep = cfg.OWN, cfg.CACHE; cfg.OWN = OWN; cfg.CACHE += 'graph/'
        try: s.G = G = cfg.CFG(path)
        finally: cfg.OWN, cfg.CACHE = keep
        s.L = needs.Live(G); s.own = collections.defaultdict(list); s.idx = {int(e): i for i, e in enumerate(G.entry)}; s._odd = {}; s.relax = True
        for b, o in enumerate(G.owner.tolist()): s.own[int(G.entry[o])].append(b)
        s.foreign = set(int(x) for x in G.foreign) | set(int(x) for x in G.shared) | s.outside(); s.O = open(orig, 'rb').read() if orig else None; s._cl = s._fr = None
        s.seg = [struct.unpack_from('>2I6Q', s.f, struct.unpack_from('>Q', s.f, 32)[0] + 56 * i) for i in range(struct.unpack_from('>H', s.f, 56)[0])]; s.knows = s.known()

    def outside(s):
        """starts of blocks in the game code that code outside of it jumps to (every word behind the game code is looked at, also what is data or an SPE program: a wrong hit only leaves a function alone)"""
        G = s.G; r = set(); n0 = (TEXT[1] - B) >> 2; t0, fl, o, v, p, fs, ms, al = struct.unpack_from('>2I6Q', s.f, struct.unpack_from('>Q', s.f, 32)[0]); assert v == B and o == 0
        W = np.frombuffer(s.f, '>u4', fs // 4).astype(np.int64)[n0:]; A = np.arange(len(W), dtype=np.int64) * 4 + TEXT[1]; op = W >> 26; d = np.where(op == 18, (W & 0x3fffffc ^ 0x2000000) - 0x2000000, (W & 0xfffc ^ 0x8000) - 0x8000)
        q = ((op == 18) | (op == 16)) & (W & 2 == 0); q &= (A + d >= TEXT[0]) & (A + d < TEXT[1]); S = A[q]; T = (A + d)[q]; ent = {int(e) for e in G.entry}
        for a, t, c, b in zip(S.tolist(), T.tolist(), G.blocks(S).tolist(), G.blocks(T).tolist()):
            if t in ent or b < 0 or c >= 0 and G.owner[c] == G.owner[b] and int(G.start[c]) not in G.shared: continue      # a block of our own code that belongs to this function alone
            r.add(int(G.start[b]))
        return r

    def known(s):
        """starts of blocks in the game code (no entries) whose address our own code has as a constant: compared return addresses, jump targets. Constants made of lis and addi / ori / addis or the displacement of a load, all of
        them count (also plain numbers and vector constants behind a function), and data words of our own that are exactly the start of a block. A wrong hit only leaves a function alone"""
        G = s.G; r = set(); ent = {int(e) for e in G.entry}; st = {int(x) for x in G.start}

        def hit(v):
            if TEXT[0] <= v < TEXT[1] and v not in ent and not v & 3:
                b = G.block(v)
                if b < 0 and int(G.w(v - 4)) & 0xfc000001 in (0x48000001, 0x4c000001): b = G.block(v - 4)      # a return address behind the last block of a function
                if b >= 0: r.add(int(G.start[b]))
        for b in np.nonzero(G.start >= needs.OWNCODE)[0].tolist():
            R = {}
            for w in G.W[(int(G.start[b]) - B) >> 2:(int(G.end[b]) - B) >> 2].tolist():
                o = w >> 26; d, a = w >> 21 & 31, w >> 16 & 31; im = (w & 0xffff ^ 0x8000) - 0x8000
                if o == 15: R[d] = (R.get(a, 0) if a else 0) + (im << 16) & 0xffffffff
                elif o in (12, 14) and a in R: R[d] = R[a] + im & 0xffffffff; hit(R[d])
                elif o == 24 and d in R: R[a] = R[d] | w & 0xffff; hit(R[a])
                elif 32 <= o < 56 and a in R: hit(R[a] + im & 0xffffffff)
        for lo, hi in ((OWN, OWNEND), (OWN2, B + s.seg[0][5])):
            for v in np.frombuffer(s.f[lo - B:hi - B], '>u4').tolist():
                if v in st: hit(v)
        return r

    def flagret(s):
        """functions of the game behind whose return our own code really uses r0, carry, ctr or a condition field that it has not set itself"""
        G, L = s.G, s.L; r = set(); X = needs.FLAGS | 1
        def used(b, m):
            """goes forward from block b as long as registers out of m are not written"""
            st = [(b, m)]; seen = {}
            while st:
                b, m = st.pop(); m &= L.livein(b) & ~seen.get(b, 0); seen[b] = seen.get(b, 0) | m
                for w in G.W[(int(G.start[b]) - B) >> 2:(int(G.end[b]) - B) >> 2].tolist():
                    if not m: break
                    i = dec(w); o = w >> 26; x = w >> 1 & 0x3ff
                    if o == 31 and x == 19: continue                                      # mfcr: saves the preserved fields
                    if o == 19 and x in (33, 129, 193, 225, 257, 289, 417, 449):             # works on single bits: only the fields of the operands count, the field of the result stays as it is
                        if (1 << 96 + (w >> 18 & 7) | 1 << 96 + (w >> 13 & 7)) & m and not (x in (193, 289) and w >> 16 & 31 == w >> 11 & 31): return True
                        continue
                    if i.um & m: return True
                    m &= ~i.dm
                if m and G.kind[b] not in (CALL, ICALL, STOP, TAIL, RET, IJUMP): st += [(int(x), m) for x in G.succ(b)]
            return False
        for b in np.nonzero((G.start >= TEXT[1]) & (G.kind == CALL) & (G.next >= 0) & (G.call >= TEXT[0]) & (G.call < TEXT[1]))[0].tolist():
            c = int(G.call[b]); m = L.livein(int(G.next[b])) & X
            if m and c not in r and used(int(G.next[b]), m): r.add(c)
        return r

    def rules(s, t):
        """our own function at t (with all code it shares with others): None when it does not follow the rules for a called function, else the set of the functions it calls. Rules: at every return r1, r2 and the preserved
        registers hold what they held at the entry (or what was loaded from the place where they were saved), it goes back behind the call, nothing is written into the caller's frame from 112(r1) up, nothing read from 24..47(r1) of it"""
        G, L = s.G, s.L; q = {L.blk[t]}; st = [L.blk[t]]
        while st:
            for x in G.succ(st.pop()):
                if x not in q: q.add(int(x)); st.append(int(x))
        try: F = func.Func(G, L, s.idx[t], sorted(q)); F.analyse()
        except (func.Skip, block.NoWay): return None
        V = F.V; save = {}; ld = {}; calls = set(); LR = 106; back = {V.key.get(('in', LR))}; ml = set(); mt = []                 # back: values of the link register that lead back behind the call
        for b in F.own:
            for q in F.recs[b]:
                if q.i.um >> LR & 1 and q.u[0] in back: ml.add(q.d[0])
        for b in F.own:
            for q in F.recs[b]:
                if q.i.dm >> LR & 1: mt.append(q)
                if not q.m or q.m[0] != F.sp: continue
                lb, off, size, isst = q.m[:4]
                if isst:
                    if off >= 112: return None
                    k = V.key.get(('in', q.i.u[q.i.m[5]]))
                    if q.u[q.i.m[5]] == k: save.setdefault(q.i.u[q.i.m[5]], set()).add(off)
                    if q.u[q.i.m[5]] in ml: save.setdefault(LR, set()).add(off)
                else:
                    if 24 <= off < 48: return None
                    ld[q.d[0]] = off
        for q in mt:
            if q.u[0] in ml or ld.get(q.u[0]) in save.get(LR, ()): back.add(q.d[0])
        for b in F.own:
            k = F.kind[b]
            if k == SWITCH or k in (RET, CRET, TAIL, CTAIL, IJUMP) and F.out[b][LR] not in back: return None
            if k in (RET, CRET, TAIL, CTAIL, IJUMP):
                o = F.out[b]
                if o[1] != F.sp or V.b[o[2]] or V.o[o[2]] != func.TOCVAL: return None
                for r in range(14, 107):
                    if needs.NONV >> r & 1 and o[r] != V.key.get(('in', r)) and ld.get(o[r]) not in save.get(r, ()): return None
            c = int(G.call[b]) if k in (CALL, STOP) else int(G.start[G.jump[b]]) if k in (TAIL, CTAIL) and G.jump[b] >= 0 else 0
            if c: calls.add(c)
        return calls

    def cleanset(s):
        """our own functions that follow the rules, those they call included"""
        G, L = s.G, s.L; todo = {int(x) for b, x in enumerate(G.call.tolist()) if G.kind[b] in (CALL, STOP) and L.isown(int(x))}; R = {}
        while todo:
            t = todo.pop()
            if t in s.idx: R[t] = s.rules(t); todo |= {c for c in R[t] or () if L.isown(c) and c not in R}
        while 1:
            bad = [t for t, c in R.items() if c is not None and any(R.get(x) is None if L.isown(x) else s.odd(x) for x in c)]
            if not bad: return {t for t, c in R.items() if c is not None}
            for t in bad: R[t] = None

    @property
    def clean(s):
        if s._cl is None: s._cl = s.cleanset()
        return s._cl

    @property
    def fret(s):
        if s._fr is None: s._fr = s.flagret()
        return s._fr

    def off(s, a):
        """place of address a in the file"""
        for t, fl, o, v, p, fs, ms, al in s.seg:
            if t == 1 and v <= a < v + fs: return o + a - v
        raise KeyError(hex(a))

    def word(s, a): return struct.unpack_from('>I', s.f, s.off(a))[0]

    def odd(s, e):
        """function e uses non-volatile registers of its caller as arguments, or changes one without saving it"""
        r = s._odd.get(e)
        if r is None:
            G, L = s.G, s.L; r = False
            if e in L.blk and TEXT[0] <= e < TEXT[1] and s.own[e]:
                wr = rd = 0
                for b in s.own[e]:
                    k = 0
                    for w in G.W[(int(G.start[b]) - B) >> 2:(int(G.end[b]) - B) >> 2].tolist():
                        i = dec(w)
                        if i.k == 'bad' and i.um == (1 << 107) - 1: continue
                        rd |= i.um & ~k; k |= i.dm; wr |= i.dm
                r = bool(rd & NV & ~wr & L.livein(L.blk[e])) or bool(wr & NV & ~rd) and any(G.kind[b] in (RET, CRET) for b in s.own[e])
            s._odd[e] = r = r or e in SETJMP
        return r

    def why(s, e):
        """reasons to leave the function at e alone"""
        G = s.G; r = []
        if e not in s.idx or e not in s.L.blk: return ['no function']
        bl = s.own[e]
        if not TEXT[0] <= e < TEXT[1] or not s.relax and any(int(G.start[b]) >= TEXT[1] for b in bl): return ['outside of the game code']
        if any(int(G.start[b]) in s.foreign for b in bl): r.append('jumped into')
        if any(int(G.start[b]) in s.knows for b in bl): r.append('own code knows an address in it')
        if any(G.kind[b] == SWITCH for b in bl): r.append('jump table')
        if any(G.kind[b] == IJUMP for b in bl): r.append('jump through a pointer')
        if any(G.start[b] <= t < G.end[b] for b in bl for t in TOOLS): r.append('test tool')
        if any(G.start[b] <= t <= G.end[b] for b in bl for t in KNOWN): r.append('known address')
        if not s.relax and s.O is not None and any(s.f[int(G.start[b]) - B:int(G.end[b]) - B] != s.O[int(G.start[b]) - B:int(G.end[b]) - B] for b in bl): r.append('changed already')
        c = {int(G.call[b]) for b in bl if G.kind[b] in (CALL, STOP)} | {int(G.start[G.jump[b]]) for b in bl if G.kind[b] in (TAIL, CTAIL) and G.jump[b] >= 0}
        if any(s.odd(x) for x in c): r.append('calls a function with own rules')
        if any(s.L.isown(x) and x not in s.clean for x in {int(G.call[b]) for b in bl if G.kind[b] in (CALL, STOP)}): r.append('calls own code with its own rules')
        if e in s.fret: r.append('own code reads flags behind it')
        if s.odd(e): r.append('own rules for registers')
        return r


def cost(g, F, T):
    """(instructions of the samples, ms of the samples before, after) by the cost model"""
    G = F.G; o = n = 0.0
    for b in F.own:
        m = T.get('%x' % int(G.start[b]), 0)
        if not m: continue
        t = [F.term[b].w] if F.term[b] is not None else []; c0 = block.cycles(F, b, [i.w for i in F.ins[b]] + t, int(G.start[b]) >> 2 & 1, g.LO[b]); c1 = block.cycles(F, b, g.B[b][0] + t, g.at[b] >> 2 & 1, g.LO[b]); o += m; n += m * c1 / max(c0, 1)
    return o, n


def one(P, K, f, opt, T, stat):
    """new code of function f -> dict or text why not"""
    try: F = func.Func(P.G, P.L, P.idx[f], P.own[f]); g = gen.Gen(F, opt, stat).run(); out = g.layout()
    except (func.Skip, block.NoWay) as e: return str(e) or 'no way'
    at = {int(P.G.start[b]): a for b, a in g.at.items()}
    try: K.function(f, P.own[f], out, at)
    except check.Wrong as e: return 'NOT PROVEN: ' + str(e)
    o, n = cost(g, F, T.get('%x' % f, (0, {}))[1]); return dict(out=out, at=at, n0=g.n0, n1=g.n1, ms0=o, ms1=n, used=g.used)


# ---- several processes: every one reads the block graph out of the cache
_W = {}
def _init(path, orig, cache, opt, T, clean): cfg.CACHE = cache; P = Prog(path, orig); P._cl = clean; _W.update(P=P, K=check.Checker(P.G, P.L, Special(P)), opt=opt, T=T)
def _work(f):
    st = {}
    try: r = one(_W['P'], _W['K'], f, _W['opt'], _W['T'], st)
    except Exception as e: r = 'ERROR ' + repr(e)[:200]
    return f, r, st


class Special:
    """set of the functions with own rules, asked one by one"""
    def __init__(s, P): s.P = P
    def __contains__(s, a): return s.P.odd(a) or s.P.L.isown(a) and a not in s.P.clean
    def __iter__(s): return iter(())


def place(P, R, base, end, other=()):
    """room mode: the proven code of the functions R {f: dict} moved to base..end -> (bytes, [(place, old word, new word)], {old entry: new entry}).
    When not all fit, those with the largest gain per byte are taken. Places are all calls and tail jumps in the whole program (also in the old functions) and, for functions that can be called through a pointer,
    the first instruction of the old function, which becomes a jump. Places in "other" belong to other parts and are not touched. Every single place is right with the old and with the new word, whatever the others hold."""
    size = lambda f: sum((u - lo) + 28 for lo, u, hi in R[f]['used']); pick = []; n = 0
    for f in sorted(R, key=lambda f: -(R[f]['ms0'] - R[f]['ms1']) / size(f)):
        if f not in {lo for lo, u, hi in R[f]['used']} or any(hi > TEXT[1] for lo, u, hi in R[f]['used']) or R[f]['ms0'] <= R[f]['ms1'] or n + size(f) > end - base: continue
        pick.append(f); n += size(f)
    new = {}; a = base; order = sorted(pick)                                                # keeps the order of the old program
    for f in order:
        for lo, u, hi in R[f]['used']:
            a = (a + 31 & ~31) + (lo & 31)                                              # same place inside of a group of 8 instructions
            new[f, lo] = a; a += u - lo
    assert a <= end; ent = {f: new[f, f] for f in order}; blob = bytearray(struct.pack('>I', 0x60000000) * ((a - base + 3) // 4))
    for f in order:
        run = [(lo, u, new[f, lo] - lo) for lo, u, hi in R[f]['used']]; out = R[f]['out']
        def mv(t):
            for lo, u, d in run:
                if lo <= t < u: return t + d
            return ent.get(t, t)
        for lo, u, d in run:
            for x in range(lo, u, 4):
                w = out[x]; o = w >> 26
                if o == 18:
                    assert not w & 2; t = x + ((w & 0x3fffffc ^ 0x2000000) - 0x2000000); t = ent.get(t, t) if w & 1 else mv(t); v = t - (x + d); assert -0x2000000 <= v < 0x2000000; w = w & 0xfc000003 | v & 0x3fffffc
                elif o == 16:
                    t = x + ((w & 0xfffc ^ 0x8000) - 0x8000); v = mv(t) - (x + d); assert not w & 2
                    if not -0x8000 <= v < 0x8000: raise ValueError('conditional jump too far')
                    w = w & 0xffff0003 | v & 0xfffc
                struct.pack_into('>I', blob, x + d - base, w)
    L = []; W = P.G.W; n = len(W); A = np.arange(n, dtype=np.int64) * 4 + B; d = (W & 0x3fffffc ^ 0x2000000) - 0x2000000; code = P.G.cls == 1; hit = np.nonzero(code & (W >> 26 == 18) & (W & 2 == 0) & np.isin(A + d, np.array(order)))[0]; far = 0
    ptr = {P.word(x) for x in range(OPD[0], OPD[0] + OPD[1], 8)}; loop = set()
    for i in hit.tolist():
        x = int(A[i]); w = int(W[i]); t = x + int(d[i])
        if x in other: continue                                                          # this word belongs to somebody else
        if not w & 1 and any(lo <= x < hi for lo, u, hi in R[t]['used']): loop.add(t); continue   # a jump to the first instruction inside of the function itself
        v = ent[t] - x
        if -0x2000000 <= v < 0x2000000: L.append((x, w, w & 0xfc000003 | v & 0x3fffffc))
        else: far += 1; ptr.add(t)
    for f in order:
        if f in ptr and f not in loop: L.append((f, P.word(f), 0x48000000 | ent[f] - f & 0x3fffffc))
    assert len({x[0] for x in L}) == len(L); return bytes(blob), sorted(L), ent


def fkey(P, f, base, T):
    """everything the new code of function f and its proof depend on, as one number: words, blocks, needs, what is known about the called functions, profile, tool (base)"""
    G, L = P.G, P.L; h = hashlib.sha1(base); m = lambda x: x.to_bytes(16, 'big'); at = lambda b: int(G.start[b]) if b >= 0 else -1; sp = Special(P); h.update(repr((f, T.get('%x' % f), L.ret(P.idx[f]), at(L.blk[f]), int(G.owner[L.blk[f]]) == P.idx[f])).encode())
    for b in P.own[f]:
        k = int(G.kind[b]); a, e = int(G.start[b]), int(G.end[b]); t = int(G.call[b]) if k in (CALL, STOP, ICALL) else at(int(G.jump[b])) if k in (TAIL, CTAIL) else 0
        h.update(P.f[a - B:e - B]); h.update(m(L.livein(b))); h.update(repr((a, e, k, at(int(G.next[b])), at(int(G.jump[b])), int(G.call[b]), [at(int(x)) for x in G.succ(b)])).encode())
        if k in (CALL, STOP, ICALL, TAIL, CTAIL): h.update(repr((L.args(t), L.carried(t), L.isown(t), t > 1 and t in sp, L.livein(int(G.next[b])) if G.next[b] >= 0 else 0)).encode())
    return h.digest()


def main(A):
    t0 = time.time(); src, dst = A[0], A[1]; what = '1500'; mingain = 0.0002; opt = {}; room = None; orig = ROOT + '/input/EBOOT.elf'; cache = os.path.dirname(os.path.abspath(dst)) + '/reopt.cache/'; jobs = 2; other = {}
    for a in A[2:]:
        if a[0] in '+-' and a[1:] in block.OPT: opt[a[1:]] = int(a[0] == '+')
        elif a.startswith('room='): room = [int(x, 16) for x in a[5:].split('-')]
        elif a.startswith('orig='): orig = a[5:] or None
        elif a.startswith('leave='):
            for n in [m for q in a[6:].split(',') for m in sorted(glob.glob(q))]:
                for k, p in json.load(open(n, encoding='utf8')).get('parts', {}).items():
                    if 'places' in p: other.update({int(x[0], 16): k for x in p['places']})
                    for q in p.get('files', []):                                          # numbers in the source of the part that lie in a game function (compared return addresses): this function is left alone too
                        if os.path.exists(q): other.update({int(x, 16): k + ' (number in its source)' for x in re.findall(r'\b0x([0-9a-fA-F]{5,6})\b', re.sub(r'(?m)(#|//).*$', '', re.sub(r'(?s)/\*.*?\*/', '', open(q, encoding='utf8', errors='replace').read())))})
        elif a.startswith('cache='): cache = a[6:].rstrip('/\\') + '/'
        elif a.startswith('jobs='): jobs = int(a[5:])
        elif a.startswith('gain='): mingain = float(a[5:])
        else: what = a
    os.makedirs(cache, exist_ok=True); cfg.CACHE = cache; T = json.load(open(HERE + '/hot.json')); P = Prog(src, orig); G = P.G; P.relax = bool(dict(block.OPT, **opt)['own']); t1 = time.time(); say = print
    ms = {int(k, 16): v[0] for k, v in T.items()}; order = sorted(ms, key=lambda f: -ms[f])
    if re.fullmatch(r'\d{1,4}', what): lst = order; want = int(what)
    elif what.startswith('ms='): lst = [f for f in order if ms[f] >= float(what[3:])]; want = len(lst)
    else: lst = [int(x, 16) for x in re.findall(r'[0-9a-fA-F]+', re.sub('#.*', '', open(what).read()) if os.path.exists(what) else what)]; want = len(lst)
    left = collections.OrderedDict(); todo = []; used = collections.defaultdict(list)
    for x in other:
        if TEXT[0] <= x < TEXT[1] and G.block(x) >= 0 and (x not in P.idx or not other[x].endswith(')')): used[int(G.entry[G.owner[G.block(x)]])].append(x)
    for f in lst:
        if len(todo) >= want: break
        r = P.why(f) or ['changed by part ' + other[x] for x in used.get(f, ())][:1]
        if r: left[f] = ', '.join(r)
        else: todo.append(f)
    tool = b''.join(open(HERE + '/' + n + '.py', 'rb').read() for n in ('dec', 'needs', 'vals', 'func', 'block', 'gen', 'model', 'check', 'reopt')) + repr((sorted(dict(block.OPT, **opt).items()),)).encode(); base = hashlib.sha1(tool).digest()
    cf = cache + 'done_%s.pkl' % hashlib.sha1(tool + hashlib.sha1(P.f).digest()).hexdigest()[:16]; done = pickle.load(open(cf, 'rb')) if os.path.exists(cf) else {}; rest = [f for f in todo if f not in done]; stat = collections.Counter(); again = 0
    if rest:                                                                              # functions for which nothing has changed since another program (all inputs the same, see fkey) are not done again
        keys = {f: fkey(P, f, base, T) for f in rest}; done.setdefault('#', [{}])[0].update(keys)
        for n in sorted(glob.glob(cache + 'done_*.pkl'), key=os.path.getmtime)[::-1][:4]:
            d = pickle.load(open(n, 'rb')); o = d.get('#', [{}])[0]
            for f in rest:
                if f not in done and f in d and o.get(f) == keys[f]: done[f] = d[f]; again += 1
        rest = [f for f in rest if f not in done]
    if rest:
        if jobs > 1 and len(rest) > 60:
            import multiprocessing as mp
            with mp.Pool(jobs, _init, (src, orig, cache, opt, T, P.clean)) as pool:
                for f, r, st in pool.imap_unordered(_work, rest, 8): done[f] = r; stat.update(st)
        else:
            _W.update(P=P, K=check.Checker(G, P.L, Special(P)), opt=opt, T=T)
            for f in rest: f, r, st = _work(f); done[f] = r; stat.update(st)
    if len(rest) + again:
        for n in sorted(glob.glob(cache + 'done_*.pkl'), key=os.path.getmtime)[:-7]: os.remove(n)
        pickle.dump(done, open(cf, 'wb'))
    R = {f: done[f] for f in todo if isinstance(done[f], dict)}; bad = {f: done[f] for f in todo if not isinstance(done[f], dict)}; new = bytearray(P.f); ch = []; few = [f for f in R if R[f]['ms0'] - R[f]['ms1'] <= mingain]
    for f in few: bad[f] = 'NO GAIN: %.4f ms by the cost model' % (R[f]['ms0'] - R[f]['ms1']); del R[f]
    for f, r in R.items():
        ok = [(int(G.start[b]), int(G.end[b])) for b in P.own[f]]
        for a, w in sorted(r['out'].items()):
            assert any(lo <= a < hi for lo, hi in ok), hex(a); o = P.word(a)
            if o != w: struct.pack_into('>I', new, P.off(a), w); ch.append((a, o, w))
    ch.sort(); assert len({a for a, o, w in ch}) == len(ch); open(dst, 'wb').write(new); json.dump([['%x' % a, '%08x' % o, '%08x' % w] for a, o, w in ch], open(dst + '.words.json', 'w', newline='\n'))
    n0 = sum(r['n0'] for r in R.values()); n1 = sum(r['n1'] for r in R.values()); m0 = sum(r['ms0'] for r in R.values()); m1 = sum(r['ms1'] for r in R.values()); X = []
    X.append('%s -> %s: %d functions rewritten and proven, %d words changed, %d -> %d instructions' % (os.path.basename(src), os.path.basename(dst), len(R), len(ch), n0, n1)); X.append('samples (all six threads, mean of k0 and k1): %.2f ms per picture in these functions, %.2f ms after it by the cost model' % (m0, m1))
    X.append('left alone: %d by rule, %d by the rewriter, %d not proven, %d without a gain worth it' % (len(left), sum(not v.startswith('NO') for v in bad.values()), sum(v.startswith('NOT PROVEN') for v in bad.values()), len(few))); X.append('options: ' + ' '.join('%s=%d' % x for x in dict(block.OPT, **opt).items())); X.append('')
    X.append('%-8s %6s %6s %6s %8s %8s' % ('function', 'before', 'after', 'words', 'ms', 'ms after')); cw = collections.Counter()
    for a, o, w in ch: cw[int(G.entry[G.owner[G.block(a)]])] += 1
    for f, r in sorted(R.items(), key=lambda x: x[1]['ms1'] - x[1]['ms0']): X.append('%-8x %6d %6d %6d %8.4f %8.4f' % (f, r['n0'], r['n1'], cw[f], r['ms0'], r['ms1']))
    X.append(''); X.append('left alone:')
    for f, r in sorted(list(left.items()) + list(bad.items()), key=lambda x: -ms.get(x[0], 0)): X.append('%-8x %8.4f ms  %s' % (f, ms.get(f, 0), r))
    open(dst + '.reopt.txt', 'w', newline='\n', encoding='utf8').write('\n'.join(X) + '\n'); [say(x) for x in X[:4]]
    if room:
        blob, L, ent = place(P, R, *room, other); json.dump({'stubs': ['%x' % room[0], blob.hex()], 'off': [['%x' % a, '%08x' % o] for a, o, w in L], 'on': [['%x' % a, '%08x' % w] for a, o, w in L], 'moved': {'%x' % a: '%x' % b for a, b in ent.items()}}, open(dst + '.room.json', 'w', newline='\n'))
        say('room: %d functions, %d bytes at %x..%x, %d places, %.2f -> %.2f ms' % (len(ent), len(blob), room[0], room[0] + len(blob), len(L), sum(R[f]['ms0'] for f in ent), sum(R[f]['ms1'] for f in ent)))
    say('%.1f s (graph and needs %.1f s, %d functions taken over from an earlier run)' % (time.time() - t0, t1 - t0, again)); return R, bad, left, ch


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1:])
