"""jobrun.py snap(r20|fire) job(depth|sm|bsp) kind [..]: runs the game's whole drawing job (translated) on the memory of the running game, once as it is and once with my hook + filter, follows both command lists and compares them:
every command the same, only the words of draws differ; new index list = the old one without some triangles; every left out triangle stays invisible with the tolerance (double precision, own calculation).
build: jobrun.py build  (translates the images with hook/words for the filter at EA)"""
import sys, os, struct, json, collections, subprocess, numpy as np; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
sys.path[:0] = ['@BO3@/build/wf2/models/v2', '@BO3@/build/wf2/models/v2/hook']; import msim, mkhook; from msim import P32
EA = 0xd98000; H = '@BO3@/build/wf2/models/v2/'; JB = mkhook.J; BIN = H + 'filt/filt.bin'
SUF = os.environ.get('BASE', ''); IMG = {n: H + 'hook/img%s_%s.bin' % (SUF, n) if SUF else JB[n]['img'] for n in JB}          # BASE=33: the job images out of the build bo3zmt33s (version 20 with all parts)
def blob(sw=13, **kw):
    b = bytearray(open(BIN, 'rb').read()); b += bytes(-len(b) % 128); b[4:8] = P32(sw)
    for i, v in kw.items(): b[4 * int(i[1:]):4 * int(i[1:]) + 4] = P32(v)
    return b
def images(names):
    R = mkhook.build(names)
    for n in names:
        for k, d in (('o', bytearray(open(IMG[n], 'rb').read())), ('n', mkhook.image(n, R[n], EA, IMG[n]))): f = JB[n]['fin']; d[f:f + 4] = P32(0x307fff80); open(H + 'hook/%s%s_%s.img' % (n, SUF, k), 'wb').write(d)             # "list finished" (talks to the job manager) -> end of the run
def translate(names):
    images(names); env = dict(os.environ, PYTHONIOENCODING='utf8', MSYS_NO_PATHCONV='1')
    for n in names:
        for k in 'on':
            c = H + 'spu/j%s%s.c' % (n, k); r = subprocess.run([sys.executable, H + 'spu/spusim.py', c, H + 'hook/%s_%s.img@4000' % (n, k)] + ([BIN + '@27000'] if k == 'n' else []), capture_output=True, text=True, env=env); print(n, k, r.stdout.strip(), r.stderr[-600:])
            r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/models/v2/spu && sh mk.sh j%s%s' % (n, k)], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=env); print(r.stdout.strip(), r.stderr[-800:]); os.remove(c)
class Mem:
    def __init__(s, name):
        s.d = '@BO3@/logs/snap/%s/' % name; s.R = [(int(a, 16), l, o) for a, l, x, o in json.load(open(s.d + 'snap.json'))['regions']]; s.f = np.memmap(s.d + 'mem.bin', np.uint8, 'r'); s.name = name
    def arr(s, a, n, t='>u4'):
        n *= np.dtype(t).itemsize
        for b, l, o in s.R:
            if b <= a and a + n <= b + l: return np.frombuffer(s.f[o + a - b:o + a - b + n].tobytes(), t)
        raise KeyError(hex(a))
    def u(s, a): return int(s.arr(a, 1)[0])
    def regions(s): return [(s.d + 'mem.bin', a, l, o) for a, l, o in s.R]
