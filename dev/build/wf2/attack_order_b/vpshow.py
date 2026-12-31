"""vpshow.py rec step no : vertex program of one draw of a recording as text (uses the recording reader of order/rd.py)"""
import sys, struct; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/build/wf2/order'); sys.argv = ['x']
sys.stdout.reconfigure(encoding='utf8', errors='replace')
import rd; from rd import D
src = open('@BO3@/src/vpdis.py', encoding='utf8').read().split('def programs(')[0].replace('from cmdscan import *', ''); exec(src)
def block(m, a):
    """words of the command list at a up to its return"""
    W = []
    while 1:
        w = m.u(a); a += 4; W.append(w)
        if w == 0x20000: return W
        n = w >> 18 & 0x7ff
        for i in range(n): W.append(m.u(a)); a += 4
def prog(m, a):
    W = block(m, a); i = 0; P = {}; slot = None; C = []; O = []
    while i < len(W):
        w = W[i]; n = w >> 18 & 0x7ff
        if w == 0x20000: break
        me = w & 0x1ffc; V = W[i + 1:i + 1 + n]; i += 1 + n
        if me == 0x1e9c: slot = V[0]; O.append(('slot', V))
        elif me == 0x1efc: C.append((V[0], V[1:]))
        elif 0xb80 <= me < 0xc00:
            for k in range(0, n, 4): P[slot] = V[k:k + 4]; slot += 1
        else: O.append((hex(me), [hex(v) for v in V]))
    return P, C, O
if __name__ == '__main__':
    rec, st, no = ARG[0], int(ARG[1]), int(ARG[2]); m, L = rd.load(rec); d = [d for d in L if isinstance(d, rd.D) and d.step == st and d.no == no][0]
    P, C, O = prog(m, d.vp); print('program at %x, %d instructions, state %s' % (d.vp, len(P), O)); print('constants', [(c, [round(struct.unpack('>f', struct.pack('>I', v))[0], 5) for v in V]) for c, V in C])
    print({hex(k): hex(v) for k, v in d.G.items()})
    for s in sorted(P):
        t, e = dec(P[s]); print('%3d %s%s' % (s, t, '   END' if e else ''))
