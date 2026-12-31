"""How much shorter would the pixel programs be if everything that depends only on built-in numbers were worked out beforehand?
Estimate only (no program is written): constant folding, neutral operations, copies, dead code.  fpopt.py name [step ...]"""
import sys, struct, math, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from fpdis import OP, N as NS
TEXOPS = {'TEX', 'TXP', 'TXD', 'TXL', 'TXB'}; swp = lambda x: x >> 16 | (x & 0xffff) << 16; fl = lambda x: struct.unpack('>f', struct.pack('>I', swp(x)))[0]
class I: pass
def parse(b):
    o, P = 0, []
    while o + 16 <= len(b):
        w = [swp(x) for x in struct.unpack_from('>4I', b, o)]; o += 16; d, s = w[0], w[1:]; i = I(); i.op = OP[d >> 24 & 63]; i.br = s[1] >> 31; i.w = w; i.n = NS[d >> 24 & 63]; i.c = None
        i.dst, i.half, i.mask, i.sat, i.prec, i.cc, i.nod, i.scale, i.tex, i.attr = d >> 1 & 63, d >> 7 & 1, d >> 9 & 15, d >> 31, d >> 22 & 3, d >> 8 & 1, d >> 30 & 1, s[1] >> 28 & 7, d >> 17 & 15, d >> 13 & 15
        i.cond, i.cswz = s[0] >> 18 & 7, [s[0] >> 21 + 2 * k & 3 for k in range(4)]
        i.src = [{'t': v & 3, 'r': v >> 2 & 63, 'h': v >> 8 & 1, 's': [v >> 9 + 2 * k & 3 for k in range(4)], 'n': v >> 17 & 1, 'a': (v >> 29 if k == 0 else v >> 18) & 1} for k, v in enumerate(s)][:i.n]
        if any(q['t'] == 2 for q in i.src): i.c = [fl(x) for x in struct.unpack_from('>4I', b, o)]; o += 16
        P.append(i)
        if d & 1: break
    return P
def slots(r, h, c): return [(r >> 1, (r & 1) * 4 + c)] if h else [(r, 2 * c), (r, 2 * c + 1)]
def width(i):
    """components of the sources that count, per written component: None = own component only"""
    return {'DP3': 3, 'DP4': 4, 'DP2': 2, 'NRM': 3, 'DP2A': 2}.get(i.op)
SC = {0: 1, 1: 2, 2: 4, 3: 8, 5: .5, 6: .25, 7: .125}
def clampv(i, v):
    v *= SC.get(i.scale, 1)
    if i.sat: v = min(1., max(0., v))
    if i.prec == 2: v = max(-2., min(2., v))
    return v
def ev(op, a):
    try:
        if op in ('MOV',): return a[0]
        if op == 'MUL': return a[0] * a[1]
        if op == 'ADD': return a[0] + a[1]
        if op == 'MAD': return a[0] * a[1] + a[2]
        if op == 'MIN': return min(a[0], a[1])
        if op == 'MAX': return max(a[0], a[1])
        if op == 'SLT': return float(a[0] < a[1])
        if op == 'SGE': return float(a[0] >= a[1])
        if op == 'SLE': return float(a[0] <= a[1])
        if op == 'SGT': return float(a[0] > a[1])
        if op == 'SNE': return float(a[0] != a[1])
        if op == 'SEQ': return float(a[0] == a[1])
        if op == 'FRC': return a[0] - math.floor(a[0])
        if op == 'FLR': return float(math.floor(a[0]))
        if op == 'RCP': return 1 / a[0]
        if op == 'DIV': return a[0] / a[1]
        if op == 'DIVSQ': return a[0] / math.sqrt(abs(a[1])) if a[1] else (0. if not a[0] else None)
        if op == 'RSQ': return 1 / math.sqrt(abs(a[0]))
        if op == 'EX2': return 2. ** a[0]
        if op == 'LG2': return math.log2(abs(a[0]))
        if op == 'LRP': return a[0] * a[1] + (1 - a[0]) * a[2]
    except (ZeroDivisionError, ValueError, OverflowError): return None
