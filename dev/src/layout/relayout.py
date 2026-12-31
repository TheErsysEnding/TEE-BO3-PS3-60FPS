"""Copies chosen ranges of the program densely into the room of the moved SPE programs (see build/wf1/BRIEF.md for the idea and the formats).
relayout.py in.elf out.elf plan.json [map.json] [noopd] [notramp]      without a name the map lies next to in.elf (in.map.json)
The original code stays complete. Every possible entry of copied code (branch targets, function entries, starts of ranges) becomes a jump to the copy, function descriptors point to the copy.
A copied instruction keeps its word; only the distance of branches changes. Branches to code that was not copied go back to the original place."""
import sys, struct, json, bisect; sys.path.insert(0, '@BO3@/src/layout')
import numpy as np
from seg import off, b as jump
from move import move, LO, HI
TEXT = (0x10200, 0xa39a34); OPD = (0xdd40d0, 0xdd40d0 + 0x15d90); TRAP = 0x7fe00008; CHUNK = 26 * 1024
s26 = lambda w: ((w & 0x3fffffc) ^ 0x2000000) - 0x2000000
s16 = lambda w: ((w & 0xfffc) ^ 0x8000) - 0x8000
def falls(w):
    """can the program run on behind this instruction (a call returns there)?"""
    op = w >> 26
    if op == 18: return bool(w & 1)
    if op == 16 or op == 19 and (w >> 1 & 0x3ff) in (16, 528): return bool(w & 1) or (w >> 21 & 20) != 20
    return True
def invert(w):
    """the same conditional branch with the opposite condition, None if there is no such form"""
    bo = w >> 21 & 31
    if bo & 20 == 4: n = bo ^ 8; h = bo >> 1 & 1                      # condition only: 001at / 011at
    elif bo & 20 == 16: n = bo ^ 2; h = bo >> 3 & 1                     # counter only: 1a00t / 1a01t
    else: return None
    if h: n ^= 1                                                       # a = 1: the hint says the opposite now
    return w & ~(31 << 21) | n << 21
def leaders(W, B, extra=()):
    """targets of every direct branch in the text and in our own code"""
    a = np.arange(len(W), dtype=np.int64) * 4 + B; op = W >> 26; x = W.astype(np.int64)
    t18 = a + (((x & 0x3fffffc) ^ 0x2000000) - 0x2000000); t16 = a + (((x & 0xfffc) ^ 0x8000) - 0x8000)
    return np.unique(np.concatenate([t18[(op == 18) & (x & 2 == 0)], t16[(op == 16) & (x & 2 == 0)], np.array(list(extra), dtype=np.int64)]))
