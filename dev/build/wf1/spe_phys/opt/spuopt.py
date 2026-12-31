"""spuopt.py: fast copies of the hot ways of a finished SPE program, everything else stays as it is.   see README"""
from back import *
import select_ as sel, numpy as np
class Out: pass
def compile_trace(prog, t, rom, window=400, opt=None):
    b = build(prog, t.pcs, t.endpc, t.cnt, rom, opt)
    if b is None: return None
    N = b.N; S = b.S; order = b.order; M = set(); st = []
    for n in order:
        q = N[n]
        if q.k in ('store', 'chan', 'halt', 'exit'): M.add(n); st += [x for x in q.a]
    end = b.end; st += list(end.regs.values())
    while st:
        v = st.pop()
        if v in M or N[v].k == 'in': continue
        M.add(v); st += list(N[v].a)
    # loads that only exits need: on the main way when something behind them may change the place
    conf = {}
    for n in order:
        if N[n].k in ('store', 'chan'):
            for u in N[n].dep: conf.setdefault(u, n)
    ch = True
    while ch:
        ch = False
        for e in b.exits:
            seen = set(); st = list(N[e].regs.values()) + [v for o, v in N[e].pend]
            while st:
                v = st.pop()
                if v in seen or v in M or N[v].k in ('in', 'const'): continue
                seen.add(v); st += list(N[v].a)
                if N[v].k == 'load' and conf.get(v, 1 << 30) < e:
                    ch = True; z = [v]
                    while z:
                        x = z.pop()
                        if x in M or N[x].k == 'in': continue
                        M.add(x); z += list(N[x].a)
    M.add(end.i); ids = sorted(M - {end.i}) + [end.i]; inmap = {n.i: n.imm for n in N if n.k == 'in'}
    if end.dyn is not None: pass
    while True:
        try: out, snaps, lazy = block(b, ids, inmap, end.regs, S, rom, b.exits, window); break
        except Full:
            window = window * 2 // 3
            if window < 20: return None
    r = Out(); r.b = b; r.t = t; r.head = t.head; r.main = out; r.end = end; r.window = window; r.stubs = []; r.ninst = len(ids)
    if end.dyn is not None: fixdyn(out, end)
    for e in b.exits:
        q = N[e]; k0 = len(N); idl = sorted(lazy[e]); lds = [x for x in idl if N[x].k == 'load']
        for o, v in sorted(q.pend): n = b.new('store', 'stqd', None, (v, S)); z = N[n]; z.base = S; z.off = o; z.enc = ('d', S, o >> 4); z.dep = lds; idl.append(n)
        n = b.new('end', 'end', None, ()); z = N[n]; z.to = q.to; z.dyn = q.dyn; idl.append(n)
        for w2 in (400, 60, 20, 6, 2):
            try: so, _, _ = block(b, idl, snaps[e], q.regs, S, rom, [], w2); break
            except Full: so = None
        if so is None: return None
        if q.dyn is not None: fixdyn(so, z)
        r.stubs.append((e, so, q))
    return r
def fixdyn(out, q):
    o, s, d = out[-1][1]; out[-1][1] = (o, (q.dyn,), None)
