"""blocks of vertex programs that no entry of the pool points to: who are they, does anybody draw with them?"""
import sys, struct, collections, json; sys.path.insert(0, '@BO3@/build/wf2/fpload'); sys.stdout.reconfigure(encoding='utf8')
from dump import *
D = '@BO3@/build/wf2/attack_vp/'
S = Snap('r20c'); d = open(D + 'v19.bin', 'rb').read(); n, = struct.unpack_from('<I', d); k = 4; B = {}
for _ in range(n): a, nw = struct.unpack_from('<2I', d, k); B[a] = struct.unpack_from('<%dI' % nw, d, k + 8); k += 8 + 4 * nw
e = [int(x) for x in S.words(0x14f2780 + 24 * 8, 6)]; free = set(); f = e[5]
while f: free.add(f); f = S.u32(f)
own = {}
for i in range(e[2]):
    p = e[0] + 16 * i
    if p not in free: own[S.u32(p + 4) + 16] = p
dr = json.load(open(D + 'drawn.json')); drawn = collections.defaultdict(list)
for q, v in dr.items():
    for a in v: drawn[int(a, 16)].append(q.split('/')[-2] if '/' in q else q)
same = collections.defaultdict(list)
for a, w in B.items(): same[w].append(a)
for a in sorted(set(B) - set(own)):
    near = [S.u32(a - 16 + 4 * j) for j in range(4)]; twin = [x for x in same[B[a]] if x != a]
    print('%x' % a, 'figure' if B[a][5] >> 27 == 17 else '-', len(B[a]), 'words, drawn in', drawn.get(a), 'same program at', ['%x%s' % (x, '' if x in own else '(no entry)') for x in twin])
print('drawn programs without an entry:', [hex(a) for a in drawn if a in B and a not in own]); print('drawn programs outside my list:', [hex(a) for a in drawn if a not in B][:12])
# stale records: search main memory for words that point to these blocks (block address - 16)
import numpy as np
want = {a - 16: a for a in set(B) - set(own)}
hits = collections.defaultdict(list)
for base in range(0x30000000, 0x3a000000, 0x1000000):
    try: w = np.frombuffer(S.rd(base, 0x1000000), '>u4')
    except Exception: continue
    m = np.isin(w, np.array(list(want), dtype=np.uint32))
    for j in np.nonzero(m)[0]: hits[want[int(w[j])]].append(base + 4 * int(j))
for lo, n in ((0x13ba160, 500 * 16), (0x14f0000, 0x10000)):
    w = np.frombuffer(S.rd(lo, n), '>u4'); m = np.isin(w, np.array(list(want), dtype=np.uint32))
    for j in np.nonzero(m)[0]: hits[want[int(w[j])]].append(lo + 4 * int(j))
print('words that point to them:', {hex(a): [hex(x) for x in v[:4]] for a, v in hits.items()})
