"""cg.py: call graph of the finished program with EVERY branch target of a bl as a function start (reach.py missed functions that are not in Elf.starts). G[f] = direct targets (bl and jumps out of the function), I[f] = number of indirect calls"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); A = sys.argv[:]; sys.argv = ['x']; import callers as C, collections, bisect, numpy as np; sys.argv = A
W = C.w.astype(np.int64); base = C.E.B; n = len(W); op = W >> 26
idx = np.nonzero(op == 18)[0]; d = W[idx] & 0x3fffffc; d = np.where(d & 0x2000000, d - 0x4000000, d); tgt = base + idx * 4 + d; lk = W[idx] & 1
ST = sorted(set(C.E.starts) | {int(t) for t, l in zip(tgt, lk) if l and base <= t < base + 4 * n})
def fs(a): return ST[bisect.bisect_right(ST, a) - 1]
def fend(f): i = bisect.bisect_right(ST, f); return ST[i] if i < len(ST) else base + 4 * n
G = collections.defaultdict(set); I = collections.Counter(); IA = collections.defaultdict(list); SITES = collections.defaultdict(list)
for i, t, l in zip(idx.tolist(), tgt.tolist(), lk.tolist()):
    a = base + 4 * i; s = fs(a)
    if l or fs(t) != s: G[s].add(fs(t)); SITES[s].append((a, t))
for i in np.nonzero(((W & 0xffffffff) == 0x4e800421) | ((W & 0xffffffff) == 0x4e800420))[0].tolist():
    a = base + 4 * i; s = fs(a); I[s] += 1; IA[s].append(a)
FALL = []
# a function that simply runs into the next one (no end) is joined by an edge
for f, g in zip(ST, ST[1:]):
    w = int(W[(g - base) // 4 - 1]) if base < g < base + 4 * n else 0
    k = (g - base) // 4 - 1
    while k > 0 and int(W[k]) in (0, 0x60000000): k -= 1
    w = int(W[k]); o = w >> 26
    if not (w in (0x4e800020, 0x4e800420) or (o == 18 and not w & 1)) and C.E.B <= base + 4 * k >= f: FALL.append((f, g))
def reach(f, stop=()):
    P = {fs(f): None}; q = [fs(f)]
    while q:
        x = q.pop(0)
        for y in G.get(x, ()):
            if y not in P and y not in stop: P[y] = x; q.append(y)
    return P
def path(P, x):
    r = []
    while x is not None: r.append('%x' % x); x = P[x]
    return ' < '.join(r)
STOP = (0x5b0068, 0x246b28, 0x5afa54, 0x5ad748, 0x1bda44, 0x1a9cc4)
def users(lo, hi):
    U = collections.defaultdict(list); reg = {}
    for i in range(n):
        w = int(W[i]) & 0xffffffff; o = w >> 26; a = base + 4 * i; rd = (w >> 21) & 31; ra = (w >> 16) & 31; imm = ((w & 0xffff) ^ 0x8000) - 0x8000; v = None
        if o == 15 and not ra: reg[rd] = (imm << 16, a); continue
        if o == 15 and ra in reg and a - reg[ra][1] < 800: reg[rd] = (reg[ra][0] + (imm << 16), a); continue
        if (o in (12, 13, 14) or 32 <= o <= 55 or o in (58, 62)) and ra in reg and a - reg[ra][1] < 800: v = (reg[ra][0] + (imm if o < 56 else imm & ~3)) & 0xffffffff
        if o == 24 and rd in reg and a - reg[rd][1] < 800: v = (reg[rd][0] + (w & 0xffff)) & 0xffffffff
        if v is not None and lo <= v < hi: U[fs(a)].append((a, v, o))
        if o in (12, 13, 14):
            if v is not None: reg[rd] = (v, a)
            else: reg.pop(rd, None)
        elif o == 24 and v is not None: reg[ra] = (v, a)
        elif o in (32, 34, 40, 42, 58, 7, 8): reg.pop(rd, None)
        elif o in (24, 25, 21, 20, 30, 28): reg.pop(ra, None)
        elif o == 31: reg.pop(rd, None)
    return U
