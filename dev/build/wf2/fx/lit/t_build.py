"""t_build.py [build] [cameras]: the live part exactly as partlive.py puts it into the running game (its bytes and words), on the job program of this build: random cameras, random boxes of the clouds, everything unknown, both picture blocks"""
import sys, os; A = sys.argv[1:]; os.environ['BUILD'] = BU = A[0] if A else 'bo3zmt35s'; N = int(A[1]) if len(A) > 1 else 40; sys.argv = ['x']
from t_spe import *; sys.path[:0] = ['@BO3@/src', '@BO3@/src/layout']; import partlive as pl
def program(ea=0xb81e80, n=0x20660): return b''.join(P32(pl.old(ea + 4 * i)) for i in range(n // 4))
def part(js, var='1'):
    pl.O = os.path.dirname(js) + '/'; B, V, info = pl.make(json.load(open(js))); d = bytearray(program()); other = []
    for a, w in V[var]:
        if EXE <= a < EXE + len(d): struct.pack_into('>I', d, a - EXE, w)
        else: other.append((a, w))
    return bytes(d), B, other
if __name__ == '__main__':
    m = Mem(); base = program(); print(BU, 'words of the job program that this build has changed:', sum(base[i:i + 4] != open(IMG, 'rb').read()[i:i + 4] for i in range(0, len(base), 4)) if 0 else ''); JS = os.environ.get('PARTJS', H + 'pc/live/part.json'); ATX = int(json.load(open(JS))['at'], 16); im, B, other = part(JS); pc = [b for a, b in B if a == ATX][0]; print('blocks', [('%x' % a, len(b)) for a, b in B], 'other words', other)
    open(H + 'pc.img', 'wb').write(pc[:mkpiece.build()['n']]); o = open(H + 'pc.img', 'rb').read(); tag = BU[-4:]
    if build('o' + tag, base) or build('n' + tag, im, [H + 'pc.img@34000']): sys.exit('compile')
    posb = m.u(0x1967880 + 108) + 16; buf = 0x30000000 + (posb & 0x7fffffff); pos = (2 * m.arr(buf, 3072, '>i2').reshape(-1, 3).astype(float) + 1) / 65535; W = lambda sw=0, g=posb: [(a, b) for a, b in B if a == ATX] + [(WORK, P32(sw, g, (DST - 0x30000000) | 0x80000000, 0))]
    for fd in (0x1997400, 0x1a8ac80):
        a, = multi('o' + tag, base, [dict(fd=fd)], m); b, = multi('n' + tag, im, [dict(fd=fd, put=W())], m); t = [0] * 4; r = compare(a, b, pos, posb, t)
        print('block %x: draws %d -> %d, clouds %d, drops inside %d, drawn %d of %d, other draws the same %d; SPE %.4f -> %.4f ms' % (fd, r[1], r[2], t[0], t[1], t[2], 1024 * t[0], r[0], a.cyc / 3.192e6, b.cyc / 3.192e6))
    # everything off or unknown: the same commands as the original, except the cost
    V = m.u(0x1997400 + 0xda2cc); bv = m.arr(V, 0x60, '>f4').astype(np.float64); f = lambda x: [(w, v) for _, w, v in follow2(x)]; vp = 0x30000000 + m.u(0x13bacf0 + 8); a, = multi('o' + tag, base, [{}], m); pw = m.arr(vp, 431); k = next(i for i in range(431) if int(pw[i]) & 0xfffc == 0x1efc)
    T4 = [('switch 1', W(1)), ('no copy yet', W(0, 0)), ('other buffer', W(0, posb + 16)), ('another vertex program', W() + [(vp + 4 * k + 8, P32(0x40000000))])]
    for (n, _), x in zip(T4, multi('n' + tag, im, [dict(put=p) for _, p in T4], m)): print('  %-24s %s' % (n, 'as the original' if f(x) == f(a) else 'DIFFERENT'))
    rng = np.random.default_rng(11); C = [[(V, newview(bv, rng, t))] for t in range(N)]; T = [0] * 4; a = multi('o' + tag, base, [dict(put=c) for c in C], m); b = multi('n' + tag, im, [dict(put=c + W()) for c in C], m)
    for x, y in zip(a, b): compare(x, y, pos, posb, T)
    print('%d random cameras: clouds %d, drops inside %d, drawn %d = %.1f %%, clouds without a drop %d, missing 0, everything else the same' % (N, T[0], T[1], T[2], T[2] / 10.24 / max(T[0], 1), T[3]))
    # made-up clouds: turned boxes, other sizes, long streaks, other places, other zoom and a rolled camera
    def wild(t):
        x = newview(bv, rng, t); x = np.frombuffer(x, '>f4').astype(np.float64).copy(); P = x[16:32].reshape(4, 4).copy(); P[0, 0] = rng.uniform(.4, 6); P[1, 1] = P[0, 0] * rng.uniform(1, 2); r = rng.uniform(-3.15, 3.15) * (t % 3 == 0); M = x[0:16].reshape(4, 4).copy(); c, s = np.cos(r), np.sin(r); R = M[:, 0].copy(); U = M[:, 1].copy(); M[:, 0] = R * c + U * s; M[:, 1] = U * c - R * s
        x[0:16] = M.ravel(); x[16:32] = P.ravel(); x[32:48] = (M @ P).ravel(); rt, up = M[:3, 0], M[:3, 1]; x[72:75] = -rt; x[76:79] = up; eye = x[64:67]; put = [(V, x.astype('>f4').tobytes())]
        for i in range(6):
            q = rng.normal(size=4) if (t + i) % 2 else np.array([0, 0, 0, 1.]); q /= np.linalg.norm(q); sc = rng.choice([64, 300, 800, 900, 2500]); d = rng.normal(size=3); d /= np.linalg.norm(d); b = np.concatenate([q, eye + rng.uniform(-1.2, 1.2, 3) * sc * ((t + i) % 5 > 0), [sc], d]); a = 0x1997400 + 0x86210 + 64 * i
            put += [(a, b.astype('>f4').tobytes()), (a + 48, (rng.uniform(0, 1, 2) * rng.choice([.5, 3, 30, 200])).astype('>f4').tobytes())]
        return put
    C = [wild(t) for t in range(N)]; T = [0] * 4; a = multi('o' + tag, base, [dict(put=c) for c in C], m); b = multi('n' + tag, im, [dict(put=c + W()) for c in C], m)
    for x, y in zip(a, b): compare(x, y, pos, posb, T)
    print('%d made-up scenes: clouds %d, drops inside %d, drawn %d = %.1f %%, clouds without a drop %d, missing 0, everything else the same' % (N, T[0], T[1], T[2], T[2] / 10.24 / max(T[0], 1), T[3]))
