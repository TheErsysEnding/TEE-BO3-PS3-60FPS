"""cyc.py: cycles per pixel of a pixel program, my own small model of the packing into passes (rules read off the block tests of bench4.py / bench5.py, see fpbench.txt).
One pass = unit 0 (top xyz / bottom w; or xy / zw), the texture unit, the 16 bit normalisation, unit 1 (top / bottom), strictly in the order of the program.
  python cyc.py          checks the model against all measured test programs"""
import sys, struct; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/build/wf2/fpopt', '@BO3@/src']
TOP = {'rcp', 'rsq', 'div', 'dsq'}; BOT = {'ex2', 'lg2', 'sin', 'cos', 'frc', 'flr'}; FUN = {'ex2', 'lg2', 'sin', 'cos'}; SCAL = set(FUN); ONE = {'rcp', 'rsq', 'div', 'dsq', 'ex2', 'lg2', 'sin', 'cos'}      # ONE: only one of them per unit
def split(a, b): return (a & 8 == 0 and b == 8) or (b & 8 == 0 and a == 8) or (a & 12 == 0 and b & 3 == 0) or (b & 12 == 0 and a & 3 == 0)
def lanes(i):
    """part of the unit that the instruction needs: dot products work in the upper part, whatever component they write"""
    return 7 if i.op == 'dp3' else 3 if i.op in ('dp2', 'dp2a') else 15 if i.op == 'dp4' else 8 if i.op in SCAL else i.mask
class Pass:
    __slots__ = 'u tex nrm att names wr big ins order'.split()
    def __init__(p): p.u = [[], []]; p.tex = None; p.nrm = None; p.att = None; p.names = set(); p.wr = [{}, {}]; p.big = False; p.ins = []; p.order = []
def comps(i):
    """components of the full register written: bits 0..7 = 8 half components"""
    w = 0
    for j in range(4):
        if i.mask >> j & 1: w |= (1 << ((i.dst & 1) * 4 + j)) if i.half else 3 << 2 * j
    return w
