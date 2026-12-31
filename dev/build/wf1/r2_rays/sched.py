"""sched.py: small list scheduler and register allocator for straight VMX code (one loop body or a block).
ops: strings 'vmaddfp %d,%a,%c,%b': %name = virtual vector registers (written once), v7 / r8 = real registers (their order in the text is kept).
schedule(ops, regs=[free vector registers]) -> (list of lines with real registers, cycles)"""
import re
LAT = {'vmaddfp': 12, 'vnmsubfp': 12, 'vaddfp': 12, 'vsubfp': 12, 'vrsqrtefp': 14, 'vrefp': 14, 'vmaxfp': 6, 'vminfp': 6, 'vcmpgtfp': 6, 'vcmpgefp': 6, 'vand': 4, 'vandc': 4, 'vor': 4, 'vxor': 4, 'vsel': 4, 'vmrghw': 4, 'vmrglw': 4, 'vperm': 4, 'vsldoi': 4, 'vspltw': 4, 'vspltisw': 4, 'vslw': 4, 'vcfsx': 12, 'lvx': 4, 'lvlx': 4, 'lvrx': 4, 'stvx': 1, 'lhz': 4, 'lwz': 4, 'addi': 2}
MEM = ('lvx', 'stvx', 'lvlx', 'lvrx', 'vmrghw', 'vmrglw', 'vperm', 'vsldoi', 'vspltw', 'vspltisw', 'lhz', 'lwz')
REAL = re.compile(r'\b[vr]\d+\b')
class Op:
    def __init__(s, t, i):
        s.t = t.strip(); s.i = i; s.m = s.t.split()[0]; a = s.t[len(s.m):].strip(); st = s.m.startswith('st') or s.m in ('dcbt', 'vcmpequw.'); f = a.split(',')
        x = re.findall(r'%\w+|\b[vr]\d+\b', a); d = re.findall(r'%\w+|\b[vr]\d+\b', f[0]); s.w = [] if st else d[:1]; s.r = x if st else x[len(d):]; s.lat = LAT[s.m]
def schedule(ops, regs, verbose=0, name=''):
    O = [Op(t, i) for i, t in enumerate(ops)]; W = {}; use = {}; dep = {o: {} for o in O}                   # dep[o][p] = earliest distance
    for o in O:
        for x in o.w:
            if x[0] == '%': assert x not in W, 'written twice ' + x; W[x] = o
    for o in O:
        for x in o.r:
            if x[0] == '%': assert x in W, 'nobody writes %s in %s' % (x, o.t); dep[o][W[x]] = W[x].lat; use.setdefault(x, []).append(o)
        for p in O[:o.i]:
            for x in o.r:
                if x[0] != '%' and x in p.w: dep[o][p] = max(dep[o].get(p, 0), p.lat)
            for x in o.w:
                if x[0] != '%' and (x in p.r or x in p.w): dep[o][p] = max(dep[o].get(p, 0), 1)
    succ = {o: [] for o in O}; prio = {}
    for o in O:
        for p, l in dep[o].items(): succ[p].append((o, l))
    for o in reversed(O): prio[o] = max([o.lat] + [l + prio[q] for q, l in succ[o]])
    best = None
    for lim in range(len(regs), 3, -1):
        done = {}; seq = []; t = 0; live = set(); rest = list(O); nuse = {x: len(set(v)) for x, v in use.items()}; stuck = False
        def grow(o): return len([x for x in o.w if x[0] == '%']) - len([x for x in set(o.r) if x[0] == '%' and nuse[x] == 1])
        def take(o):
            live.update(x for x in o.w if x[0] == '%')
            for x in set(o.r):
                if x[0] == '%':
                    nuse[x] -= 1
                    if not nuse[x]: live.discard(x)
            done[o] = t; seq.append((o, t)); rest.remove(o)
        while rest:
            ready = [o for o in rest if all(p in done for p in dep[o])]; can = [o for o in ready if all(done[p] + l <= t for p, l in dep[o].items())]; units = set()
            for o in sorted(can, key=lambda o: (-prio[o], o.i)):
                u = 'm' if o.m in MEM else 'i' if o.m == 'addi' else 'f'
                if u in units or len(units) == 2 or grow(o) > 0 and len(live) + grow(o) > lim: continue
                units.add(u); take(o)
            if not units and not any(done[p] + l > t for o in ready for p, l in dep[o].items()):
                o = sorted(ready, key=lambda o: (grow(o), -prio[o]))[0]
                if len(live) + max(grow(o), 0) > len(regs): stuck = True; break
                take(o)
            t += 1
        if stuck: continue
        free = list(regs); R = {}; out = []; cnt = {x: len(set(v)) for x, v in use.items()}; ok = True
        for o, c in seq:
            rd = [x for x in dict.fromkeys(o.r) if x[0] == '%']; names = {x: R[x] for x in rd}
            for x in rd:
                cnt[x] -= 1
                if not cnt[x]: free.append(R[x])
            for x in o.w:
                if x[0] == '%':
                    if not free: ok = False; break
                    R[x] = free.pop(0); names[x] = R[x]
                    if x not in use: free.append(R[x])
            if not ok: break
            out.append(re.sub(r'%\w+', lambda q: names[q.group(0)], o.t))
        if ok and (best is None or t < best[1]): best = (out, t, lim)
        if ok and best[2] - lim > 4: break
    assert best, 'does not fit'
    if verbose: print('  %s: %d instructions, %d cycles, at most %d of %d registers' % (name, len(O), best[1], best[2], len(regs)))
    return best[0], best[1]
def num(l): return ' ' + re.sub(r'\b[vr](\d+)\b', r'\1', l)
