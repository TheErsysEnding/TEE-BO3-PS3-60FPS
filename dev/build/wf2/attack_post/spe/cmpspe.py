"""cmpspe.py snap lists nameA nameB...: own comparison of the command lists written by the SPE job (independent of shadow/cmprun.py)
walks the list like the chip; every triangle gets (hash of all registers + constants, address of its three indices); compares sequence and order"""
import sys, struct, hashlib; sys.path.insert(0, '@BO3@/build/wf2/fpload')
from snapmem import Snap
S = Snap(sys.argv[1]); P = '@BO3@/build/wf2/attack_post/spe/'
def run(name, t):
    d = open(P + '%s%d.bin' % (name, t), 'rb').read(); M = {}; o = 0
    while o < len(d):
        a, n = struct.unpack_from('>2I', d, o); b = d[o + 8:o + 8 + n]; o += 8 + n
        for i in range(0, n - 3, 4): M[a + i] = struct.unpack_from('>I', b, i)[0]
    def u(a): return M[a] if a in M else int(S.u32(a))
    a = int(S.u32(int(S.u32(0xe0be58)) + 0xda2d0 + 128 + 48 * t + 8)); G = {}; C = {}; ld = 0; ret = []; R = []; nd = 0; words = 0; big = 0; cur = None; h = None; calls = 0; hist = []
    for _ in range(4000000):
        w = u(a)
        if w & 0xe0000003 == 0x20000000 and 0x30000000 + (w & 0x1ffffffc) == a: break
        if not w >> 18 & 0x7ff and w not in (0x20000,) and not w & 3 and w & 0xe0000000 != 0x20000000: a += 4; continue
        if w & 0xe0000003 == 0x20000000: a = 0x30000000 + (w & 0x1ffffffc); continue
        if w & 3 == 1: a = 0x30000000 + (w & ~3); continue
        if w & 3 == 2: G['call'] = w; calls += 1; a += 4; h = None; continue   # small lists of the game (programs): the address is the state
        if w == 0x20000: break
        n = w >> 18 & 0x7ff; me = w & 0xfffc; ni = w >> 30 & 1; words += 1 + n
        for i in range(n):
            v = u(a + 4 + 4 * i); r = me if ni else me + 4 * i
            if me == 0x1efc:
                if i == 0: ld = 4 * v
                else: C[ld] = v; ld += 1; h = None
                continue
            if r == 0x1808:
                if v: cur = []; prim = v
                else:
                    nd += 1; k = sum(c for f, c in cur); big = max(big, k); hist.append((k, G.get(0x181c), G.get('call')))
                    if h is None: h = hashlib.md5(repr((sorted((str(x), y) for x, y in G.items() if x not in (0x181c, 0x1714, 0x100)), sorted(C.items()))).encode()).digest()
                    x = G[0x181c]
                    for f, c in cur: R.append((h, prim, x + 2 * f, c))
                continue
            if r == 0x1824: cur.append((v & 0xffffff, (v >> 24) + 1)); continue
            if r in (0x1800, 0x17c8, 0x17cc, 0x1e98): R.append((b'event%x' % r, v, 0, 0))        # pixel counters and conditions: their place in the order counts
            if G.get(r) != v: G[r] = v; h = h if r in (0x181c, 0x1714, 0x100) else None
        a += 4 + 4 * n
    F = []
    for q in R:
        if F and F[-1][:2] == q[:2] and F[-1][2] + 2 * F[-1][3] == q[2]: F[-1] = (F[-1][0], F[-1][1], F[-1][2], F[-1][3] + q[3])
        else: F.append(q)
    return F, nd, words, calls, big, hex(a), hist
if __name__ == '__main__':
    N = sys.argv[3:]
    for t in [int(x) for x in sys.argv[2].split(',')]:
        A = run(N[0], t)
        for n in N[1:]:
            B = run(n, t); same = A[0] == B[0]
            print('list %d %s / %s: draws %d -> %d, words %d -> %d, calls %d/%d, counters and conditions %d/%d, indices %d/%d, largest draw %d -> %d indices, end %s %s: %s' % (t, N[0], n, A[1], B[1], A[2], B[2], A[3], B[3], sum(x[0][:5] == b'event' for x in A[0]), sum(x[0][:5] == b'event' for x in B[0]), sum(x[3] for x in A[0]), sum(x[3] for x in B[0]), A[4], B[4], A[5], B[5], 'SAME' if same else 'DIFFERENT'))
