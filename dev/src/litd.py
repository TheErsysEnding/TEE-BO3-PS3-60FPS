"""Which parts are drawn more than once in one step, with their states: litd.py name [step]"""
import sys, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from cmddraw import *
from vpheap import load
P = load(); BONE = {a for a, q in P.items() if any(w[1] >> 22 & 31 == 25 for w in q[0])}
def vp(d):
    for e in d['ext']:
        t = e if e >= 0x30000000 else e + 0x30000000
        for k in (0, 16, 32):
            if t - k in P: return t - k
def key(d): g = d['G'].get; return (g(0x181c, 0), d.get('first'), d['n'], g(0x1680, 0))
if __name__ == '__main__':
    m = Mem(sys.argv[1]); step = int(sys.argv[2]) if len(sys.argv) > 2 else 17; L = list(draws(m, step)); C = collections.defaultdict(list); Z = collections.Counter(); T = collections.Counter(); last = None
    for i, d in enumerate(L):
        g = d['G'].get; v = vp(d); last = v or last; d['vp'] = v or last; s = ('%x' % g(0xa6c, 0), g(0xa70), g(0xa74), g(0x304), '%x' % (g(0x1d60, 0) & 0xffff), g(0x310), '%x' % g(0x314, 0), '%x' % g(0x318, 0), 'fig' if d['vp'] in BONE else 'starr'); d['s'] = s
        Z[s] += 1; T[s] += d['n'] // 3; C[key(d)].append(i)
    print(NAMES[step], len(L), 'Aufrufe,', sum(d['n'] for d in L) // 3, 'Dreiecke'); print('(Tiefenfunktion, Tiefe schreiben, Tiefentest, Alphatest, Shader, Mischen, Quelle, Ziel, Art): Aufrufe, Dreiecke')
    for s, n in Z.most_common(): print('  ', s, n, T[s])
    D = collections.Counter(len(v) for v in C.values()); print('gleiches Teil wie oft gezeichnet:', dict(D))
    H = collections.Counter(tuple(L[i]['s'] for i in v) for v in C.values() if len(v) > 1)
    for h, n in H.most_common(8): print(n, 'mal:', h)
