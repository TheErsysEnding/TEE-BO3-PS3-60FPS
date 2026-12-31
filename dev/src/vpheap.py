"""All vertex programs of the running game from the memory copies in build/heap: vpheap.py [list|dup|show addr]"""
import sys, struct, glob, os, collections, hashlib, re; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from vpdis import dec
KEY = bytes.fromhex('00081e9c0000000000000000')
def load():
    """{address: (list of 4-word instructions, constants {index: value}, end address)}"""
    F = sorted(glob.glob('@BO3@/build/heap/*.bin'), key=lambda p: int(os.path.basename(p)[:-4], 16)); D = []
    for p in F:
        a = int(os.path.basename(p)[:-4], 16); d = open(p, 'rb').read()
        if D and D[-1][0] + len(D[-1][1]) == a: D[-1][1] += d
        else: D.append([a, bytearray(d)])
    P = {}
    for a0, d in D:
        i = d.find(KEY)
        while i >= 0:
            r = parse(d, i); 
            if r: P[a0 + i] = r[:2] + (a0 + r[2],) + (bytes(d[i:r[2]]),)
            i = d.find(KEY, i + 4)
    return P
def parse(d, i):
    W = []; C = {}; n = 0
    while n < 400 and i + 4 <= len(d):
        n += 1; w, = struct.unpack_from('>I', d, i)
        if w == 0x20000: return ([tuple(W[k:k + 4]) for k in range(0, len(W) // 4 * 4, 4)], C, i + 4)
        if w & 3 or w >> 29: return None
        c = w >> 18 & 0x7ff; me = w & 0xfffc; V = struct.unpack_from('>%dI' % c, d, i + 4) if i + 4 + 4 * c <= len(d) else (); i += 4 + 4 * c
        if 0xb80 <= me < 0xc00: W += V
        elif me == 0x1efc:
            for k, v in enumerate(V[1:]): C[V[0] * 4 + k] = v
    return None
def norm(p):
    """program text with registers numbered in order of first use"""
    R = {}; O = []
    for w in p: O.append(re.sub(r'\bR(\d+)', lambda m: 'r%d' % R.setdefault(m.group(1), len(R)), dec(w)[0]))
    return O
if __name__ == '__main__':
    P = load(); print(len(P), 'Vertexprogramme,', len({q[3] for q in P.values()}), 'verschiedene'); T = {a: q for a, q in P.items() if any(w[1] >> 22 & 31 == 25 for w in q[0])}
    U = {}; [U.setdefault(q[3], []).append(a) for a, q in T.items()]; print(len(T), 'mit Texturzugriff,', len(U), 'verschiedene')
    C = collections.Counter(); X = {}
    for b, A in U.items():
        p = T[A[0]][0]; n = sum(1 for w in p if w[1] >> 22 & 31 == 25); last = max(i for i, w in enumerate(p) if w[1] >> 22 & 31 == 25); N = norm(p); k = hashlib.sha1('\n'.join(N[:last + 1]).encode()).hexdigest()[:8]; C[(k, n, last)] += 1; X.setdefault((k, n, last), []).append((A[0], len(p)))
    for k, n in C.most_common(): print('%3d Programme: Muster %s, %d TXL, letzter bei %d, Laengen %s' % (n, k[0], k[1], k[2], sorted(l for a, l in X[k])[:12]), '%x' % X[k][0][0])
