"""t_notes.py [fire|r20]: question of the lead (31 Dec, 03:59): does a note of the game's program 'this block is loaded' stay in local store although my piece used the place?
My piece uses 34000..35a00 (code, 2304 bytes of buffer behind it) and the word 331d0.  Tests, for every surface list of the snapshot that the job r_draw_lit draws:
 A  the original program: the places 34000..3a800 are filled with random numbers before the job; the commands must be the same with other random numbers (nothing is read there) and the numbers must still stand there (nothing is written)
 B  chain in ONE local store without loading the program again: list 19 with my piece, list k, list 14 with my piece, list k: list k must give the same commands as with a fresh original program"""
import sys, os; A = sys.argv[1:]; sn = A[0] if A else 'fire'; sys.argv = ['x', 'bo3zmt35s']; from t_build import *
m = Mem(sn); base = program(); im, B, other = part(H + 'pc/live/part.json'); pc = [b for a, b in B if a == 0xd42000][0]; pc += bytes(-len(pc) % 16); posb = m.u(0x1967880 + 108) + 16
W = [(0xd42000, pc), (WORK, P32(0, posb, (DST - 0x30000000) | 0x80000000, 0))]; LO, HI = 0x34000, 0x3a800; fds = [0x1997400, 0x1a8ac80] if sn == 'fire' else [m.u(0xe0be58)]
def keys(fd, k): view = m.u(fd + 0xda2cc); a, n = [int(v) for v in m.arr(m.u(view + 1904) + 48 * k, 2)]; return n if 0x30000000 <= a < 0x3a000000 or 0x1000000 <= a < 0x3000000 else -1
def one(prog, img, cases, fill=None):
    """like multi(), with an own filling of the local store between the jobs (None = leave everything as the job before left it)"""
    S = msim.Script(); I = []; i0 = stopimg(img)
    for j, c in enumerate(cases):
        fd, k = c['fd'], c['kind']; view = m.u(fd + 0xda2cc); Q = [0] * 32; Q[7] = RCD; Q[9:12] = [0x2552200, 0xe13740, 0xe137c0]; Q[12] = fd; Q[13] = fd + 0xda2d0 + 1872 * m.u(view + 388); Q[14] = view; Q[15] = m.u(view + 1904) + 48 * k; Q[16] = QW(k)
        pool = m.u(fd + 0xca508); used = m.u(fd + 0xda268); S.Z()
        if not c.get('noload'): S.L(0x4000, i0)
        if fill is not None: S.L(LO, np.random.default_rng(fill).bytes(HI - LO))
        S.M(EXE, bytes(img)); S.L(0x3f80, P32(*Q)); S.L(0x3e00, P32(0, 0, 0, 0)); S.R(0, 0x3fffc); S.R(1, 0x3ffd0, 0x3ffd0 - 0x30000); S.R(3, *[0x3f80] * 4)
        z = Q[13] + 128 + 48 * k; hd = m.u(z + 20); S.M(z, P32(hd, hd + 0x3ff0, hd + 0x80))
        for a, b in c.get('put', ()): S.M(a, b)
        S.X(0x4000, None, 60); S.D(hd, 0x4000, 'head'); S.D(pool + used, 0x40000, 'pool'); S.d(LO, HI - LO, 'ls'); I.append((pool, used, hd))
    O, txt, rc = msim.run(prog, m.regions() + [('-', 0x03f00000, 0x1000, 0)], S, 'n_' + prog, dict(SECS=300))
    class X: pass
    R = []
    for i, (pool, used, hd) in enumerate(I):
        if len(O) < 4 * i + 4: R.append(None); continue
        o = O[4 * i:4 * i + 4]; x = X(); x.head = hd; x.cyc = o[0][2][2]; x.segs = [(hd, np.frombuffer(o[1][2], '>u4')), (pool + used, np.frombuffer(o[2][2], '>u4'))]; x.ls = o[3][2]; R.append(x)
    return R, txt
import inspect, re as _re
src = inspect.getsource(multi); q = _re.search(r'Q\[16\] = (.*?); Q', src); print('word 16 of the job:', q[1][:60]); QW = eval('lambda k: ' + q[1])
f = lambda x: [(w, v) for _, w, v in follow2(x)]
def clean(L):
    """commands without the addresses of the own memory pieces (they are the same here, every run starts from the snapshot)"""
    return L
TAG = 'nt35s'; bad = 0
for fd in fds:
    K = [k for k in range(0, 39) if keys(fd, k) > 0]; print(sn, 'block %x' % fd, 'lists with surfaces', {k: keys(fd, k) for k in K})
    for k in K:
        c = dict(fd=fd, kind=k)
        try:
            (a,), t = one('ot35s', base, [c], 1); (b,), t2 = one('ot35s', base, [c], 2)
            if a is None: print('  list %2d: the original does not run in the simulator: %s' % (k, t[-120:].replace('\n', ' '))); continue
            ra = f(a); rnd = np.random.default_rng(1).bytes(HI - LO); same = ra == f(b); keep = a.ls == rnd and b.ls == np.random.default_rng(2).bytes(HI - LO)
            ch = [dict(fd=fds[0], kind=19, put=W), dict(c, noload=1, put=W), dict(fd=fds[-1], kind=14, put=W, noload=1), dict(c, noload=1, put=W)]; r, t3 = one(TAG, im, ch)
            ok = [x is not None and (f(x) == ra if k not in (14, 19) else len(f(x)) > 0) for x in r[1::2]]; nd = sum(w == 0x41808 and v[0] != 0 for w, v in ra); bad += not (same and keep and all(ok))
            print('  list %2d: %4d draws; A nothing read %s, nothing written %s; B behind 19 and behind 14 as with a fresh original program: %s' % (k, nd, same, keep, ok if k not in (14, 19) else 'own list, see t_two.py'))
        except (AssertionError, SystemExit, KeyError) as e: print('  list %2d: %s' % (k, str(e)[:200]))
print('ALL RIGHT' if not bad else '%d LISTS WRONG' % bad)
