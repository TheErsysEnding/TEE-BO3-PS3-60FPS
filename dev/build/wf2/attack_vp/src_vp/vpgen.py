"""Generator: wanted outputs -> instructions. Written the way the C version works (small tables, no clever containers)."""
import sys, re; sys.path.insert(0, '@BO3@/build/wf2/attack_vp/src_vp')
from vpx import *; import vprec as recipes
SC = ('RCP', 'RSQ', 'EX2', 'LG2', 'SIN', 'COS')
class F:                                                       # which instruction forms may be used
    def __init__(s, dual=0, ex2=0, pair=0, smov=0, s2o=0): s.dual, s.ex2, s.pair, s.smov, s.s2o = dual, ex2, pair, smov, s2o
SAFE = F(); FULL = F(dual=1, ex2=1, pair=1)
PAIRV = ('MUL', 'DP3', 'DP4', 'MAX', 'MOV', 'FRC', 'FLR')      # vector operations the game's own programs run together with a scalar one
class Op: __slots__ = ('ins', 'dv', 'dm', 'sv', 'tie', 'n', 'out', 'cc', 'order')
def comps(q, i, k):
    """components of the register behind operand k that the instruction really reads (as bits)"""
    if k == 2 and i.so and not i.vo: return 1 << q.sw[0]
    op = i.vo; n = {'DP3': 3, 'DPH': 3, 'DP4': 4}.get(op)
    if n: r = range(4) if op == 'DPH' and k == 1 else range(n)
    elif op == 'SSG' or 1: r = [c for c in range(4) if i.vm >> c & 1]
    m = 0
    for c in r: m |= 1 << q.sw[c]
    return m
def parse_ops(variant, text=recipes.OPS):
    L = []
    for l in text.strip().split('\n'):
        if l[0] != '*' and l[0] != variant: continue
        d, r = l[1:].split(None, 1); m = re.match(r'(\w+)(?:\.(\w+))?$', d); op = r.split()[0]; body = r[len(op):]
        names = []                                              # named values become temporary registers R0.. in the order of 'names'
        def rep(x):
            n = x[0]
            if re.fullmatch(r'c\d+', n): return 'c[%s]' % n[1:]
            if n not in names: names.append(n)
            return 'R%d' % names.index(n)
        body = re.sub(r'(?<![\w.])(?!v\.)(?!(?:EQ|NE|LT|GE|GT|LE)\.)[A-Za-z]\w*', rep, body)
        t = '%s R63%s,%s' % (op, '.' + m[2] if m[2] else '', body) if m[1] != 'CC' else '%s CC.%s,%s' % (op, m[2], body)
        i = assemble(t.replace('R63', 'R62')); o = Op(); o.ins = i; o.dv = m[1]; o.dm = i.sm if i.so else i.vm; o.sv = []; o.tie = 0; o.out = None; o.cc = m[1] == 'CC'
        for k in range(3):
            q = i.src[k]
            if q is not None and q.t == 'R': o.sv.append((k, names[q.r], comps(q, i, k)))
        o.tie = i.test; L.append(o); o.n = len(L) - 1
    return L