RCD = {'depth': 0xe0cdf0, 'sm': 0xe0cdc0, 'bsp': 0xe0cd90}
def job(m, n, kind, which, sw=13, fd=None, prof=None, head={}, extra=None, ls=False, dump=0x240000):
    """runs one job; returns cycles, transfers, memory from the start of the pool's free part on"""
    fd = fd or m.u(0xe0be58); view = m.u(fd + 0xda2cc); J = [0] * 32; J[7] = RCD[n]; J[9:12] = [0x2552200, 0xe13740, 0xe137c0]; J[12] = fd; J[13] = fd + 0xda2d0 + 1872 * m.u(view + 388); J[14] = view
    if n == 'depth': J[15] = kind << 24
    else: J[15] = m.u(view + 1904) + 48 * kind; J[16] = 0 << 24 | 1 << 16 | (kind & 255) << 8 | kind & 255
    pool = m.u(fd + 0xca508); used = m.u(fd + 0xda268); s = msim.Script(); img = open(H + 'hook/%s%s_%s.img' % (n, SUF, which), 'rb').read(); s.L(0x4000, img); s.L(0x3f80, P32(*J)); s.L(0x3e00, P32(0, 0, 0, 0)); s.M(EA, blob(sw, **head)); s.R(0, 0x3fffc); s.R(1, 0x3ffd0, 0x3ffd0 - 0x30000); s.R(3, *[0x3f80] * 4)
    z = J[13] + 128 + 48 * kind; hd = m.u(z); s.M(z + 4, P32(hd + 0x3ff0, hd + 0x80))                       # the list begins again right behind its head
    if extra: extra(s, m, pool)
    s.X(0x4000, None, 60); s.D(pool, used + dump, 'pool'); s.D(fd + 0xda260, 16, 'cnt'); s.d(0, 0x40000, 'ls')
    O, txt, rc = msim.run('j' + n + SUF + which, m.regions() + [('-', 0x03f00000, 0x1000, 0)], s, 'r_' + n + SUF + which, dict(SECS=100, **(dict(PROF=prof) if prof else {})))
    if rc or len(O) < 4: raise SystemExit('failed: ' + txt[-3000:])
    return O[0][2], pool, np.frombuffer(O[1][2], '>u4'), struct.unpack('>4I', O[2][2])[2] - used, O[3][2], hd
