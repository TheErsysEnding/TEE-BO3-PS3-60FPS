"""cyc2.py: second cost model: the chip fills a pass strictly in program order by UNITS (unit 0, texture / normalisation, unit 1); registers read or written never end a pass, they only make it dearer.
Options o decide the doubtful rules; fit2.py compares them with all measurements."""
import sys; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/build/wf2/fpopt', '@BO3@/src']
RCPS = {'rcp', 'rsq', 'div', 'dsq', 'divsq'}; FUN = {'ex2', 'lg2', 'sin', 'cos'}; FRC = {'frc', 'flr'}; CMP = {'slt', 'sge', 'sle', 'sgt', 'sne', 'seq'}; MM = {'min', 'max'}
DEF = dict(mm0=1, cmp0=1, frc0=0, mad0=1, add0=1, fun0=0, rcp1=0, onenum=1, regs=1, wr=1, attx=1, mov0=1, dp0=1, scale0=1, sat0=1, txw=1, mode=0, three=0, bits=256, coi=0)
def lanes(i): return 7 if i.op == 'dp3' else 3 if i.op in ('dp2', 'dp2a') else 15 if i.op == 'dp4' else 8 if i.op in FUN else i.mask
def split(a, b): return (a & 8 == 0 and b == 8) or (b & 8 == 0 and a == 8) or (a & 12 == 0 and b & 3 == 0) or (b & 12 == 0 and a & 3 == 0)
def comps(i):
    w = 0
    for j in range(4):
        if i.mask >> j & 1: w |= (1 << ((i.dst & 1) * 4 + j)) if i.half else 3 << 2 * j
    return w
class P:
    __slots__ = 'u tex nrm att calc w names wr ins at'.split()
    def __init__(p): p.u = [[], []]; p.tex = None; p.nrm = None; p.att = None; p.calc = False; p.w = [{}, {}]; p.names = set(); p.wr = set(); p.ins = []; p.at = []
def units(i, o):
    """units the operation can run in"""
    if i.tex or i.op == 'nrm' or i.op in RCPS: return [0] if not (o['rcp1'] and i.op in ('rcp', 'rsq')) else [0, 1]
    if i.att is not None and i.op == 'mov': return [0]
    if i.op in FUN: return [1] if not o['fun0'] else [0, 1]
    if i.op in FRC: return [1] if not o['frc0'] else [0, 1]
    if i.op in MM and not o['mm0']: return [1]
    if i.op in CMP and not o['cmp0']: return [1]
    if i.op == 'mad' and not o['mad0']: return [1]
    if i.op == 'add' and not o['add0']: return [1]
    if i.op[:2] == 'dp' and not o['dp0']: return [1]
    if i.op == 'mov' and not o['mov0']: return [1]
    if getattr(i, 'scale', 0) and not o['scale0']: return [1]
    if getattr(i, 'sat', 0) and not o['sat0']: return [1]
    return [0, 1]
def place(p, i, o):
    lo = 1 if p.u[1] else 0; ln = lanes(i)
    for r, c in i.regs.items():
        if p.w[1].get(r, 0) & c: return None
        if p.w[0].get(r, 0) & c: lo = 1
    calc = i.att is not None and not i.tex and i.op not in ('mov', 'nrm')
    if i.att is not None and p.att is not None and p.att != i.att: return None
    if i.tex or i.op == 'nrm':
        if lo or p.tex or p.nrm or p.calc: return None
        if any(q.op in RCPS or lanes(q) & 3 or q.att is not None for q in p.u[0]): return None
        return 0 if i.tex or not p.u[0] else None
    if calc:                                                  # the interpolation takes unit 0, the operation unit 1
        return None if p.ins else 1
    if p.calc: return 1 if ln == 8 and i.att is None and len(p.u[1]) == 1 and lanes(p.u[1][0]) & 8 == 0 and 1 in units(i, o) else None
    for u in units(i, o):
        if u < lo: continue
        if u == 0:
            if p.nrm: continue
            if p.tex and (ln & 3 or i.op in RCPS or i.att is not None): continue
            if p.tex and not o['txw']: continue
        Q = p.u[u]
        if Q:
            q = Q[0]
            if o['coi'] and (len(q.regs) > 2 or len(i.regs) > 2): continue
            if len(Q) > 1 or not split(lanes(q), ln) or (q.op in RCPS and i.op in RCPS): continue
            if o['onenum'] and q.num and i.num: continue
            if any(p.w[u].get(r, 0) & c for r, c in i.regs.items()): continue
        return u
    return None
def pack(L, o):
    out = []; p = P()
    for i in L:
        if i.op == 'fenct':
            if p.ins: out.append(p)
            p = P(); continue
        if i.op in ('fencb', 'nop'): continue
        u = place(p, i, o)
        if u is None: out.append(p); p = P(); u = place(p, i, o); assert u is not None, i.op
        for r, c in i.regs.items():
            if c & ~p.w[0].get(r, 0): p.names.add(r)
        p.ins.append(i); p.at.append(u)
        if i.att is not None: p.att = i.att
        if i.tex: p.tex = i
        elif i.op == 'nrm': p.nrm = i
        else: p.u[u].append(i)
        if i.att is not None and not i.tex and i.op not in ('nrm', 'mov'): p.calc = True
        if i.dst != 63 and i.op != 'kil':
            d = p.w[u if not i.tex and i.op != 'nrm' else 0]; d[i.dreg] = d.get(i.dreg, 0) | comps(i); p.wr.add(i.dreg)
    if p.ins: out.append(p)
    return out
def price(p, o):
    n = len(p.names); w = len(p.wr); c = 1
    if o['mode'] == 0 and o['regs']: c = max(c, (n + 1) // 2)
    if o['mode'] == 1:                                         # bits read from the register file; an instruction with three different registers
        need = {}; got = {}
        for i, u in zip(p.ins, p.at):
            for r, k in i.regs.items():
                k &= ~got.get(r, 0) if u else 0xff; need[r] = need.get(r, 0) | k
            if u == 0 or i.tex or i.op == 'nrm': got[i.dreg] = got.get(i.dreg, 0) | comps(i)
        b = 16 * sum(bin(k).count('1') for k in need.values()); c = max(c, -(-b // o['bits']))
        t = sum(len(i.regs) > 2 for i in p.ins)
        if o['three'] == 1: c = max(c, 2 if t else 1)
        elif o['three'] == 2: c = max(c, t, 2 if t else 1)
    if o['wr']: c = max(c, (w + 1) // 2)
    return c + (getattr(p.tex, 'cost', 1) - 1 if p.tex else 0)
def cyc(L, o=DEF): return sum(price(p, o) for p in pack(L, o))
def show(L, o, T=None):
    n = 0; out = []
    for p in pack(L, o):
        s = []
        for i, u in zip(p.ins, p.at): s.append('%s%d %s' % ('T' if i.tex else 'u', u, T[L.index(i)] if T else i.op)); n += 1
        out.append('  %d  %-150s r%s w%s' % (price(p, o), ' | '.join(s), sorted(p.names), sorted(p.wr)))
    return '\n'.join(out)