def relayout(f, plan, opd=True, tramp=True, tables=()):
    f, lo, hi = move(f); f = bytearray(f); B = 0x10000; n = (0xdd0000 - B) // 4; W = np.frombuffer(bytes(f[:4 * n]), '>u4').astype(np.uint32); w = lambda a: int(W[(a - B) >> 2])
    R = [(int(a, 16), int(e, 16)) for a, e in plan['ranges']]; R = [r for r in R if r[1] > r[0]]; ins = {}
    for a, ws, *why in plan.get('insert', []):
        ws = [int(x, 16) for x in ws]; assert all(x >> 26 == 31 and (x >> 1 & 0x3ff) in (278, 246) for x in ws), 'only dcbt/dcbtst may be inserted'; ins.setdefault(int(a, 16), []).extend(ws)
    S = sorted(R); assert all(x[1] <= y[0] for x, y in zip(S, S[1:])), 'ranges overlap'; assert all(TEXT[0] <= a < e <= TEXT[1] and not (a | e) & 3 for a, e in S), 'range outside the code'
    st = [a for a, e in S]
    def inside(a): i = bisect.bisect_right(st, a) - 1; return i >= 0 and S[i][0] <= a < S[i][1]
    def target(a):
        x = w(a); op = x >> 26
        return a + (s26(x) if op == 18 else s16(x)) if op in (16, 18) else None
    # 1. what is written for every range: (old address, word or None for a dropped branch), glue behind it
    out = []; 
    for i, (a, e) in enumerate(R):
        nx = R[i + 1][0] if i + 1 < len(R) else None; last = e - 4; x = w(last); op = x >> 26; end = None; drop = False; inv = False
        assert not (op in (16, 18) and x & 2), 'absolute branch'
        if op == 18 and not x & 1 and target(last) == nx: drop = True
        elif falls(x) and nx != e:
            if op == 16 and not x & 1 and target(last) == nx and invert(x) is not None: inv = True
            else: end = e
        out.append([a, e, drop, inv, end])
    # 2. chunks: a pool of far jumps follows each chunk, always behind an instruction that does not run on
    size = lambda r: (r[1] - r[0]) // 4 - r[2] + (r[4] is not None) + sum(len(ins.get(x, ())) for x in range(r[0], r[1], 4) if x in ins)
    stops = lambda i: out[i][2] is False and out[i][3] is False and (out[i][4] is not None or not falls(w(out[i][1] - 4)))      # nothing runs from range i into range i + 1
    ch = []; cur = []; k = 0
    for i, r in enumerate(out):
        cur.append(i); k += size(r)
        if 4 * k >= CHUNK and stops(i): ch.append(cur); cur = []; k = 0
    if cur: ch.append(cur)
    cid = {}
    for c, L in enumerate(ch):
        for i in L: cid[i] = c
    ri = {a: i for i, (a, e) in enumerate(R)}; order = [ri[a] for a in st]
    def chunk(a): i = bisect.bisect_right(st, a) - 1; return cid[order[i]]
    # 3. addresses
    new = {}; pos = lo; pools = []; plus = {}
    for c, L in enumerate(ch):
        need = []; seen = set()
        for i in L:
            a, e, drop, inv, end = out[i]
            for x in range(a, e, 4):
                if x in ins: plus[x] = pos; pos += 4 * len(ins[x])
                new[x] = pos
                if drop and x == e - 4: continue                       # stands for the first instruction of the next range
                if w(x) >> 26 == 16:
                    t = e if inv and x == e - 4 else target(x)
                    if (not inside(t) or chunk(t) != c) and t not in seen: seen.add(t); need.append(t)
                pos += 4
            if end is not None: pos += 4
        pools.append((pos, need)); pos += 4 * len(need)
    assert pos <= hi, 'room too small: %d KB needed, %d KB there' % ((pos - lo) >> 10, (hi - lo) >> 10)
    entry = lambda a: plus.get(a, new[a])                              # jumps to an instruction with hints in front of it run through the hints
    eq = lambda a: entry(a) if a in new else a
    # 4. write
    o = off(f, lo); put = lambda a, v: struct.pack_into('>I', f, o + a - lo, v); M = []; G = []; I = []
    for c, L in enumerate(ch):
        base, need = pools[c]; P = {t: base + 4 * k for k, t in enumerate(need)}
        for t in need: put(P[t], jump(P[t], eq(t))); G.append(['%x' % P[t], 'pool'])
        def cond(x, at, word, t):
            d = (P[t] if t in P else entry(t)) - at; assert -0x8000 <= d < 0x8000, 'conditional branch too far'; put(at, word & ~0xfffc | d & 0xfffc)
        for i in L:
            a, e, drop, inv, end = out[i]
            for x in range(a, e, 4):
                if x in ins:
                    for k, v in enumerate(ins[x]): put(plus[x] + 4 * k, v); I.append('%x' % (plus[x] + 4 * k))
                at = new[x]; v = w(x); op = v >> 26
                if x == e - 4 and drop: continue
                if op == 18: put(at, jump(at, eq(target(x)), v & 1))
                elif op == 16: cond(x, at, invert(v), e) if inv and x == e - 4 else cond(x, at, v, target(x))
                else: put(at, v)
                if M and M[-1][1] == at and M[-1][2] + at - M[-1][0] == x: M[-1][1] = at + 4
                else: M.append([at, at + 4, x])
            if end is not None: at = new[e - 4] + 4; put(at, jump(at, eq(end))); G.append(['%x' % at, 'b'])
    # 5. the ways in
    OC = {}; OD = {}; lead = leaders(W, B, list(tables) + st + [struct.unpack_from('>I', f, off(f, d))[0] for d in range(OPD[0], OPD[1], 8)])
    if tramp:
        for a in lead.tolist():
            if a in new and entry(a) != a: v = jump(a, entry(a)); OC['%x' % a] = ['%08x' % w(a), '%08x' % v]; struct.pack_into('>I', f, off(f, a), v)
    if opd:
        for d in range(OPD[0], OPD[1], 8):
            v = struct.unpack_from('>I', f, off(f, d))[0]
            if v in new: OD['%x' % d] = ['%08x' % v, '%08x' % entry(v)]; struct.pack_into('>I', f, off(f, d), entry(v))
    J = dict(room=['%x' % lo, '%x' % hi], used='%x' % pos, map=[['%x' % x for x in m] for m in M], glue=G, insert=I, old_changed=OC, opd=OD)
    info = dict(kb=(pos - lo) / 1024, instr=len(new), jumps=len([1 for g in G if g[1] == 'b']), pool=len([1 for g in G if g[1] == 'pool']), chunks=len(ch), inverted=sum(1 for r in out if r[3]), dropped=sum(1 for r in out if r[2]), tramp=len(OC), opd=len(OD))
    return bytes(f), J, info
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if x not in ('noopd', 'notramp')]
    if len(A) not in (3, 4): print(__doc__); sys.exit(2)
    g = open(A[0], 'rb').read(); auto = len(A) == 3
    if auto: open(A[0].rsplit('.', 1)[0] + '.pre.elf', 'wb').write(g)      # the program before this step, for the checks
    if auto: A.append(A[0].rsplit('.', 1)[0] + '.map.json')
    f, J, info = relayout(g, json.load(open(A[2])), 'noopd' not in sys.argv, 'notramp' not in sys.argv); open(A[1], 'wb').write(f); json.dump(J, open(A[3], 'w', newline='\n')); print(info)
    from quick import quick; n, bad = quick(g, f, J); print(n, 'places checked,', len(bad), 'wrong', bad[:5]); sys.exit(bool(bad))