def follow(m, base, mem, head, fresh=0):
    """commands from head + 128 on, jumps followed: list of (address, header word, values), zero words left out"""
    O = []; a = head + 0x80; end = base + 4 * len(mem); rd = lambda a: int(mem[(a - base) // 4])
    while 1:
        assert base <= a < end, hex(a); x = rd(a)
        if x == 0: a += 4; continue
        if x >> 29 == 1 and x & 3 == 0:
            t = 0x30000000 + (x & 0x1ffffffc); O.append((a, 'jump', (t,)))
            if t == a: a += 4; continue                                             # the chip waits here until another job has done something (opened later)
            if not base + fresh <= t < end: return O                                # not a piece that this run has taken: the end of the list
            a = t; continue
        if x & 3 == 2: O.append((a, 'call', (0x30000000 + (x & 0x1ffffffc),))); a += 4; continue
        if x == 0x20000: O.append((a, 'return', ())); return O
        assert x & 0xa0030003 == 0, (hex(a), hex(x)); n = x >> 18 & 0x7ff; O.append((a, x, tuple(int(v) for v in mem[(a + 4 - base) // 4:(a + 4 - base) // 4 + n]))); a += 4 + 4 * n

F32 = lambda v: struct.unpack('>f', P32(v))[0]
def state(m, x, v, S):
    """keeps the registers and constants that decide about a corner"""
    n = x >> 18 & 0x7ff; r = x & 0x1ffc
    if r == 0x1efc:
        k = v[0]
        for i in range((n - 1) // 4):
            if 372 <= k + i < 393: S['C'][k + i] = v[1 + 4 * i:5 + 4 * i]
    else:
        for i in range(n): S[r + (0 if x >> 30 & 1 else 4 * i)] = v[i]
def compare(m, old, new, base, memn, tolf=None):
    """old, new = lists of follow(); returns counters; every difference that is not a shortened draw is an error"""
    from tfilt import room, sub; A = [t for t in old if t[1] != 'jump']; B = [t for t in new if t[1] != 'jump']; i = j = 0; T = collections.Counter(); S = {'C': {}}; worst = 1e9
    isd = lambda L, k: k + 4 < len(L) and L[k][1] == 0x41714 and L[k + 1][1] == 0x8181c and L[k + 2][1:] == (0x41808, (5,)) and type(L[k + 3][1]) is int and L[k + 3][1] & 0x1ffc == 0x1824 and L[k + 4][1:] == (0x41808, (0,))
    idx = lambda d, mem=None: None
    def lst(L, k, mem):
        ad, ty = L[k + 1][2]; cnt = 0
        if ty != 0x11: return None                                                     # indices in the memory of the chip: must stay as it is
        for w in L[k + 3][2]: assert w & 0xffffff == cnt, (hex(L[k][0]), hex(w), cnt); cnt += (w >> 24) + 1
        ad += 0x30000000
        if mem is not None and base <= ad < base + 4 * len(mem): return mem.view('>u2')[(ad - base) // 2:(ad - base) // 2 + cnt].astype(np.int64)
        return m.arr(ad, cnt, '>u2').astype(np.int64)
    while i < len(A):
        a = A[i]
        if isd(A, i):
            q = lst(A, i, None); T['draws'] += 1
            if q is None: assert isd(B, j) and all(A[i + k][1:] == B[j + k][1:] for k in range(5)), 'changed draw with chip memory indices'; T['chipmem'] += 1; i += 5; j += 5; continue
            T['idx'] += len(q); same = isd(B, j) and all(A[i + k][1:] == B[j + k][1:] for k in range(5)); r = None
            if same: T['same'] += 1; j += 5; T['left'] += len(q)
            else:
                if isd(B, j) and B[j][2] == A[i][2]: r = lst(B, j, memn)
                k = None
                if r is not None and len(r) % 3 == 0: k, bad = sub(q.reshape(-1, 3), r.reshape(-1, 3)); k = None if bad >= 0 else k
                if k is None: k = np.zeros(len(q) // 3, bool); T['empty'] += 1; r = None                     # the draw is gone (what follows is the next command)
                else: j += 5; T['left'] += len(r); T['words'] += len(B[j - 2][2])
                assert len(q) % 3 == 0; t = q.reshape(-1, 3)[~k]
                if len(t):
                    C = lambda n: np.array([F32(v) for v in S['C'][n]]); fm = S[0x1740]; pos = S[0x1680]; assert pos >> 31; ea = pos - 0x80000000 + 0x30000000; u, inv = np.unique(t, return_inverse=True); inv = inv.reshape(-1, 3).astype(np.int64); lo, hi = int(u[0]), int(u[-1])
                    v = m.arr(ea + 8 * lo, 4 * (hi - lo + 1), '>i2').reshape(-1, 4)[u - lo, :3].astype(float) if fm == 0x10845 else m.arr(ea + 16 * lo, 4 * (hi - lo + 1), '>f4').reshape(-1, 4)[u - lo, :3].astype(float) if fm == 0x11042 else None
                    M = np.array([C(n) for n in (376, 377, 378)]); c9 = C(392); e = (v * c9[3] + c9[:3]) @ M[:, :3] + C(379)[:3]; K = np.array([C(n) for n in (372, 373, 374, 375)]); P = e @ K[:3] + K[3]; w = P[:, 3]; w1, h1 = S[0x8c0] >> 16, S[0x8c4] >> 16
                    with np.errstate(divide='ignore', invalid='ignore'): X = P[:, 0] / w * F32(S[0xa30]) + F32(S[0xa20]) - (S[0x8c0] & 65535); Y = P[:, 1] / w * F32(S[0xa34]) + F32(S[0xa24]) - (S[0x8c4] & 65535)
                    assert (w[inv] > 0).all(), 'behind the eye'; tol = 1 / 64 + 2. ** -19 * (abs(c9[:3]).sum() + abs(C(379)[:3]).max() + (abs(v).sum(1) if fm == 0x11042 else 98304) * abs(c9[3])) * (754 + abs(X - w1 / 2) + abs(Y - h1 / 2)) / w
                    R = np.zeros(len(t)); why = np.zeros(len(t), np.int64); cull = S.get(0x183c) == 1 and S.get(0x1830) == 0x405 and S.get(0x1834) == 0x900; room(X, Y, inv, cull, float(w1), float(h1), R, why); f = R / tol[inv].max(1); worst = min(worst, f.min()); T['wrong'] += int((f < .98).sum()); T['why%d' % 1] += int((why == 1).sum()); T['why2'] += int((why == 2).sum()); T['why4'] += int((why == 4).sum())
            i += 5; continue
        b = B[j] if j < len(B) else None
        if b is None or a[1:] != b[1:]: raise SystemExit('other command: old %x %s, new %s' % (a[0], a[1:], b))
        if a[1] == 'call':
            ad = a[2][0]
            if ad in S: S.update(S[ad]) if S[ad] else None
            else:
                tmp = {'C': {}}; p = ad
                while 1:
                    x = m.u(p)
                    if x == 0: p += 4; continue
                    if x == 0x20000: break
                    n = x >> 18 & 0x7ff; state(m, x, [int(z) for z in m.arr(p + 4, n)], tmp); p += 4 + 4 * n
                tmp.pop('C'); S[ad] = {k: v for k, v in tmp.items() if k in (0x1834, 0x183c, 0x1830)}; S.update(S[ad])
        elif type(a[1]) is int: state(m, a[1], a[2], S)
        i += 1; j += 1
    assert j == len(B), 'the new list goes on'; T['worst'] = worst; return T
START = None
def stack(ls):
    """lowest place above the filter that a run has changed (the local store starts with fixed random bytes)"""
    global START
    if START is None:
        q = msim.Script(); q.d(0, 0x40000); O, t, rc = msim.run('jsmo', [('-', 0x03f00000, 0x1000, 0)], q, 'r_start'); START = np.frombuffer(O[0][2], np.uint8)
    z = np.frombuffer(ls, np.uint8); lo = SYM['_end']; d = np.nonzero(z[lo:0x3ffd0] != START[lo:0x3ffd0])[0]; return lo + int(d[0])
SYM = {l.split()[2]: int(l.split()[0], 16) for l in open('@BO3@/build/wf2/models/v2/filt/filt.sym') if len(l.split()) == 3}
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == 'build':
        import mkjob; N = [x for x in A[1:] if x in JB] or list(JB); images(N)
        for n in N:
            for k in 'on': 
                if k == 'n' or 'old' in A or SUF: mkjob.make('j' + n + SUF + k, ['%shook/%s%s_%s.img@4000' % (H, n, SUF, k)] + ([BIN + '@27000'] if k == 'n' else []))
        sys.exit()
    m = Mem(A[0]); n = A[1]
    for kind in map(int, A[2:]):
        fds = [m.u(0xe0be58)]; fds.append({0x1a8ac80: 0x1997400, 0x1997400: 0x1a8ac80}[fds[0]])
        for fd in fds:
            try: Xo, b, mo, uo, lo, hd = job(m, n, kind, 'o', fd=fd)
            except SystemExit as e: print(A[0], n, kind, 'fd %x' % fd, 'the original does not run:', str(e)[-300:]); continue
            Xn, b, mn, un, ln, hd = job(m, n, kind, 'n', fd=fd); fr = m.u(fd + 0xda268); old = follow(m, b, mo, hd, fr); new = follow(m, b, mn, hd, fr); T = compare(m, old, new, b, mn)
            st = [stack(l) for l in (lo, ln)]
            f = JB[n]['flag']; assert lo[f:f + 16] == bytes(16), 'the flag is used by the game'; T['flag'] = ln[f:f + 16].hex(' ', 4); T['identical'] = bool((mo == mn).all())
            print('%s %s %d fd %x: original %.3f ms, %d transfers, memory %x; with filter %.3f ms, %d transfers, memory %x; deepest stack %x -> %x; %s' % (A[0], n, kind, fd, Xo[2] / 3.192e6, Xo[6], uo, Xn[2] / 3.192e6, Xn[6], un, st[0], st[1], dict(T)))
