"""chain.py: the drawing jobs of the build zm_talls behind each other on ONE processor of the simulator, without loading the program again (like the job kernel does it), against the same job with a freshly loaded program.
used by notes.py and warm.py"""
import sys; _A = sys.argv; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf2/attack_mat'); from h4 import *; import stores as ST; sys.argv = _A
J = {'depth': dict(exe=0xbc8280, n=89856, fin=0x13d00, rcd=0xe0cdf0), 'sm': dict(exe=0xbb4a80, n=79856, fin=0x116f8, rcd=0xe0cdc0), 'bsp': dict(exe=0xba2500, n=75056, fin=0x10530, rcd=0xe0cd90), 'lit': dict(exe=0xb81e80, n=132704, fin=0x1c2e0, rcd=0xe0cd60)}
CODE = (0xd15580, 0xdca620)
def image(n, words=()):
    """program n out of the build, 'list finished' (talks to the job manager) -> end of the run"""
    j = J[n]; d = bytearray(ST.at(j['exe'], j['n'])); d[j['fin']:j['fin'] + 4] = P32(0x307fff80)
    for a, w in words: d[a - 0x4000:a - 0x4000 + 4] = P32(w)
    return bytes(d)
class Pic:
    def __init__(s, name, cur=True):
        m = s.m = snap.S(name); s.name = name; c = m.u(0xe0be58); s.fd = c if cur else 0x3422080 + 0 - c; s.pool = m.u(s.fd + 0xca508); s.used = m.u(s.fd + 0xda268); s.view = m.u(s.fd + 0xda2cc); s.vz = s.fd + 0xda2d0 + 1872 * m.u(s.view + 388); s.regs = regions(name) + [('-', 0x03f00000, 0x1000, 0)]
    def count(s, k): a = s.m.u(s.m.u(s.view + 1904) + 48 * k); n = s.m.u(s.m.u(s.view + 1904) + 48 * k + 4); return n if 0x1000000 <= a < 0x3a000000 else 0
    def code(s, q):
        """program text of the build in the memory (parts are fetched from there), work memory of the parts = zero"""
        a, b = CODE; q.M(a, ST.at(a, b - a)); q.M(0x2c96300, bytes(0x2c9e700 - 0x2c96300))
    def job(s, q, n, k, force=1, used=None, dumpls=True, extra=None):
        """one job of program n for list k; force = load the program although it stands there already"""
        Q = [0] * 32; Q[7] = J[n]['rcd']; Q[9:12] = [0x2552200, 0xe13740, 0xe137c0]; Q[12] = s.fd; Q[13] = s.vz; Q[14] = s.view
        if n == 'depth': Q[15] = k << 24
        else: Q[15] = s.m.u(s.view + 1904) + 48 * k; Q[16] = 1 << 16 | (k & 255) << 8 | k & 255
        Q[30] = J[n]['exe']; Q[31] = J[n]['n']; z = s.vz + 128 + 48 * k; hd = s.m.u(z + 20) or s.m.u(z)
        q.off(); q.M(s.fd + 0xda268, P32(used if used is not None else s.used)); q.M(z + 4, P32(hd + 0x3ff0, hd + 0x80)); q.A(0); q.load(n, force); q.L(0x3f80, P32(*Q)); q.L(0x3e00, P32(0, 0, 0, 0)); q.R(0, 0x3fffc); q.R(1, 0x3ffd0, 0x3ffd0 - 0x30000); q.R(3, *[0x3f80] * 4)
        if extra: extra(q)
        q.X(0x4000, 400); q.J(); q.run(0); q.D(hd, 0x4000, ('head', n, k, hd)); q.D(s.pool + (used if used is not None else s.used), 0x100000, ('pool', n, k, s.pool + (used if used is not None else s.used))); q.D(s.fd + 0xda260, 16, 'cnt')
        if dumpls: q.b.append(b'd' + P32(0, 0x40000, 0)); q.want.append(('D', ('ls', n, k), 0x40000))
        return hd
def commands(O, fresh):
    """commands of a job: from the head of its list on, jumps followed, without the addresses of the own pieces"""
    hd, H, p0, P = O; R = []; a = hd + 128
    def rd(x): return struct.unpack_from('>I', H, x - hd)[0] if hd <= x < hd + len(H) - 3 else struct.unpack_from('>I', P, x - p0)[0] if p0 <= x < p0 + len(P) - 3 else None
    for _ in range(400000):
        w = rd(a)
        if w is None: R.append(('leaves', a)); break
        if w == 0: a += 4; continue
        if w >> 29 == 1 and w & 3 == 0:
            t = 0x30000000 + (w & 0x1ffffffc)
            if t == a: a += 4; continue
            if rd(t) is None or t == hd + 16: R.append(('end',)); break
            a = t; continue
        if w & 3 == 2: R.append((w,)); a += 4; continue
        if w == 0x20000: R.append(('return',)); break
        n = w >> 18 & 0x7ff; R.append((w,) + tuple(rd(a + 4 + 4 * i) for i in range(n))); a += 4 + 4 * n
    return R
draws = lambda R: sum(1 for c in R if c[0] == 0x41808 and c[1])
