"""cap.py: stops a whole picture at the n-th entry of a function and makes that state the start state: R = at(m, who, fn, nth) (returns to fffffff0); tree(m, p, fn): calls below fn with inclusive cost"""
import sys, json; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from rig import *
def own(m, elf=None):
    """names of the own parts"""
    J = json.load(open((elf or NEWELF)[:-4] + '.parts.json')); EN = {}
    if J.get('config'):
        for k, v in json.load(open(J['config']))['parts'].items(): EN[k] = {str(x[2]).split()[-1] for x in v.get('places', []) if len(x) > 2}
    d = {}
    for k, q in J['parts'].items():
        if 'at' not in q: continue
        at = int(q['at'], 16); d[k] = at
        for n, v in (q.get('sym') or {}).items():
            v = int(v, 16)
            if at <= v < at + q['size'] and not n.startswith('.L') and (n.startswith('.') or n in EN.get(k, ())): d[k + ':' + n.lstrip('.')] = v
    m.symbols(d, True); m._st = None
def at(m, who, fn, nth=1):
    """runs the picture to the nth entry of fn"""
    cnt = 0; m.hook(fn, stop=True); r = run(m, who)
    while True:
        if r.stop not in ('hook', 'addr') or r.regs.pc != fn: raise SystemExit('not reached (%d): ' % cnt + m.where(r)[:200])
        cnt += 1
        if cnt == nth: break
        r = m.go(r.regs.copy(), 10 ** 8, False, over=1)
    m.unhook(fn); m.keep(); m.ext(); R = r.regs.copy(); m.lr0 = R.lr; R.lr = 0xfffffff0; return R
def tree(m, p, fn, least=0.01, depth=12, ms=3192e3):
    """callees with inclusive ms (summed over all callers of the function: a function called from several places shows the edge's own numbers)"""
    fs = m.fstarts(); E = {}
    for (q, f), (c, i, y) in p.edges.items(): E.setdefault(m.fn(q) if q else 0, {}).setdefault(f, [0, 0, 0.0]); e = E[m.fn(q) if q else 0][f]; e[0] += c; e[1] += i; e[2] += y
    own_ = {x[0]: x for x in p.functions()}
    def show(f, d, seen, scale):
        for g, (c, i, y) in sorted(E.get(f, {}).items(), key=lambda x: -x[1][2]):
            if y * scale / ms < least or d > depth: continue
            tot = p.fns.get(g, (1, 1, 1.0)); k = y / max(tot[2], 1e-9) * scale if g not in seen else 0
            o = own_.get(g); print('%s%.3f ms %8d instr %5d calls  self %.3f  %s' % ('  ' * d, y * scale / ms, i * scale, c * scale, (o[2] if o else 0) * k / ms, m.name(g)))
            if g not in seen: show(g, d + 1, seen | {g}, k)
    show(fn, 0, {fn}, 1.0)
