"""notes.py: which words inside of the loaded program does a job change and leave behind?  They are not loaded again for the next job of the same program: every 'this block is loaded' note of the game must be one of them (everything behind the program is cleared or not trusted)"""
from chain import *
A = sys.argv[1:]; sn = A[0] if A else 'r20'; p = Pic(sn); ks = {'depth': [k for k in range(0, 34)], 'bsp': list(range(0, 24)), 'sm': list(range(0, 24)), 'lit': list(range(0, 24))}
print(sn, 'block %x' % p.fd, 'surface lists with entries:', {k: p.count(k) for k in range(0, 45) if p.count(k) > 0}, flush=True)
SETS = {'depth': [29, 30] + list(range(0, 8)) + [25, 26, 27, 28], 'bsp': [0, 7, 1, 8], 'sm': [1, 8, 0, 7], 'lit': [2, 13, 9, 14, 19]}
for n in (A[1].split(',') if len(A) > 1 else ['depth', 'bsp', 'sm', 'lit']):
    im = image(n); tot = {}
    for k in SETS[n]:
        if n != 'depth' and p.count(k) <= 0: continue
        q = Script(); q.seed(1, 0); q.img(n, im); p.code(q); p.job(q, n, k)
        O, txt, rc = go(q, p.regs, 'notes', dict(SECS=100), ok=(0, 3))
        if rc: print(n, k, txt[:300]); continue
        ls = O[3]; R = commands((p.m.u(p.vz + 128 + 48 * k + 20) or p.m.u(p.vz + 128 + 48 * k), O[0], p.pool + p.used, O[1]), 0)
        ch = [a for a in range(0, len(im) & ~3, 4) if im[a:a + 4] != ls[0x4000 + a:0x4004 + a]]
        print('%-6s list %2d: %5d commands %4d draws, last %s; words of the program changed: %d' % (n, k, len(R), draws(R), R[-1][:2] if R else None, len(ch)), {'%x' % (0x4000 + a): im[a:a + 4].hex() + '>' + ls[0x4000 + a:0x4004 + a].hex() for a in ch[:24]}, flush=True)