def generate(variant, outs, fl=SAFE, text=recipes.OPS, pre=(), fixed=None, stat=None):
    """outs = {output register name: 'value.comps' | 'v.input.comps' | 'cNNN'}; pre = instructions in front (as text, registers fixed), fixed = {value name: register} already there"""
    L = parse_ops(variant, text); fixed = dict(fixed or {}); need = {}                           # value -> component bits still to be calculated
    # 1. outputs: MOV operations at the end of the list; copies out of one operation are done by that operation itself where allowed
    O = []
    for reg, w in outs.items():
        w = w if isinstance(w, (list, tuple)) else [w]
        for x in w:
            m = re.fullmatch(r'(.+?)(?:\.([xyzw]+))?(?:>([xyzw]+))?', x) if not x.startswith('v.') else re.fullmatch(r'(v\.\w+?)(?:\.([xyzw]+))?(?:>([xyzw]+))?', x)
            O.append((reg, m[1], m[2], m[3]))
    users = {}
    moves = []
    for reg, val, sw, dm in O:
        if val in [o.dv for o in L]:
            sm = mask(sw or ''); moves.append((reg, val, sm, sw, dm))
            need[val] = need.get(val, 0) | sm
        else: moves.append((reg, val, None, sw, dm))
    # 2. which operations are needed (from the end to the start); conditional writes keep the older write alive
    use = [False] * len(L); wide = {}
    for o in reversed(L):
        b = need.get(o.dv, 0) & o.dm
        if o.cc: b = need.get('CC', 0) & o.dm
        if not b: continue
        use[o.n] = True
        if not o.cc or True:
            keep = b
            i = o.ins
            if i.so: i.sm = keep
            else: i.vm = keep
            o.dm = keep; o.sv = [(k, n, comps(i.src[k], i, k)) for k, n, c in o.sv]
        if not o.tie: need[o.dv] &= ~b
        else: need['CC'] = need.get('CC', 0) | 1 << i.csw[0]
        for k, n, c in o.sv:
            if n not in fixed: need[n] = need.get(n, 0) | c
    left = {k: v for k, v in need.items() if v}; assert not left, ('values without a source', left)
    ops = [o for o in L if use[o.n]]
    # 3. outputs into the operation itself: if nobody else reads the value (or the form 'output and register together' is allowed)
    readers = {}
    for o in ops:
        for k, n, c in o.sv: readers[n] = readers.get(n, 0) | c
    for reg, val, sm, sw, dm in moves:
        if sm is not None and not dm:
            d = [o for o in ops if o.dv == val and o.dm & sm]
            if len(d) == 1 and d[0].dm & sm == sm and d[0].out is None and not d[0].ins.so and not d[0].tie and (readers.get(val, 0) & d[0].dm == 0 and d[0].dm == sm or fl.dual) and not any(o.tie and o.dv == val for o in ops):
                d[0].out = reg; d[0].dv = None if readers.get(val, 0) & d[0].dm == 0 and sum(1 for q in moves if q[1] == val) == 1 else d[0].dv; continue
            if readers.get(val, 0) == 0 and sum(1 for q in moves if q[1] == val) == 1 and len(d) > 1 and all(o.out is None and not o.tie for o in d) and not any(o.ins.so for o in d) and all(o.dm & ~sm == 0 for o in d):
                for o in d: o.out = reg; o.dv = None                                             # several operations write parts of one output directly
                continue
        o = Op(); s = val if val.startswith('v.') else 'c[%s]' % val[1:] if re.fullmatch(r'c\d+', val) else 'R0'
        comp = sw or 'xyzw'; dst = dm or (sw if sw and len(set(sw)) == len(sw) and sorted(sw, key='xyzw'.index) == list(sw) and not dm else 'xyzw')
        full = ['x'] * 4
        for a, b in zip(dst, comp): full['xyzw'.index(a)] = b
        o.ins = assemble('MOV %s%s, %s.%s' % (reg, '.' + dst if dst != 'xyzw' else '', s, ''.join(full))); o.dv = None; o.dm = o.ins.vm; o.sv = [(0, val, comps(o.ins.src[0], o.ins, 0))] if s == 'R0' else []; o.tie = 0; o.out = reg; o.cc = 0; ops.append(o)
    # 4. order: critical path first
    n = len(ops); deps = [set() for _ in ops]
    for a in range(n):
        for b in range(a):
            x, y = ops[a], ops[b]
            if y.dv and any(nm == y.dv and c & y.dm for k, nm, c in x.sv): deps[a].add(b)               # reads what b writes
            if x.dv and x.dv == y.dv and x.tie and x.dm & y.dm: deps[a].add(b)                           # conditional write after the first write
            if x.tie and y.cc: deps[a].add(b)
            if x.dv and any(nm == x.dv and c & x.dm for k, nm, c in y.sv) : deps[a].add(b)               # may not overwrite before b has read it (only with ties)
    # a reader must wait for the last write of its component
    for a in range(n):
        for b in range(a + 1, n): pass
    prio = [0] * n
    for a in range(n - 1, -1, -1):
        prio[a] += 1
        for b in deps[a]: prio[b] = max(prio[b], prio[a])
    # scalar operations late in a chain need partners: loose MOVs get the lowest rank
    done = [None] * n; out = []; t = 0; left = n; live = {}; free = [r for r in range(32) if r not in fixed.values()]; regs = dict(fixed); last = {}
    def pairable(v, s):
        i, j = v.ins, s.ins
        if i.vo in ('ADD', 'MAD') or i.test or j.test or i.sat or j.sat: return False
        if j.so == 'EX2' and not fl.ex2: return False
        if i.vo not in PAIRV and not fl.pair: return False
        cs = {q.r for q in i.src if q and q.t == 'c'} | {q.r for q in j.src if q and q.t == 'c'}; vs = {q.r for q in i.src if q and q.t == 'v'} | {q.r for q in j.src if q and q.t == 'v'}
        if len(cs) > 1 or len(vs) > 1: return False
        if v.dv and v.dv == s.dv: return False                 # both units into one register: never seen in the game's programs
        if v.dv and any(nm == v.dv for k, nm, c in s.sv) or s.dv and any(nm == s.dv for k, nm, c in v.sv): return False
        return True
    ready = lambda a: done[a] is None and all(done[b] is not None and done[b] < t for b in deps[a])
    seq = []
    while left:
        V = sorted([a for a in range(n) if ops[a].ins.vo and ready(a)], key=lambda a: (-prio[a], a)); S = sorted([a for a in range(n) if ops[a].ins.so and ready(a)], key=lambda a: (-prio[a], a)); v = s = None
        if S:
            for a in S:
                c = [b for b in V if pairable(ops[b], ops[a])]
                if c: s = a; v = c[0]; break
        if v is None and V:
            # keep hosts (pairable vector operations of low rank) for scalar operations that are still to come
            coming = sum(1 for a in range(n) if ops[a].ins.so and done[a] is None); hosts = [b for b in V if ops[b].ins.vo in PAIRV and not deps[b] and ops[b].dv is None]
            c = [b for b in V if not (b in hosts and len(hosts) <= coming)] or ([] if S else V); v = c[0] if c else None
        if v is None and s is None:
            if S: s = S[0]
            else: v = V[0]
        for a in (v, s):
            if a is not None: done[a] = t; left -= 1
        seq.append((v, s)); t += 1
    # 5. registers
    lastuse = {}; first = {}
    for t, (v, s) in enumerate(seq):
        for a in (v, s):
            if a is None: continue
            for k, nm, c in ops[a].sv: lastuse[nm] = t
            if ops[a].dv and not ops[a].cc: first.setdefault(ops[a].dv, t); lastuse.setdefault(ops[a].dv, t); lastuse[ops[a].dv] = max(lastuse[ops[a].dv], t)
    code = []; maxreg = 0
    for t, (v, s) in enumerate(seq):
        for a in (v, s):
            if a is not None and ops[a].dv and not ops[a].cc and ops[a].dv not in regs: regs[ops[a].dv] = free.pop(0); maxreg = max(maxreg, regs[ops[a].dv])
        i = Ins()
        for a in (v, s):
            if a is None: continue
            o = ops[a]; j = o.ins.copy(); scalar = bool(j.so)
            for k, nm, c in o.sv: j.src[k].r = regs[nm]
            for k in range(3):
                if j.src[k] is not None: i.src[k] = j.src[k]
            if scalar: i.so = j.so; i.sm = j.sm; i.sd = regs[o.dv] if o.dv else None; i.sat |= j.sat
            else: i.vo = j.vo; i.vm = j.vm; i.vd = regs[o.dv] if o.dv and not o.cc else None; i.ccw = j.ccw; i.sat |= j.sat
            if o.out: i.out = OUT.index(o.out); i.vout = 0 if scalar else 1
            if j.test: i.test = 1; i.cond = j.cond; i.csw = j.csw
        code.append(i)
        for nm, u in list(lastuse.items()):
            if u == t and nm in regs and nm not in fixed: free.append(regs[nm]); free.sort()
    if stat is not None: stat.update(n=len(code), v=sum(1 for v, s in seq if v is not None), s=sum(1 for v, s in seq if s is not None), pair=sum(1 for v, s in seq if v is not None and s is not None), regs=maxreg + 1)
    return code
