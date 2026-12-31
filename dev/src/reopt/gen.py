"""gen.py: new code for a whole function: blocks from the last to the first, then the layout at the old place."""
from func import *
from block import Block, NoWay, words, old, cycles, OPT, FIXED, FIXLIST, clsname
from needs import FLAGS, OWNCODE, names
from dec import dec


class Gen:
    def __init__(s, F, opt=OPT, stat=None):
        s.F = F; s.opt = dict(OPT, **opt); s.stat = stat if stat is not None else {}; F.forward = bool(s.opt['forward']); s.rounds = F.analyse(); G, L = F.G, F.L
        lo = min([q.m[1] for r in F.recs.values() for q in r if q.m and q.m[4]] + [0]); F.shift = 64 - lo
        s.allpriv = (1 << F.shift + max([q.m[1] + q.m[2] for r in F.recs.values() for q in r if q.m and q.m[4]] + [0])) - 1
        s.back = {b for b in F.own if any(F.pos[q] >= F.pos[b] for q in F.pred[b])}
        s.wr = {}; s.leave = {}                                                          # registers a block writes (with the call at its end), what must be in place when the function is left there
        for b in F.own:
            m = 0
            for i in F.ins[b]: m |= i.dm
            k = F.kind[b]; out = F.out[b]; x = 0
            if k in (CALL, ICALL): m |= VOL | LRB
            t = F.term[b]
            if t is not None: m |= t.dm
            s.wr[b] = m; keep = bits(1, 2, 13)
            to = int(G.call[b]) if k in (CALL, STOP) else int(G.start[G.jump[b]]) if k in (TAIL, CTAIL) and G.jump[b] >= 0 else 0
            if L.isown(to):                                                                # our own code: also flags, r0, preserved registers; what is read behind the call has to be there before it
                x = L.args(to) | keep | (L.livein(int(G.next[b])) & (FLAGS | 1) if k == CALL and G.next[b] >= 0 else 0) | (NONV | LRB if k in (TAIL, CTAIL) else 0)
            elif k in (CALL, STOP): x = L.args(int(G.call[b])) & (~NONV | keep) & ~FLAGS
            elif k == ICALL: x = ARGS
            elif k in (TAIL, CTAIL): x = L.args(int(G.start[G.jump[b]])) & (~NONV | keep) & ~FLAGS | NONV | LRB if G.jump[b] >= 0 else ARGS | NONV | LRB
            elif k == IJUMP: x = ARGS | NONV | LRB
            elif k in (RET, CRET): x = NONV | L.ret(F.f) & ~FLAGS | LRB
            s.leave[b] = x | 2

    def needs(s, b, LI):
        """what has to be in the registers at the end of block b: {register: value}"""
        F = s.F; k = F.kind[b]; m = s.leave[b]; t = F.term[b]; out = F.out[b]
        for x in F.succ[b]:
            y = LI[x]
            if k in (CALL, ICALL): y &= ~(VOL | LRB)
            if t is not None: y &= ~(t.dm if t.k in ('bc', 'bclr') else 0)
            m |= y
        return {r: out[r] for r in range(107) if m >> r & 1 and out[r] not in F.junk}

    def allowed(s, LI):
        F = s.F; A = {}
        for b in F.rpo:
            if b == F.first: A[b] = (1 << 107) - 1; continue
            m = (1 << 107) - 1
            for q in F.pred[b]:
                if q in A: m &= A[q] | s.wr[q]
            A[b] = m & LI[b] if b in s.back else m
        return A

    def round(s, LI, PL):
        """all blocks once; LI, PL = what is assumed for blocks that lead back"""
        F = s.F; al = s.allowed(LI); LI = dict(LI); PL = dict(PL); LI0 = dict(LI); PL0 = dict(PL); s.B = {}; s.LO = {}; s.PLO = {}
        for b in reversed(F.rpo):
            LO = s.needs(b, LI); pl = 0
            for x in F.succ[b]: pl |= PL[x]
            k = F.kind[b]
            if k in (CALL, ICALL, STOP, TAIL, CTAIL, IJUMP): q = max(0, F.V.o[F.out[b][1]] + 48 + F.shift); pl |= (1 << max(q, F.shift)) - 1 >> q << q              # stack bytes a called function may read: everything from 48(r1) up
            out = sum(1 << r for r in LO); B = Block(F, b, LO, pl, al[b], s.opt, s.stat); T = [F.term[b].w] if F.term[b] is not None else []; O = words(F, b)
            try: W = B.make(0)
            except NoWay as e: W = None; s.stat[str(e)] = s.stat.get(str(e), 0) + 1
            if s.F.G.start[b] >= OWNCODE: W = None                                       # our own code between the blocks of the game stays as it is
            if W is not None and (cycles(F, b, W + T, 0, out) > cycles(F, b, O + T, 0, out) + .1 + 4 * B.tocs or B.LI & ~al[b]): W = None; s.stat['slower'] = s.stat.get('slower', 0) + 1
            if W is None: li, p = old(F, b, LO, pl); W = O; B = None
            else: li, p = B.LI, B.PL
            if li & ~(al[b] | bits(*[r for r in range(107) if F.inn[b][r] in F.junk])): raise NoWay('needs more than allowed')
            LI[b] = li; PL[b] = p; s.B[b] = (W, B); s.LO[b] = out; s.PLO[b] = pl
        for b in s.back:
            if LI[b] & ~LI0[b] or PL[b] & ~PL0[b]: raise NoWay('more needed than assumed')
        return LI, PL

    def run(s):
        F, L = s.F, s.F.L; LI = {b: L.livein(b) for b in F.own}; PL = {b: s.allpriv for b in F.own}; LI, PL = s.round(LI, PL); best = s.B, s.LO, LI, PL
        if s.back:
            for r in range(2):
                try: LI, PL = s.round(LI, PL); best = s.B, s.LO, LI, PL
                except NoWay as e: s.stat['round ' + str(e)] = s.stat.get('round ' + str(e), 0) + 1; break
        s.B, s.LO, s.LI, s.PL = best
        x = s.LI[F.first] & ~(L.livein(F.first) | NONV | LRB)
        if x: raise Skip('needs more at the entry: ' + names(x))
        return s

    def layout(s):
        """-> {address: word} for all words of the function, {block: new address}"""
        F, G = s.F, s.F.G; own = sorted(F.own, key=lambda b: G.start[b]); s.at = {}; code = []; runs = []; s.last = {}
        for b in own:
            if runs and runs[-1][1] == int(G.start[b]): runs[-1][1] = int(G.end[b]); runs[-1][2].append(b)
            else: runs.append([int(G.start[b]), int(G.end[b]), [b]])
        out = {}; fix = []; s.n0 = s.n1 = 0; s.used = []
        for lo, hi, bl in runs:
            a = lo
            for n, b in enumerate(bl):
                W, B = s.B[b]; s.at[b] = a; t = F.term[b]
                if B is not None and a & 4 and s.opt['sched']:
                    try:
                        X = B.best(1)
                        if cycles(F, b, X + ([t.w] if t is not None else []), 1, s.LO[b]) < cycles(F, b, W + ([t.w] if t is not None else []), 1, s.LO[b]) - .1: W = X
                    except NoWay: pass
                for w in W: out[a] = w; a += 4
                if t is not None:
                    if t.k == 'b' and F.kind[b] == JUMP and a < OWNCODE and n + 1 < len(bl) and F.succ[b] == [bl[n + 1]]: continue
                    fix.append((a, b)); a += 4
            if a > hi: raise Skip('longer than before')
            s.n0 += (hi - lo) >> 2; s.n1 += (a - lo) >> 2; s.used.append((lo, a, hi))
            while a < hi: out[a] = 0x60000000; a += 4
        for a, b in fix:
            w = F.term[b].w; o = w >> 26; j = int(G.jump[b])
            if o in (16, 18):
                if o == 18 and w & 1: d = int(G.call[b]) - a if F.kind[b] in (CALL, STOP) else None
                else: d = (s.at[j] if j in s.at and F.kind[b] in (COND, JUMP) else int(G.start[j])) - a
                if d is None: raise Skip('branch')
                if o == 16:
                    if not -32768 <= d <= 32764: raise Skip('branch too far')
                    w = w & 0xffff0003 | d & 0xfffc
                else: w = w & 0xfc000003 | d & 0x3fffffc
            out[a] = w
        return out
