"""warm.py snap program [cur=0]: all pairs and there-and-back chains of the lists of one drawing program on one processor without loading it again: commands of every job against the same job with a freshly loaded program,
and every load / transfer of the GAME's code that gets a byte which OUR code (OVER) has written last.  BAD=1: deliberate mistake (our program also writes over a block of the game) to see that the test finds it"""
from chain import *
A = [a for a in sys.argv[1:] if '=' not in a]; sn, n = A[0], A[1]; cur = 'cur=0' not in sys.argv; p = Pic(sn, cur)
OVER = {'depth': '27000,2d800', 'bsp': '27000,2d800', 'sm': '27000,2d800', 'lit': '24800,2d800'}[n]
KS = {'depth': [29, 30, 0, 1, 7, 8, 25, 26, 27, 28], 'bsp': [0, 7], 'sm': [1, 8], 'lit': [2, 13, 9, 14, 17, 19, 21]}[n]; KS = [k for k in KS if n == 'depth' and k < 29 or p.count(k) > 0 and (n != 'depth' or k > 28)]
if len(A) > 2: KS = [int(x) for x in A[2].split(',')]
im = image(n); lst = lambda k: p.m.u(p.vz + 128 + 48 * k + 20) or p.m.u(p.vz + 128 + 48 * k)
def play(chains, name):
    q = Script(); q.seed(1, 0); q.img(n, im); W = []
    for ch in chains:
        q.fresh(); p.code(q)
        for i, k in enumerate(ch): p.job(q, n, k, force=1 if i == 0 else 0, dumpls=False); W.append((tuple(ch), i, k))
    O, txt, rc = go(q, p.regs, name, dict(SECS=280, OVER=OVER, SOFT=1), ok=(0, 3)); R = {}
    for (ch, i, k), j in zip(W, range(0, len(O), 3)):
        if j + 1 < len(O): R[ch, i] = commands((lst(k), O[j], p.pool + p.used, O[j + 1]), 0)
    return R, txt
F, t0 = play([[k] for k in KS], 'warm_' + n); base = {k: F.get(((k,), 0)) for k in KS}
print(sn, n, 'block %x' % p.fd, 'fresh:', {k: (len(base[k]), draws(base[k])) if base[k] else None for k in KS}); print('  ', [l for l in t0.split('\n') if 'WRONG' in l or 'OURS' in l][:6])
C = [[a, b] for a in KS for b in KS] + [[b, a, b] for a in KS for b in KS if a != b]; bad = 0; ours = {}
for i in range(0, len(C), 24):
    R, txt = play(C[i:i + 24], 'warm_' + n)
    for l in txt.split('\n'):
        if 'READS OURS' in l: f = l.split(); ours.setdefault((f[f.index('pc') + 1], f[f.index('reads') + 1]), 0); ours[f[f.index('pc') + 1], f[f.index('reads') + 1]] += 1
        elif 'WRONG' in l: print('   ', l[:200]); bad += 1
    for ch in C[i:i + 24]:
        for j, k in enumerate(ch):
            r = R.get((tuple(ch), j))
            if r != base[k]:
                bad += 1
                if bad < 12: d = next((x for x in range(min(len(r or []), len(base[k]))) if r[x] != base[k][x]), None); print('   chain', ch, 'job', j, 'list', k, 'DIFFERENT:', len(r or []), 'commands', draws(r or []), 'draws, first difference at', d, [hex(x) if isinstance(x, int) else x for x in (r or [()])[d or 0][:4]] if r and d is not None else '')
print('  %d chains, %d jobs different; loads of the game that get a byte of ours: %d' % (len(C), bad, len(ours)), sorted(ours)[:12])
