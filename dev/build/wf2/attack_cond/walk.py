"""walk.py: my own reader of the recordings: every draw with the state that matters for counters / conditions, every counter event; cached in w_<rec>.pkl
draw = dict(step, d (number in the step), n (order), idx ((address, count), ...), st {register: value}, mat (c376..c379 bytes), vpos (VTX0 offset), c (all constants 372..383), cond)
events = list of (order of the next draw, kind, value): clear, report, cond, en"""
import sys, os, pickle, struct, numpy as np
sys.path.insert(0, '@BO3@/build/wf2/sim'); H0 = '@BO3@/build/wf2/attack_cond/'
REG = [0x304, 0x308, 0x30c, 0x310, 0x314, 0x318, 0x320, 0x324, 0x328, 0x32c, 0x330, 0x334, 0x338, 0x33c, 0x340, 0x344, 0x348, 0x380, 0x384, 0x388, 0x394, 0x398, 0x8c0, 0x8c4, 0x8e4, 0xa00, 0xa04, 0xa20, 0xa24, 0xa28, 0xa2c, 0xa30, 0xa34, 0xa38, 0xa3c, 0xa60, 0xa64, 0xa68, 0xa6c, 0xa70, 0xa74, 0xa78, 0xa7c, 0x1478, 0x17cc, 0x1d60, 0x1d78, 0x1d7c, 0x1d84, 0x1d80, 0x1ea0, 0x1ea4, 0x1ea8, 0x1eac, 0x1830, 0x1834, 0x183c, 0x200, 0x204, 0x208, 0x20c, 0x210, 0x214, 0x22c, 0x220, 0x1fec, 0x1ff4, 0x1ff0, 0x3b0, 0x1e94, 0x181c, 0x1820, 0x1680, 0x1738, 0x173c]
RS = set(REG)
def load(name):
    p = H0 + 'w_%s.pkl' % name
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    import recfile
    F = recfile.Rec(name); H = F.H; b, l, o = [r for r in F.reg if r[0] == 0x30000000][0]; W = np.memmap(F.path, dtype='>u4', mode='r', offset=o, shape=(l // 4,))
    a = F.start(); base = H[14] + H[15] * 96; ret = []; S = []; R = {}; C = {}; n = 0; dr = {}; idx = []; L = []; E = []; k = 0; cur = None; V98 = None; clears = []; vload = 0
    while n < 4000000:
        n += 1
        if a == H[2]: break
        w = int(W[(a - b) >> 2])
        if w & 0xe0000003 == 0x20000000 or w & 3 == 1: a = b + (w & (0x1ffffffc if w & 3 != 1 else 0xfffffffc)); continue
        if w & 3 == 2: ret.append(a + 4); a = b + (w & 0x1ffffffc); continue
        if w == 0x20000: a = ret.pop(); continue
        c = w >> 18 & 0x7ff; ni = w >> 30 & 1; me = w & 0xfffc
        if me == 0x1efc:
            i0 = int(W[(a - b + 4) >> 2]); d = W[(a - b + 8) >> 2:(a - b + 4 + 4 * c) >> 2]
            for q in range(0, c - 1, 4): C[i0 + q // 4] = d[q:q + 4].tobytes()
            a += 4 + 4 * c; continue
        for i in range(c):
            x = me if ni else me + 4 * i; v = int(W[(a - b + 4 + 4 * i) >> 2])
            if x == 0x1800:
                q = (v >> 4 & 0xfffff) - base
                if 0 <= q < 96:
                    if q & 1: S = S[:-1] if S and S[-1] == q >> 1 else S
                    else: S.append(q >> 1); dr[q >> 1] = 0
                else: E.append((len(L), 'report', v, S[-1] if S else -1, a))
            elif x == 0x17c8: E.append((len(L), 'clear', v, S[-1] if S else -1, a))
            elif x == 0x17cc: E.append((len(L), 'en', v, S[-1] if S else -1, a)); R[x] = v
            elif x == 0x1e98: E.append((len(L), 'cond', v, S[-1] if S else -1, a)); V98 = v
            elif x == 0x1d94: clears.append((len(L), v, S[-1] if S else -1, a, R.get(0x210), R.get(0x214), R.get(0x200), R.get(0x204), R.get(0x208), R.get(0x20c), R.get(0x22c), R.get(0x220), R.get(0x8c0), R.get(0x8c4), R.get(0x1d8c), R.get(0x1d90), R.get(0x324), V98)); E.append((len(L), 'CLEAR', v, S[-1] if S else -1, a))
            elif x in (0x234, 0x1438, 0x110, 0x1a8, 0x1804, 0x64, 0x68, 0x6c, 0x1d6c, 0x1d70, 0x1d74): E.append((len(L), '%x' % x, v, S[-1] if S else -1, a)); R[x] = v
            elif x == 0x1808:
                if v: idx = []; prim = v
                else:
                    s = S[-1] if S else -1
                    L.append(dict(step=s, d=dr.get(s, 0), n=len(L), idx=tuple(idx), st={r: R[r] for r in REG if r in R}, mat=tuple(C.get(376 + q, b'') for q in range(4)), pos=(R.get(0x1680), R.get(0x1740)), vp=R.get(0x1ea0), cond=V98, prim=prim, a=a, c={q: C[q] for q in range(372, 400) if q in C})); dr[s] = dr.get(s, 0) + 1
            elif x == 0x1824: idx.append((v & 0xffffff, (v >> 24) + 1))
            elif x == 0x1814: idx.append((-1 - (v & 0xffffff), (v >> 24) + 1))
            else: R[x] = v
        a += 4 + 4 * c
    T = dict(draws=L, events=E, clears=clears, H=H, end=hex(a), cmds=n); pickle.dump(T, open(p, 'wb')); return T
if __name__ == '__main__':
    import collections
    for name in sys.argv[1:]:
        T = load(name); print(name, 'draws', len(T['draws']), 'events', collections.Counter((e[1], e[3]) for e in T['events'])); print('steps', collections.Counter(d['step'] for d in T['draws']))
