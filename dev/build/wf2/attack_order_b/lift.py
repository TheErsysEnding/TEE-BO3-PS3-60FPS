"""lift.py prog|file.bin from to : reads SPE code as simple expressions (one line per effect). Registers are followed inside of a basic block; loads of words, halves and bytes are recognised.
[x] = word at x, h[x] = half, b[x] = byte, Q[x] = 16 bytes; $n = register at the start of the block"""
import sys, re, collections
P = {'lit': '@BO3@/build/spe/new/r_draw_lit.txt', 'skin': '@BO3@/build/spe/new/r_model_skin.txt', 'depth': '@BO3@/build/spe/new/r_draw_depth.txt', 'dobj': '@BO3@/build/spe/dobj_skin.txt', 'litn': '@BO3@/build/wf2/order/part/out/r_draw_lit.txt', 'skinn': '@BO3@/build/wf2/order/part/out/r_model_skin.txt'}
def rd(n):
    L = []
    for l in open(P.get(n, n)):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 3 and p[0].strip().endswith(':'):
            try: L.append((int(p[0].strip()[:-1], 16), int(p[1].replace(' ', ''), 16), p[2].strip(), re.sub(r'\s*#.*', '', p[3]).strip() if len(p) > 3 else ''))
            except ValueError: pass
    return L
def K(n): return ('k', n & 0xffffffff)
isk = lambda x: x[0] == 'k'
def sg(n): n &= 0xffffffff; return n - (1 << 32) if n >> 31 else n
def add(a, b):
    if isk(a) and isk(b): return K(a[1] + b[1])
    if isk(a): a, b = b, a
    if isk(b):
        if b[1] == 0: return a
        if a[0] == 'add' and isk(a[2]): return add(a[1], K(a[2][1] + b[1]))
    if b[0] == 'add' and isk(b[2]): return add(add(a, b[1]), b[2])
    if a[0] == 'add' and isk(a[2]) and not isk(b): return add(add(a[1], b), a[2])
    return ('add', a, b)
def split(a): return (a[1], sg(a[2][1])) if a[0] == 'add' and isk(a[2]) else (a, 0)
def n2(k): return '%d' % sg(k) if -4096 < sg(k) < 4096 else '%x' % k
def s(x, d=0):
    t = x[0]
    if t == 'k': return n2(x[1])
    if t == 'r': return '$%d' % x[1]
    if t == 'v': return x[1]
    if t == 'add': return '(%s%s%s)' % (s(x[1]), '' if isk(x[2]) and sg(x[2][1]) < 0 else '+', s(x[2]))
    if t == 'w': return '[%s]' % s(x[1]).strip('()') if s(x[1]).count('(') == 1 and s(x[1])[0] == '(' else '[%s]' % s(x[1])
    if t in ('hf', 'by'): return '%s[%s]' % (t[0], s(x[1]))
    if t == 'Q': return 'Q[%s]' % s(x[1])
    if t == 'op': return '%s(%s)' % (x[1], ', '.join(s(q) if isinstance(q, tuple) else str(q) for q in x[2:]))
    return str(x)
def pw(x):
    """the word in the preferred slot of a 16 byte value"""
    if x[0] == 'op' and x[1] == 'rotqby' and x[2][0] == 'Q':
        a, k = split(x[2][1]); b, q = split(x[3])
        if a == b and (q - k) % 16 == 0: return ('w', x[2][1])
        if a == b or isk(x[3]): return ('w', add(x[2][1], K((q - k) if a == b else x[3][1])))
    if x[0] == 'op' and x[1] == 'rotqbyi' and x[2][0] == 'Q' : return ('w', add(x[2][1], K(x[3][1] & 15)))
    if x[0] == 'Q': return ('w', x[1])
    if x[0] == 'op' and x[1] == 'ins' and isk(x[4]) and x[4][1] % 16 == 0: return x[2]
    return x
