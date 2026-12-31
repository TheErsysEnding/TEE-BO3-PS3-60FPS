"""Object matrix c[376..379] of every draw with a figure program, in recorded pictures: objmat.py name ..."""
import sys, collections, struct; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from cmdscan import *; from vpheap import load
P = load(); BONE = {a for a, q in P.items() if any(w[1] >> 22 & 31 == 25 for w in q[0])}; f = lambda v: struct.unpack('>f', struct.pack('>I', v))[0]; ALL = sorted(P)
def run(name):
    m = Mem(name); H = frame_start(m); R = [(s, sum(c['words'] for c in scan(m, s)[0].values())) for s in H]; start = max(R, key=lambda r: r[1])[0]
    base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []; C = {}; idx = 0; vp = None; S = collections.defaultdict(collections.Counter); br = 0
    for a, me, V in walk(m, start):
        if isinstance(me, str): break
        if me == 0x20000:
            t = V[0] if V[0] >= 0x30000000 else V[0] + 0x30000000
            for k in (0, 16, 32):
                if t - k in P: vp = t - k
            continue
        if me == 0x20001: continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k == 3: break
                else: st.append(k >> 1)
            continue
        if me == 0x1efc: idx = V[0] * 4; V2 = V[1:]; [C.__setitem__(idx + i, v) for i, v in enumerate(V2)]; continue
        for i, v in enumerate(V):
            x = me if non else me + 4 * i
            if x == 0x1ff8: br = v
            if x == 0x1808 and v and st: S[st[-1], vp in BONE, br >> 1 & 1][tuple(C.get(4 * 376 + k, 0) for k in range(16))] += 1
    return S
if __name__ == '__main__':
    I = tuple([0x3f800000, 0, 0, 0, 0, 0x3f800000, 0, 0, 0, 0, 0x3f800000, 0, 0, 0, 0, 0x3f800000])
    for n in sys.argv[1:]:
        for k, c in sorted(run(n).items()):
            if k[1] or k[2]: print(n, 'Schritt %d Figurenprogramm %s Knochen aus Konstanten %d:' % k, 'Einheitsmatrix', c[I], 'andere', sum(c.values()) - c[I], [['%.4g' % f(v) for v in x] for x, _ in c.most_common(3) if x != I][:2])