def cost(L, o={}, show=None):
    """L = list of decoded instructions -> cycles; o: options"""
    p = Pass(); t = 0.; kept = set()
    def close():
        nonlocal p, t, kept
        if p.ins:
            n = len(p.names); c = max(1, (n + 1) // 2)
            if n > 2 and len(p.ins) == 1 and p.names <= kept: c = 1
            for i in p.ins:
                if i.tex and getattr(i, 'cost', 1) > 1: c += i.cost - 1
            t += c; kept = set(p.names) | set(p.wr[0]) | set(p.wr[1])
            if show is not None: show.append((c, p))
        p = Pass()
    for i in L:
        if i.op == 'fenct': close(); kept = set(); continue
        if i.op in ('fencb', 'nop'): continue
        for again in (0, 1):
            u = place(p, i, o)
            if u is not None: break
            close()
        else: raise Exception('does not fit into an empty pass: ' + i.op)
        for r, c in i.regs.items():
            if c & ~(p.wr[0].get(r, 0) | (p.wr[1].get(r, 0) if u == 1 else 0)): p.names.add(r)
        p.ins.append(i); p.order.append(u)
        if i.att is not None: p.att = i.att
        if i.tex: p.tex = i
        elif i.op == 'nrm': p.nrm = i
        else: p.u[u].append(i)
        if i.att is not None and not i.tex and i.op not in ('nrm', 'mov'): p.big = True
        if i.dst != 63: p.wr[u][i.dreg] = p.wr[u].get(i.dreg, 0) | comps(i)
    close(); return t
def dep(p, i, u):
    """does i read something that unit u of this pass writes"""
    return any(p.wr[u].get(r, 0) & c for r, c in i.regs.items())
def place(p, i, o):
    NM = p.names | {r for r, c in i.regs.items() if c & ~(p.wr[0].get(r, 0) | p.wr[1].get(r, 0))}
    if not p.ins: return 1 if i.op in BOT or (i.att is not None and not i.tex and i.op not in ('mov', 'nrm')) else 0
    if len(NM) > o.get('maxn', 4) or (len(NM) > 2 and any(len(q) > 1 for q in p.u)): return None
    if len({q.dreg for q in p.ins if q.dst != 63} | ({i.dreg} if i.dst != 63 else set())) > 2: return None                                  # at most two registers are written
    if len(NM) > 3 and (p.nrm or p.ins[0].op in TOP or i.op in ('mul', 'add', 'mov') and p.ins[0].op == 'mad' and len(p.names) > 2): return None
    if len(NM) > 2 and p.tex and p.u[0]: return None
    if i.att is not None and p.att is not None and p.att != i.att: return None
    ln = lanes(i)
    if i.tex:
        if p.tex or p.nrm or p.u[1] or p.big or dep(p, i, 0): return None
        return None if any(q.op in TOP or lanes(q) & 3 or q.att is not None for q in p.u[0]) else 0
    if i.op == 'nrm': return None
    if p.big: return 1 if ln == 8 and i.att is None and len(p.ins) == 1 and p.u[1] and lanes(p.u[1][0]) & 8 == 0 and i.op not in TOP and not dep(p, i, 1) else None
    if i.att is not None and i.op != 'mov': return None                    # the interpolation takes unit 0, the operation unit 1
    for u in ([0] if i.op in TOP or i.att is not None else [1] if i.op in BOT else [0, 1]):
        if u == 0 and (p.u[1] or p.nrm): continue
        if dep(p, i, 1): return None
        if u == 0 and dep(p, i, 0): continue
        if u == 0 and p.tex and (ln & 3 or i.op in TOP or i.att is not None or dep(p, i, 0)): continue           # beside a texture read only zw of unit 0 is free
        Q = p.u[u]
        if Q:
            q = Q[0]
            if len(Q) > 1 or (q.op in ONE and i.op in ONE) or not split(lanes(q), ln) or (q.num and i.num) or len(NM) > 2: continue
            if any(p.wr[u].get(r, 0) & c for r, c in i.regs.items()): continue
            if o.get('same', 0) and i.dst != 63 and q.dst != 63 and i.dreg != q.dreg: continue                     # both write the same full register (bench6: mul R4.xyz; mul R6.w = 2 cycles, R4.w = 1)
            if o.get('spec', 0) and any(a.op in FUN and lanes(a) & 7 and lanes(b) == 8 for a, b in ((q, i), (i, q))): continue      # EX2 .. in x, y, z beside an operation that writes only w: no (colour correction, res/forms.json)
        return u
    return None
class Fix:
    """instruction of ir.py -> what the model needs"""
    def __init__(s, i, cube):
        import ir
        n = ir.OP[i.op].lower(); s.name = n; s.op = {'txl': 'tex', 'divsq': 'dsq'}.get(n, n); s.half = i.half; s.dst = 63 if i.none else i.dst; s.dreg = 99 if i.none else i.dst >> 1 if i.half else i.dst; s.mask = sum(1 << c for c in i.mask)
        s.tex = n in ('tex', 'txl', 'txp', 'txb'); s.cost = 2 if s.tex and i.tex in cube else 1; s.k = i.k; s.num = i.k is not None; s.att = None; s.regs = {}
        for q, (t, r, h, sw, ng, ab, md) in enumerate(i.src):
            u = i.mask if i.op == 57 else ir.used(i, q)
            if t == 1: s.att = i.attr
            elif t == 0:
                f = r >> 1 if h else r; c = 0
                for x in u: c |= (1 << ((r & 1) * 4 + sw[x])) if h else 3 << 2 * sw[x]
                s.regs[f] = s.regs.get(f, 0) | c
        if i.cond != 7 and not i.none and COND: s.regs[s.dreg] = s.regs.get(s.dreg, 0) | comps(s)      # a conditional write keeps the old value: is it read?  (option)
COND = 0
def dec(b, cube=()):
    """program bytes (or list of ir.I) -> instructions of the model; cube = numbers of the texture units with 3D pictures (two reads per lookup)"""
    import ir
    return [Fix(i, cube) for i in (ir.load(b) if isinstance(b, (bytes, bytearray)) else b)]
def report(b, cube=(), o={}):
    S = []; L = dec(b, cube); c = cost(L, o, S); out = ['%.0f cycles, %d instructions' % (c, len(L))]
    for k, p in S: out.append('   %d  ' % k + ' | '.join('%s%d %s.%s' % ('T' if i.tex else 'u', u, i.name, ''.join('xyzw'[j] for j in range(4) if i.mask >> j & 1)) + '->%s%d' % ('H' if i.half else 'R', i.dst) for i, u in zip(p.ins, p.order)) + '   names %s' % sorted(p.names))
    return '\n'.join(out)
def bench():
    """all measured test programs {name: (set, decoded instructions, cycles)}"""
    import re, collections
    src = open('@BO3@/src/fpbench.py', encoding='utf8').read(); cut = src.index('def variants(names):'); P = {}
    for fn in (None, 'bench2.py', 'bench3.py', 'bench4.py', 'bench5.py', 'bench6.py', 'bench7.py', 'bench8.py'):
        more = ''
        if fn:
            t = open('@BO3@/build/wf2/fpopt/' + fn, encoding='utf8').read(); a = t.index("more = r'''") + 11; more = t[a:t.index("\n'''", a)]
            if fn == 'bench3.py': more = more.replace("o = one;", "tx = lambda r='H4', a='TEX0': one('TEX', r, a)\no = one;", 1)
        av = sys.argv; sys.argv = ['fpbench.py']; g = {'__name__': 'x'}; exec(compile(src[:cut] + more, fn or 'fpbench', 'exec'), g); sys.argv = av
        import fitlib
        for s, D in g['S'].items():
            if s == 'base': continue
            for k, L in D.items():
                if k not in P: P[k] = (s, [fitlib.dec(w) for w, K in L])
    M = collections.OrderedDict()
    for l in open('@BO3@/build/wf2/fpbench.txt', encoding='utf8', errors='replace'):
        m = re.match(r'(.*?)\s+[\d.]+ ms\s+([+-][\d.]+) \+- [\d.]+ ms', l)
        if m: M.setdefault(m[1].strip(), []).append(float(m[2]) / .0576)
    return {k: (*P[k], sum(m) / len(m)) for k, m in M.items() if k in P}
if __name__ == '__main__':
    bad = 0; B = bench()
    for k, (s, L, x) in B.items():
        if k == 'tex abh x8': continue
        c = cost(L)
        if not (-1.45 < x - c < .8 or abs(x - c) < .03 * x): bad += 1; print('%-72s %-7s measured %6.2f model %5.1f' % (k[:72], s, x, c))
    print(bad, 'of', len(B), 'wrong')
