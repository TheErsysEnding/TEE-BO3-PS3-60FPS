"""seqs.py rec step: which command sequences stand between two draws, how often"""
from lists import *; rec, st = sys.argv[1], int(sys.argv[2]); m, R, g = lists(rec); L = max(R, key=lambda L: L['steps'].get(st, 0)); K = collections.Counter(); cur = []
for s, b in L['spans']:
    W = m.arr(s, b // 4, '>u4'); i = 0
    while i < len(W):
        w = int(W[i])
        if w == 0x41714: K[' '.join(cur)] += 1; cur = []; i += 10 + (int(W[i + 7]) >> 18 & 0x7ff); continue
        if w == 0:
            k = 1
            while i + k < len(W) and W[i + k] == 0: k += 1
            cur.append('0x%d@%d' % (k, (s + 4 * i) & 15)); i += k; continue
        if w & 0xa0030003: cur.append('call'); i += 1; continue
        c = w >> 18 & 0x7ff; me = w & 0x1ffc; cur.append('%x%s' % (me, '.%d' % W[i + 1] if me == 0x1efc else '')); i += 1 + c
print(len(K), 'different'); 
for k, n in K.most_common(24): print(n, '|', k[:230])