BONES = ['MUL R3, v.t7, c[467].x', 'ARL A0, R3'] + ['%s R%d, v.t6.%s, c[%d+A0.%s]%s' % ('MUL' if y == 'x' else 'MAD', reg, y, row, y, '' if y == 'x' else ', R%d' % reg) for y in 'xyzw' for row, reg in ((0, 0), (1, 1), (2, 2))]
ROWS = {'bone0': 0, 'bone1': 1, 'bone2': 2}
def texway(back):
    """the other way (branch bit 1 not set): bone rows from the texture, turned with the object matrix, then back to instruction 'back'"""
    T = ['ADD R3, R3, c[467].y', 'MOV R4.w, c[466].y']
    for y in 'xyzw':
        T += ['MAD R4.xyz, R3.%s, c[466].x, c[466].yxzz' % y] + ['TXL R%d, R4.%sw' % (5 + j, 'xyz'[j] * 3) for j in range(3)]
        T += ['%s R%d, v.t6.%s, R%d%s' % ('MUL' if y == 'x' else 'MAD', 8 + j, y, 5 + j, '' if y == 'x' else ', R%d' % (8 + j)) for j in range(3)]
    for j in range(3): T += ['MUL R%d, R8, c[376].%s' % (j, 'xyz'[j]), 'MAD R%d, R9, c[377].%s, R%d' % (j, 'xyz'[j], j), 'MAD R%d, R10, c[378].%s, R%d%s' % (j, 'xyz'[j], j, ' ; BRI -> %d' % back if j == 9 else '')]
    return T + ['BRI -> %d' % back]
