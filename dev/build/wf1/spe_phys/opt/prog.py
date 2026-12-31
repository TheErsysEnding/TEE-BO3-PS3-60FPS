"""prog.py: a finished SPE program: instructions, which registers are alive where, which stack places below r1 are still read"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_phys')
from spuisa import *
ALL = (1 << 128) - 1
RET0 = sum(1 << r for r in [1, 2, 3] + list(range(80, 128)))                              # what a caller may want to see after a call at least (ABI)
class Prog:
    def __init__(s, data, base=0x4000, text_end=None):
        s.base = base; s.W = words(data); s.n = len(s.W); s.end = base + 4 * s.n; s.I = [dec(w) for w in s.W]; s.tend = text_end or s.end; s.live = None; s.below = {}; s.ext = None
    def ins(s, pc): return s.I[(pc - s.base) >> 2]
    def liveness(s, indirect=None, retmask=None):
        """indirect: registers that an unknown callee / unknown place reads (default all); retmask: registers that can carry something behind a call (the others are destroyed by every call: rule of the SPU compilers, r4..r79)
        live[k] = registers whose value may still be read when the program stands at instruction k.  Every return goes to every place behind a call; calls through a register, jumps through a register: everything is alive"""
        n = (s.tend - s.base) >> 2; use = [0] * n; kill = [0] * n; kind = [0] * n; tg = [0] * n; rets = []
        for k in range(n):
            i = s.I[k]; u = 0
            for r in i.src: u |= 1 << r
            use[k] = u; kill[k] = 1 << i.dst if i.dst is not None else 0; a = s.base + 4 * k; o = i.op
            t = target(i, a) if i.op in BR else None
            if t is not None and not (s.base <= t < s.tend): t = None; bad = 1
            else: bad = 0
            if o in ('br', 'bra'): kind[k] = 1; tg[k] = (t - s.base) >> 2 if not bad else -1
            elif o in ('brsl', 'brasl'):
                kind[k] = 2; tg[k] = (t - s.base) >> 2 if not bad else -1; rets.append(k + 1)
            elif o in ('brz', 'brnz', 'brhz', 'brhnz'): kind[k] = 3; tg[k] = (t - s.base) >> 2 if not bad else -1
            elif o == 'bi': kind[k] = 4 if i.ra == 0 else 5
            elif o in ('bisl', 'bisled'): kind[k] = 5; rets.append(k + 1)
            elif o in ('biz', 'binz', 'bihz', 'bihnz'): kind[k] = 6 if i.ra == 0 else 5
            elif o in ('iret', 'stop', 'stopd', 'bad'): kind[k] = 5
        ANY = ALL if indirect is None else indirect; RM = ALL if retmask is None else retmask; L = [0] * (n + 1); L[n] = ANY; ret = RET0; site = s.site if indirect is None and hasattr(s, 'site') else {}; ch = True; rounds = 0
        while ch:
            ch = False; rounds += 1
            for k in range(n - 1, -1, -1):
                q = kind[k]
                if q == 0: o = L[k + 1]
                elif q == 1: o = L[tg[k]] if tg[k] >= 0 else ANY
                elif q == 2: o = L[tg[k]] if tg[k] >= 0 else s.ext if s.ext is not None else ANY
                elif q == 3: o = L[k + 1] | (L[tg[k]] if tg[k] >= 0 else ANY)
                elif q == 4: o = ret
                elif q == 5: o = site.get(k, ANY)
                else: o = L[k + 1] | ret
                v = use[k] | o & ~kill[k]
                if v != L[k]: L[k] = v; ch = True
            r = ret
            for k in rets:
                if k <= n: r |= L[k] & RM
            if r != ret: ret = r; ch = True
        s.live = L; s.retlive = ret; s.rounds = rounds; return L
    def defined(s):
        """D[k]: registers that can hold something a compiler still counts on in front of instruction k (every call destroys r2..r79 except the values it returns)"""
        n = (s.tend - s.base) >> 2; D = [None] * n; KEEP = RET0 | s.retregs; ent = {0}; suc = [()] * n; calls = []
        for k in range(n):
            i = s.I[k]; a = s.base + 4 * k; o = i.op; t = target(i, a) if o in BR else None; tk = (t - s.base) >> 2 if t is not None and s.base <= t < s.tend else None
            if o in ('br', 'bra'): suc[k] = (tk,) if tk is not None else ()
            elif o in ('brsl', 'brasl'): calls.append((k, tk)); ent.add(tk) if tk is not None else 0
            elif o in ('bisl', 'bisled'): calls.append((k, None))
            elif o in ('brz', 'brnz', 'brhz', 'brhnz'): suc[k] = tuple(x for x in (k + 1, tk) if x is not None and x < n)
            elif o in ('bi', 'iret', 'stop', 'stopd', 'bad'): pass
            else: suc[k] = (k + 1,) if k + 1 < n else ()
        tail = {k: tk for k, tk in calls}; work = []
        def join(k, v):
            if k is None or k >= n: return
            q = D[k]; z = v if q is None else q | v
            if z != q: D[k] = z; work.append(k)
        start = (1 << 1) | sum(1 << r for r in range(3, 11)) | sum(1 << r for r in range(80, 128)) | 5
        def run():
            while work:
                k = work.pop(); i = s.I[k]; v = D[k]
                if i.dst is not None: v |= 1 << i.dst
                if k in tail:
                    if tail[k] is not None: join(tail[k], v)
                    else:
                        for e in taken: join(e, v)
                    join(k + 1, v & KEEP | s.retregs | 1)
                else:
                    for x in suc[k]: join(x, v)
        code = {s.base + 4 * k for k in ent if k is not None}; taken = set()                    # functions whose address is used as a value
        for k in range(n):
            i = s.I[k]
            if i.op == 'ila' and i.imm in code: taken.add((i.imm - s.base) >> 2)
        for w in s.W[n:]:
            if s.base <= w < s.tend and not w & 3: taken.add((w - s.base) >> 2)
        join(0, start)
        for e in taken: join(e, start)
        run()
        for k in range(n):                                                                     # code that nobody reaches by a known way (tables of jumps, functions used only by address)
            if D[k] is None: join(k, ALL); run()
        s.D = D; return D
    def analyse(s):
        """two steps: first find the registers that code behind calls really reads (values returned in more than r3 and half filled registers), then the final sets"""
        B = RET0; s.liveness(indirect=B); s.retregs = s.retlive; s.defined(); s.site = {}
        for k in range(len(s.D)):
            i = s.I[k]
            if i.op in ('bisl', 'bisled'):
                m = RET0 | 1 << i.ra | 1; r = 3
                while r < 80 and s.D[k] >> r & 1: m |= 1 << r; r += 1                          # arguments lie in r3, r4 .. without a gap
                s.site[k] = m
            elif i.op in ('bi', 'biz', 'binz', 'bihz', 'bihnz') and i.ra: s.site[k] = s.D[k] | 1 << i.ra
        s.liveness(indirect=None, retmask=s.retregs); return s
    def livein(s, pc): return s.live[(pc - s.base) >> 2]
    def r1steps(s):
        """changes of r1 by a register (large frames): {pc: amount}; only those of functions whose r1 is right again at every return, all others are unknown"""
        if hasattr(s, 'r1d'): return s.r1d
        s.r1d = {}; ent = {s.base}
        for k in range((s.tend - s.base) >> 2):
            a = s.base + 4 * k; i = s.I[k]
            if i.op in ('brsl', 'brasl'): ent.add(target(i, a))
            elif i.op == 'ila' and s.base <= i.imm < s.tend and not i.imm & 3: ent.add(i.imm)
            if i.op == 'a' and i.rt == 1 and 1 in (i.ra, i.rb):
                r = i.rb if i.ra == 1 else i.ra; b = a - 4
                while b >= s.base and a - b < 0x4000 and s.ins(b).dst != r and s.ins(b).op not in ('bi',): b -= 4
                if b >= s.base and s.ins(b).dst == r and s.ins(b).op in ('il', 'ila'): s.r1d[a] = s.ins(b).imm
        ent |= {w for w in s.W[(s.tend - s.base) >> 2:] if s.base <= w < s.tend and not w & 3}; good = {}
        for f in ent:
            if f is None or not s.base <= f < s.tend: continue
            seen = set(); st = [(f, 0)]; used = set(); ok = True
            while st and ok:
                a, d = st.pop()
                if (a, d) in seen or not s.base <= a < s.tend: continue
                seen.add((a, d)); i = s.ins(a); o = i.op
                if len(seen) > 40000: ok = False
                if i.dst == 1:
                    if o == 'ai' and i.ra == 1: d += i.imm
                    elif a in s.r1d: d += s.r1d[a]; used.add(a)
                    else: ok = False
                if d > 0: ok = False
                if o in ('br', 'bra'): st.append((target(i, a), d))
                elif o in ('brsl', 'brasl', 'bisl'): st.append((a + 4, d))
                elif o in ('brz', 'brnz', 'brhz', 'brhnz'): st.append((target(i, a), d)); st.append((a + 4, d))
                elif o in CONDBR:
                    if d: ok = False
                    st.append((a + 4, d))
                elif o == 'bi':
                    if d: ok = False
                elif o in ('iret', 'stop', 'stopd', 'bad'): pass
                else: st.append((a + 4, d))
            for a in used: good[a] = good.get(a, True) and ok
        s.r1d = {a: v for a, v in s.r1d.items() if good.get(a)}; return s.r1d
    def reads_below(s, pc):
        """offsets below r1 (seen from pc) that the code behind pc may read before the function ends or calls: only the ends of functions do that.  None = not known, every place counts"""
        if pc in s.below: return s.below[pc]
        out = set(); seen = set(); st = [(pc, 0)]; n = 0; big = s.r1steps()
        while st:
            a, d = st.pop()
            if (a, d) in seen: continue
            seen.add((a, d)); n += 1
            if n > 12000: out = None; break
            if not s.base <= a < s.tend: out = None; break
            i = s.ins(a); o = i.op
            if o in ('lqd', 'stqd') and i.ra == 1:
                x = d + 16 * i.imm
                if o == 'lqd' and x < 0: out.add(x)
            elif o == 'lqx' and 1 in (i.ra, i.rb): out = None; break
            if i.dst == 1:
                if o == 'ai' and i.ra == 1: d += i.imm
                elif a in big: d += big[a]
                else: out = None; break
            if d > 0x3000 or d < -0x3000: out = None; break
            if o in ('br', 'bra'): st.append((target(i, a), d))
            elif o in ('brsl', 'brasl', 'bisl'): st.append((a + 4, d))
            elif o in ('brz', 'brnz', 'brhz', 'brhnz'): st.append((target(i, a), d)); st.append((a + 4, d))
            elif o in ('biz', 'binz', 'bihz', 'bihnz'): st.append((a + 4, d))
            elif o in ('bi', 'iret', 'stop', 'stopd', 'bad'): pass
            else: st.append((a + 4, d))
        s.below[pc] = out; return out
