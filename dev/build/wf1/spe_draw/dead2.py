"""dead2.py: like dead.py, but the table of library functions that is only written (its constructor holds the 'ila' of the functions) does not count as a use"""
from dead import *
CT = {'r_draw_depth': None, 'r_draw_lit': (0x22548, 0x22634), 'r_draw_lit_bsp': (0x14608, 0x146f0), 'r_draw_lit_static_model': None}
def table(prog):
    T, b = load(prog); I = sorted((a, int(re.match(r'ila\s+r\d+,(0x[0-9a-f]+|\d+)', t)[1], 0)) for a, t in T.items() if re.match(r'ila\s+r\d+,(0x[0-9a-f]+|\d+)', t))
    # the constructor: the densest run of ila to code
    e = max(a for a, t in T.items() if t.startswith('bi') and not t.startswith('bis')) + 8; best = None; L = [q for q in I if 0x4000 <= q[1] < e and q[1] % 8 == 0]
    for i in range(len(L) - 10):
        if L[i + 10][0] - L[i][0] < 0x80: best = L[i][0]; break
    a = best
    while not T[a - 4].startswith('bi') and not T[a - 8].startswith('bi '): a -= 4
    z = best
    while not T[z].startswith('bi '): z += 4
    return a, z + 4
def dead2(prog):
    T, b = load(prog); n = len(b); c0, c1 = table(prog); W = [0x4000]; seen = set(); code_end = max(a for a, t in T.items() if t.startswith('bi') and not t.startswith('bis')) + 8
    for a, t in T.items():
        m = re.match(r'ila\s+r\d+,(0x[0-9a-f]+|\d+)', t)
        if m and not c0 <= a < c1:
            v = int(m[1], 0)
            if 0x4000 <= v < code_end and v % 4 == 0: W.append(v)
    for i in range(0, n, 4):
        v = struct.unpack_from('>I', b, i)[0]
        if 0x4000 <= v < code_end and v % 4 == 0: W.append(v)
    while W:
        a = W.pop()
        while a in T and a not in seen:
            seen.add(a); t = T[a]; m = re.match(r'(br\w*|bi\w*)\s+(?:r\d+,)?(?:0x([0-9a-f]+))?', t)
            if m:
                if m[2]: W.append(int(m[2], 16))
                if m[1] in ('br', 'bi', 'bra'): break
            a += 4
    R = []; s = None
    for a in range(0x4000, code_end, 4):
        if a not in seen:
            if T.get(a, '').split()[:1] in (['nop'], ['lnop']): continue
            if s is None: s = a
            e = a
        elif s is not None: R.append((s, e + 4)); s = None
    if s is not None: R.append((s, e + 4))
    return R, (c0, c1), T
if __name__ == '__main__':
    for p in ('r_draw_depth', 'r_draw_lit', 'r_draw_lit_bsp', 'r_draw_lit_static_model'):
        R, c, T = dead2(p); F = {int(k) for k in json.load(open(D + 't/forb.json')).get(p, [])}
        print(p, 'table made at %x..%x' % c, 'dead %d bytes' % sum(y - x for x, y in R)); print('   ', ' '.join('%x..%x(%d)%s' % (x, y, y - x, '!' if any(x <= f < y for f in F) else '') for x, y in R if y - x >= 48))
        # who touches the table? addresses stored in the constructor
        st = sorted({int(re.search(r'0x([0-9a-f]+)', T[a])[1], 16) for a in range(*c, 4) if T[a].startswith('stqr')}); lo, hi = st[0], st[-1] + 16
        U = [(a, t) for a, t in T.items() if not c[0] <= a < c[1] for m in [re.search(r'(?:lqr|stqr|lqa|stqa|ila)\s+r\d+,(0x[0-9a-f]+|\d+)', t)] if m and lo - 0x400 <= int(m[1], 0) < hi]
        print('     table %x..%x, other constants up to 400 below: %s' % (lo, hi, ' '.join('%x:%s' % (a, t.split(',')[1]) for a, t in U)[:700]))
