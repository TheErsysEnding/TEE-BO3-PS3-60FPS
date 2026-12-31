"""bufuse.py rec: which buffers records the draws of each step use (by the address of the position stream), and how big the streams in main memory are"""
import sys, collections, bisect; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
from bufs import main, surfaces
from vfmt import attrs
def table(rec):
    m = Mem(rec); W = main(m); Q = surfaces(W); B = {}
    for s, b in Q:
        if int(W[b + 13]): B.setdefault(b, []).append(s)
    L = sorted((int(W[b + 13]), int(W[b + 2]), b) for b in B); return m, W, B, L
if __name__ == '__main__':
    rec = sys.argv[1]; m, W, B, L = table(rec); K = [l[0] for l in L]; z, R = load(rec)
    print(rec, 'records with streams', len(B), 'bytes of position streams main %d' % sum(l[1] for l in L if l[0] >> 31), 'chip %d' % sum(l[1] for l in L if not l[0] >> 31))
    USE = collections.defaultdict(lambda: collections.defaultdict(collections.Counter)); no = collections.defaultdict(collections.Counter)
    for i in range(len(z['step'])):
        if z['kind'][i] == 9 or not z['idx'][i]: continue
        st = int(z['step'][i]); r = R[i]; a = int(r[0x1680 >> 2]); j = bisect.bisect_right(K, a) - 1
        if j >= 0 and a < L[j][0] + max(L[j][1], 16): USE[st][L[j][2]]['draws'] += 1; USE[st][L[j][2]]['idx'] += int(z['idx'][i])
        else: no[st]['draws'] += 1; no[st]['idx'] += int(z['idx'][i])
    def sizes(b):
        w = [int(x) for x in W[b:b + 24]]; v = w[1]; o = collections.Counter(); o['0 ' + ('main' if w[13] >> 31 else 'chip')] = w[2]; o['i ' + ('main' if w[16] >> 31 else 'chip')] = 2 * w[4] if 0 else 0
        o['1 ' + ('main' if w[14] >> 31 else 'chip')] = w[3]; return o, w
    ALL = set()
    for st in sorted(USE):
        U = USE[st]; ALL |= set(U); print('step %2d %-22s records %4d draws %5d idx %7d | other draws %5d idx %7d | stream 0 in main: records %4d bytes %8d' % (st, NAMES[st] if st < len(NAMES) else '', len(U), sum(u['draws'] for u in U.values()), sum(u['idx'] for u in U.values()), no[st]['draws'], no[st]['idx'], sum(int(W[b + 13]) >> 31 for b in U), sum(int(W[b + 2]) for b in U if int(W[b + 13]) >> 31)))
    print('all steps together records', len(ALL), 'stream 0 main bytes', sum(int(W[b + 2]) for b in ALL if int(W[b + 13]) >> 31))
    S = USE[15]; print('largest records of step 15:')
    for b in sorted(S, key=lambda b: -S[b]['idx'])[:14]: print('  %x draws %3d idx %6d |' % (0x30000000 + 4 * b, S[b]['draws'], S[b]['idx']), ' '.join('%x' % int(v) for v in W[b:b + 18]))
    S = USE[16]; print('largest records of step 16:')
    for b in sorted(S, key=lambda b: -S[b]['idx'])[:10]: print('  %x draws %3d idx %6d |' % (0x30000000 + 4 * b, S[b]['draws'], S[b]['idx']), ' '.join('%x' % int(v) for v in W[b:b + 18]))
