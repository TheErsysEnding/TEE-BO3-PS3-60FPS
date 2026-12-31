"""places.py: every read place that goes through the lines: which memory does it read, is that memory ever written (main in this picture, SPE figure jobs), does its content differ between the two snapshots?"""
import sys, collections, bisect; import numpy as np; from pic import *; import mmap
from sl import load
T = load('entity_offload_spu'); FN = sorted({int(T[a][1].split(',')[-1], 16) for a in T if T[a][0] == 'brsl'}); fn = lambda a: FN[bisect.bisect_right(FN, a) - 1]
S = ['fire', 'r20c']; ma = {s: pic(s, nuge=0) for s in S}; HIT = {s: np.load(H + 'hit_%s.npy' % s) for s in S}; MW = {}; SW = {}
for s in S:
    L = np.load(H + 'mainwr_%s.npy' % s); w = L[(L['mw'] != 0)]; MW[s] = {0: set((w['a'][w['ph'] == 1] >> 5).tolist()), 1: set((w['a'][w['ph'] == 2] >> 5).tolist())}; MW[s, 'w'] = {1: set(w['a'][w['ph'] == 2].tolist()), 0: set(w['a'][w['ph'] == 1].tolist())}
    d = np.fromfile(H + 'dma_%s.bin' % s, '<u4').reshape(-1, 8); p = d[((d[:, 0] & 0xf8) == 0x20)]; x = set()
    for r in p: x.update(range(int(r[2]) >> 7, int(r[2]) + int(r[3]) + 127 >> 7))
    at = d[np.isin(d[:, 0], (0xb4, 0xb0, 0xb8))]; SW[s] = x; SW[s, 'at'] = set((at[:, 2] >> 7).tolist())
pl = collections.defaultdict(lambda: collections.defaultdict(set)); n = collections.Counter()
for s in S:
    for j, r, a, k in HIT[s].tolist():
        n[r] += 1
        for x in range(a >> 2, (a + k + 3) >> 2): pl[r][s].add(x)
def rd(s, x): return ma[s].r32(x * 4)
kinds = collections.defaultdict(list)
if __name__ == '__main__':
    for r in sorted(pl):
        o = []; W = {s: pl[r][s] for s in S}; both = W['fire'] | W['r20c']
        try: df = sum(1 for x in both if rd('fire', x) != rd('r20c', x))
        except Exception as e: df = -1
        reg = collections.Counter(x * 4 >> 16 for x in both); lm = {s: len({x >> 5 for x in W[s]} & MW[s][1]) for s in S}; l0 = {s: len({x >> 5 for x in W[s]} & MW[s][0]) for s in S}; ls = {s: len({x >> 5 for x in W[s]} & SW[s]) for s in S}; la = {s: len({x >> 5 for x in W[s]} & SW[s, 'at']) for s in S}; wm = {s: len(W[s] & MW[s, 'w'][1]) for s in S}; w0 = {s: len(W[s] & MW[s, 'w'][0]) for s in S}
        print('%5x in %5x reads %5d words %5d differ %4d | main writes before: lines %s words %s, during: lines %s words %s | jobs put lines %s atomics %s | %s' % (r, fn(r), n[r], len(both), df, '/'.join(str(l0[s]) for s in S), '/'.join(str(w0[s]) for s in S), '/'.join(str(lm[s]) for s in S), '/'.join(str(wm[s]) for s in S), '/'.join(str(ls[s]) for s in S), '/'.join(str(la[s]) for s in S), ' '.join('%x:%d' % (a, c) for a, c in reg.most_common(7)) + (' +%d' % (len(reg) - 7) if len(reg) > 7 else '')))