def cc_true(cond, v): return {0: False, 1: v < 0, 2: v == 0, 3: v <= 0, 4: v > 0, 5: v != 0, 6: v >= 0, 7: True}[cond]
def fold(P, ct):
    """marks what can go; returns the number of instructions left"""
    if any(i.br for i in P): return None
    K = {}; CC = {}; out = []                             # K: slot -> known number (register component), CC: component -> number
    def get(i, q, c):
        k = q['s'][c]
        if q['t'] == 2: v = i.c[k]
        elif q['t'] == 0: s = slots(q['r'], q['h'], k); v = K.get(s[0]); v = v if v is not None and all(K.get(x) == v for x in s) else None
        else: v = None
        if v is None: return None
        v = abs(v) if q['a'] else v; return -v if q['n'] else v
    for i in P:
        i.live = []; i.kind = i.op
        if i.op in ('NOP', 'FENCT', 'FENCB'): out.append(i); continue
        comps = [c for c in range(4) if i.mask >> c & 1]; W = width(i); res = {}; keep = []
        condv = {c: (True if i.cond == 7 else False if i.cond == 0 else (cc_true(i.cond, CC[i.cswz[c]]) if i.cswz[c] in CC else None)) for c in comps}
        i.uses = set(); simple = {}
        for c in comps:
            if condv[c] is False: continue
            v = None
            if i.op in TEXOPS or i.op in ('KIL', 'DDX', 'DDY') or i.n == 0: v = None; use = [(q, k) for q in i.src for k in range(4)]
            elif W:
                A = [[get(i, q, k) for k in range(W)] for q in i.src]
                if i.op.startswith('DP') and i.op != 'DP2A':
                    if all(x is not None for a in A for x in a): v = sum(x * y for x, y in zip(*A))
                    elif all(x == 0 or y == 0 for x, y in zip(*A)): v = 0.
                use = [(q, k) for q in i.src for k in range(W)]
            else:
                a = [get(i, q, c) for q in i.src]; use = [(q, c) for q in i.src]
                if all(x is not None for x in a): v = ev(i.op, a)
                elif i.op == 'MUL':
                    if 0 in a: v = 0.
                    elif 1 in a and not i.scale: use = [(i.src[1 - a.index(1)], c)]; simple[c] = 'MOV'
                elif i.op == 'ADD' and 0 in a and not i.scale: use = [(i.src[1 - a.index(0)], c)]; simple[c] = 'MOV'
                elif i.op == 'MAD':
                    if a[0] == 0 or a[1] == 0: use = [(i.src[2], c)]; simple[c] = 'MOV'; v = a[2]
                    elif a[2] == 0: use = [(i.src[0], c), (i.src[1], c)]; simple[c] = 'MUL' if 1 not in a[:2] else 'MOV'; use = use if 1 not in a[:2] else [(i.src[1 - a[:2].index(1)], c)]
                    elif 1 in a[:2]: use = [(i.src[1 - a[:2].index(1)], c), (i.src[2], c)]; simple[c] = 'ADD'
                elif i.op == 'LRP' and a[0] in (0, 1): use = [(i.src[1 if a[0] else 2], c)]; simple[c] = 'MOV'; v = a[1 if a[0] else 2]
            if v is not None: v = clampv(i, v)
            if v is not None and condv[c] is True: res[c] = v; continue
            keep.append((c, condv[c], use))
        for c in comps:                                   # what is known afterwards
            if condv[c] is False: continue
            if not i.nod:
                for s in slots(i.dst, i.half, c): K.pop(s, None)
            if c in res:
                if not i.nod:
                    for s in slots(i.dst, i.half, c): K[s] = res[c]
                if i.cc: CC[c] = res[c]
            elif i.cc: CC.pop(c, None)
        i.keep = keep; i.res = res; i.simple = simple; i.condknown = condv; out.append(i)
    # dead code, from the end: colour in R0 / H0 (or R0 with 32 bit), depth in R1.z
    live = {(0, k) for k in (range(8) if ct & 0x40 else range(4))} | ({(1, 4), (1, 5)} if ct & 0xe else set()); lcc = set(); n = nt = 0
    for i in reversed(out):
        if i.op in ('NOP', 'FENCT', 'FENCB'): i.alive = i.op != 'NOP'; continue
        need = []
        for c, cv, use in i.keep:
            S = [] if i.nod else slots(i.dst, i.half, c)
            if any(s in live for s in S) or i.cc and c in lcc or i.op == 'KIL': need.append((c, cv, use))
        for c, cv, use in need:
            if cv is True and not i.nod: live -= set(slots(i.dst, i.half, c))
        for c in i.res:                                   # a known number: users take it directly
            if not i.nod: live -= set(slots(i.dst, i.half, c))
            lcc.discard(c)
        for c, cv, use in need:
            if i.cc and cv is True: lcc.discard(c)
        i.alive = bool(need)
        if need:
            n += 1; nt += i.op in TEXOPS
            for c, cv, use in need:
                if cv is None: lcc.add(i.cswz[c])
                for q, k in use:
                    if q['t'] == 0:
                        for s in slots(q['r'], q['h'], q['s'][k]):
                            if s not in i.__dict__.get('known', ()): live.add(s)
    mv = sum(1 for i in out if i.alive and i.op not in ('FENCT', 'FENCB') and i.simple and all(i.simple.get(c) == 'MOV' for c, _, _ in i.keep) and not i.sat and not i.prec)
    return n, nt, mv
if __name__ == '__main__':
    from fpstat import *
    m = Mem(sys.argv[1]); steps = [int(x) for x in sys.argv[2:]] or [14, 15, 16, 17, 18, 19, 20, 22, 31, 36]
    for s in steps:
        A = B = C = V = bad = 0; ex = []
        for s_, a, ct, nd, nv, b in fps(m, (s,)):
            if not b: continue
            P = parse(b); r = fold(P, ct); k = sum(i.op not in ('FENCT', 'FENCB', 'NOP') for i in P)
            if r is None: bad += 1; continue
            A += nd * k; B += nd * r[0]; C += nd * r[2]; V += nd; ex.append((k, r[0], r[2], nd, '%x' % a))
        if V: print('Schritt %d: %d Aufrufe, Befehle im Mittel vorher %.1f, nachher %.1f, davon noch reine Kopien %.1f, mit Spruengen %d' % (s, V, A / V, B / V, C / V, bad), sorted(ex, key=lambda x: x[1] - x[0])[:6])