def link(prog, res, at, direct=True):
    """addresses for everything.  at = local store address of the new code.  Result: words, table head -> address, info"""
    W = []; fix = []; head = {}; info = []; base = at
    def add(out, hint):
        if len(W) & 1: W.append(NOP)
        w, br = layout([list(c) for c in out], hint); a = len(W); W.extend(w); return a, br, len(w)
    for r in res:
        a, br, n = add(r.main, True); head[r.head] = base + 4 * a; r.addr = base + 4 * a; r.nwords = n; r.br = [(a + k, o) for k, o in br]
    for r in res:
        r.stubaddr = {}
        for e, so, q in r.stubs:
            triv = len(so) == 1 and so[0][0] is None and q.dyn is None
            if triv: r.stubaddr[e] = None; continue
            hot = q.cnt >= 30 and len(so) > 6; a, br, n = add(so, hot); r.stubaddr[e] = (base + 4 * a, a, br, n)
    def dest(to): return head.get(to, to) if direct else to
    def rel(k, to): d = (to - (base + 4 * k)) >> 2; return (d & 0xffff) << 7
    for r in res:
        stub = {e: q for e, so, q in r.stubs}
        def fixb(br, to, dyn, off=0):
            for k, o in br:
                k += off
                if o[0].k == 'end':
                    if dyn is None: W[k] |= rel(k, dest(to))
                elif o[0].k == 'hint':
                    e = max(x for x, y in br if y[0].k == 'end') + off; dist = e - k
                    if dyn is None: W[k] = enc('hbrr', rc=dist, imm=((dest(to) - (base + 4 * k)) >> 2))
                    else: W[k] = enc('hbr', ra=dyn, rc=dist)
        for k, o in r.br:
            if o[0].k == 'exit':
                q = stub[o[0].node]; x = r.stubaddr[o[0].node]; W[k] |= rel(k, x[0] if x else dest(q.to))
        fixb([x for x in r.br if x[1][0].k != 'exit'], r.end.to, r.end.dyn)
        for e, so, q in r.stubs:
            x = r.stubaddr[e]
            if x: fixb(x[2], q.to, q.dyn, x[1])
    return W, head
def patch(prog, W, head, at):
    """the program with the new code: the first instruction of every trace becomes a jump"""
    w = list(prog.W); n = (at - prog.base) >> 2
    if len(w) < n: w += [0] * (n - len(w))
    w[n:n + len(W)] = W
    for pc, a in head.items(): w[(pc - prog.base) >> 2] = enc('br', imm=(a - pc) >> 2)
    return struct.pack('>%dI' % len(w), *w)
def checkall(prog, res, W, head, at, rom, stop=10):
    import check as C
    code = {at + 4 * k: w for k, w in enumerate(W)}; back = {a: pc for pc, a in head.items()}; bad = n = 0
    for r in res:
        try: n += C.check(prog, r.b.pcs, r.b.endpc, code, r.addr, back, rom)
        except C.Wrong as e:
            bad += 1
            if bad <= stop: print('  WRONG trace %x (%x): %s' % (r.head, r.addr, e))
    print('checked: %d traces, %d ways out, %d wrong; %d tests that are always the same' % (len(res), n, bad, C.CONST[0])); C.CONST[0] = 0; return bad
if __name__ == '__main__':
    import time, os; sys.path.insert(0, '..'); from lst import image; k = sys.argv[1]; at = int(sys.argv[2], 16); outf = sys.argv[3]; o = dict(x.split('=') for x in sys.argv[4:]); t0 = time.time()
    te, rom = {'phys': (0x15940, (0x15940, 0x15cb0)), 'coll': (0x12b30, (0x12b30, 0x13230))}[k]; p = Prog(image(k), text_end=te).analyse(); path = np.fromfile('../path_%s.bin' % k, np.uint16)
    s = sel.choose(p, path, rounds=int(o.get('rounds', 300)), budget=int(o.get('budget', 30000)), maxlen=int(o.get('maxlen', 1400)), keep=float(o.get('keep', 0.25)), dens=float(o.get('dens', 10))); print('covered %.2f %% with %d traces, %d instructions; %.1f s' % (100 * s.cover, len(s.T), sum(len(t.pcs) for t in s.T), time.time() - t0)); res = []
    skip = [int(x, 16) for x in o.get('skip', '').split(',') if x]
    for t in s.T:
        if t.head in skip: continue
        r = compile_trace(p, t, rom)
        if r is None: print('no trace at %x' % t.head); continue
        res.append(r)
    W, head = link(p, res, at); open(outf, 'wb').write(patch(p, W, head, at)); main = sum(r.nwords for r in res); print('new code %d bytes (main ways %d, exits %d); %.1f s' % (4 * len(W), 4 * main, 4 * (len(W) - main), time.time() - t0))
    if 'nocheck' not in o: checkall(p, res, W, head, at, rom)
    print('%.1f s' % (time.time() - t0))
    if 'v' in o:
        for r in res: print('%5x -> %5x: %4d original, %4d nodes, %4d words, %4d cycles, count %d, window %d, stubs %d words' % (r.head, r.addr, len(r.b.pcs), r.ninst, r.nwords, len(r.main), r.t.count, r.window, sum(x[3] for x in r.stubaddr.values() if x)))
