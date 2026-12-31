"""list19.py record: all draws of list 19 with everything the job needs"""
import sys; from job import *
def draws(m, h):
    """yields dict per draw: a = address of the word 1808 v, b = address behind 1808 0, r = registers (list of 2048, None = not written in this list), c = constants (512 x None/4 words), vp = address of the called block, rng = [(first, count)], slots"""
    a = h + 0x80; r = [None] * 2048; c = [None] * 512; ret = 0; vp = 0; rng = []; beg = 0; pend = 0; prog = {}; n = 0; draw = None; start = None; words = 0; calls = collections.Counter()
    while 1:
        w = m.u(a)
        if w is None: raise SystemExit('missing %x' % a)
        words += 1
        if w & 0xe0000003 == 0x20000000:
            t = IO + (w & 0x1ffffffc)
            if t == h + 0x10: return
            a = t; continue
        if w & 3 == 2: ret = a + 4; a = IO + (w & 0x1ffffffc); blk = a; calls[a] += 1; continue
        if w == 0x20000: a = ret; ret = 0; continue
        k = w >> 18 & 0x7ff; x = w >> 2 & 0x7ff; me = w & 0x1ffc; ni = w >> 30 & 1
        if not k: a += 4; continue
        V = m.words(a + 4, k); at = a; a += 4 + 4 * k
        if me == 0x1efc:
            p = V[0]
            for i in range((k - 1) >> 2): c[p + i] = V[1 + 4 * i:5 + 4 * i]
        elif me == 0x1e9c:
            pend = V[0]
            if ret: vp = blk
            if k == 2: start = V[1]
        elif 0xb80 <= me < 0xc00: prog[pend] = 1; pend += k >> 2
        elif me == 0x1824: rng += [(v & 0xffffff, (v >> 24) + 1) for v in V]
        elif me == 0x1808:
            if V[0]: beg = at; rng = []; prim = V[0]
            else: yield dict(a=beg, b=a, r=r, c=c, vp=vp, rng=rng, prim=prim, n=n, inblk=ret, start=start); n += 1
        elif not ni:
            for i in range(k): r[x + i] = V[i]
        else: r[x] = V[-1]
if __name__ == '__main__':
    rec = sys.argv[1]; m = Mem(rec); H = heads(m, POOL[rec], USED[rec]); print({k: hex(v) for k, v in H.items()}); C = collections.Counter(); S = collections.Counter()
    for d in draws(m, H[19]):
        r = d['r']; g = lambda x: r[x >> 2]; h_ = lambda x: 'None' if g(x) is None else '%x' % g(x); rg = d['rng']; tri = sum(n for _, n in rg) // 3
        C['fmt0 ' + h_(0x1740) + ' prim %d' % d['prim'] + ' idx ' + h_(0x1820)] += 1; S[(h_(0x310), h_(0x314), h_(0x318), h_(0x320), h_(0x324))] += tri; C['depth write ' + h_(0xa70) + ' stencil ' + h_(0x328) + ' ' + h_(0x344) + ' alpha test ' + h_(0x304)] += 1
        C['vp %x start %s' % (d['vp'], d['start'])] += 1; C['tex0 filter ' + h_(0x1a14) + ' ctl ' + h_(0x1a0c) + ' wrap ' + h_(0x1a08) + ' swz ' + h_(0x1a10)] += 1; C['fmt3 %s 8 %s 9 %s mask %s %s 183c %s 1738 %s 173c %s 1fc0 %s' % tuple(h_(x) for x in (0x174c, 0x1760, 0x1764, 0x1ff0, 0x1ff4, 0x183c, 0x1738, 0x173c, 0x1fc0))] += 1
        C['ranges in one draw %d' % len(rg)] += 1; C['contiguous %s' % all(rg[i][0] + rg[i][1] == rg[i + 1][0] for i in range(len(rg) - 1))] += 1; C['first %% 6 = %d count %% 6 = %d' % (rg[0][0] % 6, sum(n for _, n in rg) % 6)] += 1; C['181c %s' % h_(0x181c)] += 1; C['1680 %s' % h_(0x1680)] += 1; C['fp loc %d' % (g(0x8e4) & 3)] += 1
        C['units ' + ' '.join('%d' % u for u in range(16) if (g(0x1a0c + 32 * u) or 0) >> 31)] += 1
    for k, v in sorted(C.items()): print(v, k)
    for k, v in S.items(): print(v, 'triangles blend', k)