def simp(x):
    if x[0] == 'op' and x[1] == 'and' and isk(x[3]):
        w = x[2]
        if x[3][1] == 255 and w[0] == 'w' : return ('by', add(w[1], K(3)))
        if x[3][1] == 0xffff and w[0] == 'w': return ('hf', add(w[1], K(2)))
    if x[0] == 'op' and x[1] == 'shr' and isk(x[3]) and x[2][0] == 'w' and x[3][1] == 16: return ('hf', x[2][1])
    if x[0] == 'op' and x[1] == 'shr' and isk(x[3]) and x[2][0] == 'w' and x[3][1] == 24: return ('by', x[2][1])
    return x
def lift(L, lo, hi, out=print):
    A = {a: i for i, (a, w, o, g) in enumerate(L)}; T = {lo}
    for a, w, o, g in L:
        if lo <= a < hi and o in ('br', 'brz', 'brnz', 'brhz', 'brhnz'): t = int(g.split(',')[-1], 16); T.add(t); T.add(a + 4)
        if lo <= a < hi and o in ('bi', 'biz', 'binz', 'bihz', 'bihnz'): T.add(a + 4)
    src = collections.defaultdict(list)
    for a, w, o, g in L:
        if o in ('br', 'brz', 'brnz', 'brhz', 'brhnz'): src[int(g.split(',')[-1], 16)].append(a)
    R = {}; nt = [0]
    reg = lambda n: R.get(n, ('r', n))
    def size(x): return 1 + sum(size(q) for q in x[1:] if isinstance(q, tuple))
    def name(x, a):
        if size(x) > 14 and x[0] != 'v': nt[0] += 1; v = ('v', 't%d' % nt[0]); out('        %s = %s' % (v[1], s(x))); return v
        return x
    for a, w, o, g in L:
        if not lo <= a < hi: continue
        if a in T: R.clear(); out('%x:%s' % (a, '   <- ' + ' '.join('%x' % x for x in src[a]) if src[a] else ''))
        p = [x.strip() for x in g.split(',')] if g else []
        rn = lambda q: int(q[1:]) if q.startswith('$') and q[1:].isdigit() else None
        try: im = lambda q: int(q, 0)
        except Exception: im = None
        def mem(q):
            m = re.match(r'(-?\d+)\(\$(\d+)\)', q); return add(reg(int(m[2])), K(int(m[1])))
        d = rn(p[0]) if p else None; x = None
        if o in ('nop', 'lnop', 'hbrr', 'hbr', 'hbra', 'hbrp', 'sync', 'dsync', 'syncc'): continue
        if o == 'lqd': x = ('Q', mem(p[1]))
        elif o == 'lqx': x = ('Q', add(pw(reg(rn(p[1]))), pw(reg(rn(p[2])))))
        elif o == 'lqr' or o == 'lqa': x = ('Q', K(int(p[1], 16)))
        elif o in ('stqd', 'stqx', 'stqr', 'stqa'):
            ad = mem(p[1]) if o == 'stqd' else add(pw(reg(rn(p[1]))), pw(reg(rn(p[2])))) if o == 'stqx' else K(int(p[1], 16)); v = reg(d)
            if v[0] == 'op' and v[1] == 'ins' and v[3] == ('Q', ad): out('  %5x  %s[%s] = %s' % (a, {4: '', 2: 'h', 1: 'b', 8: 'd'}[v[5]], s(v[4]).strip() if not isk(v[4]) else s(v[4]), s(pw(v[2]))))
            else: out('  %5x  Q[%s] = %s' % (a, s(ad), s(v)))
            continue
        elif o in ('il', 'ila'): x = K(int(p[1]))
        elif o == 'ilhu': x = K(int(p[1]) << 16)
        elif o == 'ilh': x = K((int(p[1]) & 0xffff) * 0x10001)
        elif o == 'iohl': q = reg(d); x = K(q[1] | int(p[1])) if isk(q) else ('op', 'or', q, K(int(p[1])))
        elif o == 'ai': x = add(pw(reg(rn(p[1]))), K(int(p[2])))
        elif o == 'a': x = add(pw(reg(rn(p[1]))), pw(reg(rn(p[2]))))
        elif o == 'sf': u, v = pw(reg(rn(p[1]))), pw(reg(rn(p[2]))); x = add(v, K(-u[1])) if isk(u) else ('op', 'sub', v, u)
        elif o == 'sfi': x = ('op', 'sub', K(int(p[2])), pw(reg(rn(p[1]))))
        elif o in ('ori', 'shlqbyi', 'rotqbyi', 'shlqbii') and int(p[2]) == 0: x = reg(rn(p[1]))
        elif o in ('shli', 'roti', 'rotmi', 'rotmai'):
            u = pw(reg(rn(p[1]))); k = int(p[2]); x = ('op', {'shli': 'shl', 'roti': 'rol', 'rotmi': 'shr', 'rotmai': 'sar'}[o], u, K(k if o in ('shli', 'roti') else -k)); x = simp(x)
        elif o == 'andi': x = simp(('op', 'and', pw(reg(rn(p[1]))), K(int(p[2]))))
        elif o == 'and': x = simp(('op', 'and', pw(reg(rn(p[1]))), pw(reg(rn(p[2])))))
        elif o in ('cwd', 'chd', 'cbd', 'cdd'): x = ('c', {'w': 4, 'h': 2, 'b': 1, 'd': 8}[o[1]], mem(p[1]))
        elif o in ('cwx', 'chx', 'cbx', 'cdx'): x = ('c', {'w': 4, 'h': 2, 'b': 1, 'd': 8}[o[1]], add(pw(reg(rn(p[1]))), pw(reg(rn(p[2])))))
        elif o == 'shufb':
            u, v, c = reg(rn(p[1])), reg(rn(p[2])), reg(rn(p[3]))
            x = ('op', 'ins', u, v, c[2], c[1]) if c[0] == 'c' else ('op', 'shufb', u, v, c)
        elif o in ('rotqby', 'shlqby'): x = ('op', o, reg(rn(p[1])), pw(reg(rn(p[2]))))
        elif o in ('rotqbyi', 'shlqbyi'):
            u = reg(rn(p[1])); k = int(p[2]); x = ('w', add(u[1], K(k))) if u[0] == 'Q' else ('op', o, u, K(k))
        elif o in ('ceqi', 'cgti', 'clgti', 'ceqbi', 'ceqhi', 'clgthi', 'cgthi', 'clgtbi'): x = ('op', o[:-1], pw(reg(rn(p[1]))), K(int(p[2])))
        elif o in ('brsl', 'brasl', 'bisl'):
            t = p[-1]; A_ = []
            for r in range(3, 13):
                if r in R: A_.append('$%d=%s' % (r, s(pw(R[r]))))
                else: A_.append('') 
            while A_ and not A_[-1]: A_.pop()
            out('  %5x  call %s(%s)' % (a, t if o != 'bisl' else s(pw(reg(rn(t)))), ', '.join(q or '-' for q in A_)))
            for r in list(R):
                if r < 80 and r != 1: del R[r]
            for r in range(3, 11): R[r] = ('v', 'ret%x%s' % (a, '' if r == 3 else '.%d' % r))
            continue
        elif o in ('brz', 'brnz', 'brhz', 'brhnz'): out('  %5x  if %s%s goto %s' % (a, s(pw(reg(d))), ' == 0' if o in ('brz', 'brhz') else ' != 0', p[1])); continue
        elif o == 'br': out('  %5x  goto %s' % (a, p[0])); continue
        elif o in ('bi', 'biz', 'binz', 'bihz', 'bihnz'): out('  %5x  %s %s' % (a, o, ', '.join(s(pw(reg(rn(q)))) for q in p))); continue
        elif o == 'wrch': out('  %5x  wrch %s, %s' % (a, p[0], s(pw(reg(rn(p[1])))))); continue
        elif o in ('rdch', 'rchcnt'): x = ('v', '%s_%s_%x' % (o, p[1].strip('$'), a))
        elif o in ('fsmbi',): x = ('op', 'fsmbi', K(int(p[1])))
        elif o in ('stop', 'heqi', 'heq'): out('  %5x  %s %s' % (a, o, g)); continue
        else: x = ('op', o) + tuple(pw(reg(rn(q))) if rn(q) is not None else K(int(q, 0)) for q in p[1:])
        R[d] = name(x, a) if x[0] != 'c' else x
if __name__ == '__main__':
    lift(rd(sys.argv[1]), int(sys.argv[2], 16), int(sys.argv[3], 16))