def figure(tail, both=1):
    """complete figure program: bones out of the constants, the calculated part, and (both) the way over the texture behind the end"""
    c = [assemble(t) for t in BONES] + [i.copy() for i in tail]; finish(c)
    if both:
        n = len(c); c[0] = assemble(BONES[0] + ' ; BRB -> %d bit1=0' % n); t = [assemble(x) for x in texway(len(BONES))]
        for i in t: i.end = 0
        c += t
    return c
def finish(code):
    for i in code: i.end = 0
    code[-1].end = 1; return code
def block(code, inmask, lit, timeout=0x20ffff):
    """command list of a program in main memory, as the game's own blocks: load, start, instructions in groups of 8, input mask, registers, constants, return"""
    W = [0x00081e9c, 0, 0]; w = [encode(i) for i in code]
    for k in range(0, len(w), 8): g = w[k:k + 8]; W.append(len(g) * 4 << 18 | 0xb80); W += [x for q in g for x in q]
    W += [0x00041ff0, inmask, 0x00041ef8, timeout]; ks = sorted(lit)
    if ks: W += [(4 * len(ks) + 1) << 18 | 0x1efc, ks[0]] + [u32(float(x)) for k in ks for x in lit[k]]
    W = W
    return W + [0x20000]
def inputs(code):
    m = 0
    for i in code:
        for q in i.src:
            if q is not None and q.t == 'v': m |= 1 << q.r
    return m
if __name__ == '__main__':
    base = {'HPOS': 'H', 'COL0': 'v.col0', 'TEX0': 'v.t0.xy', 'TEX1': 'N.xyz', 'TEX2': 'B.xyz', 'TEX3': 'T.xyz', 'TEX5': 'P.xyz', 'COL1': 'F', 'TEX6': 'A.xyz', 'TEX7': 'c380'}
    for nm, var, extra in (('figure 33138830', 'K', {}), ('figure 33139d30', 'K', {'TEX4': 'M'}), ('model 304e7d40', 'S', {}), ('model 304e89a0', 'S', {'TEX4': 'M'})):
        for fn, fl in (('safe', SAFE), ('full', FULL)):
            st = {}; c = generate(var, dict(base, **extra), fl, fixed=ROWS if var == 'K' else None, stat=st); print(nm, fn, st, 'with bones %d' % (len(c) + (14 if var == 'K' else 0)))
            if len(sys.argv) > 1: print('\n'.join('%3d %s' % (k, text(i)) for k, i in enumerate(c)))
