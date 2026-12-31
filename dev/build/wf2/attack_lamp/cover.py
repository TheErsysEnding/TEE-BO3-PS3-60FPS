"""cover.py snap list: words that change a lamp list and that the comparison of the author (look() in keep.c, 01:51) does not see, by structure; picture block: relative to the entry of the thing"""
import sys, os, struct, collections; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import mmap
sn, t = sys.argv[1], int(sys.argv[2]); FB = {'r20': 0x1997400, 'fire': 0x1a8ac80}[sn]; VIEW = {'r20': 0x1b7ef40, 'fire': 0x1b7e510}[sn]
f = open('@BO3@/logs/snap/%s/mem.bin' % sn, 'rb'); mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
def r32(a, n=1): o = a - 0x10000 + 72 if a < 0x10000000 else a - 0x30000000 + 52232288; v = struct.unpack_from('>%dI' % n, mm, o); return v[0] if n == 1 else list(v)
D = {}
for l in open('dep/dep_%s_%d.txt' % (sn, t)):
    q = l.split()
    if len(q) == 5 and q[3] in '012': D[int(q[0], 16)] = (int(q[3]), int(q[1], 16), int(q[2], 16))
I = r32(VIEW + 1904); rec = I + 48 * t; key, n = r32(rec, 2); C = {rec + 4 * k for k in (1, 2, 4, 5, 6, 7)}; own = {}
lamp = FB + 0xf1140 + 464 * (t - 25); C |= {lamp + 4 * k for k in range(116) if k != 0x194 // 4}
for k in range(n):
    a = key + 8 * k; hi, lo = r32(a, 2); C |= {a, a + 4}; m = hi >> 20 & 15; own[a] = ('key', 0, m); own[a + 4] = ('key', 4, m)
    if m in (5, 7):
        e = FB + 4 * (lo & 0xffff)
        for j in range(28): own.setdefault(e + 4 * j, ('entry kind %d' % m, 4 * j, k))
        C |= {e + 4 * j for j in ((0, 1, 9, 10, 11, 12, 13, 14, 15, 16, 17) if m == 5 else (0, 1, 3))}
    elif m in (0, 3):
        e = FB + 0x44000 + 4 * lo; j = r32(e); nw = 1 + (m == 3) + (j + 1) // 2
        for q in range(nw): own.setdefault(e + 4 * q, ('entry kind %d' % m, min(4 * q, 8), k)); C.add(e + 4 * q)
for j in range(116): own[lamp + 4 * j] = ('lamp', 4 * j, 0)
for j in range(12): own[rec + 4 * j] = ('list record', 4 * j, 0)
un = [a for a, d in D.items() if d[0] and a not in C]; print(sn, t, '%d keys, tested words %d, with an effect %d, of them not seen by the comparison %d' % (n, len(D), sum(d[0] > 0 for d in D.values()), len(un)), 'kinds', dict(collections.Counter(r32(key + 8 * k) >> 20 & 15 for k in range(n))))
G = collections.defaultdict(lambda: collections.defaultdict(list))
for a in un:
    if a in own: w = own[a]; G[w[0]][w[1]].append((D[a][0], a))
    elif FB <= a < FB + 0xf3880: G['picture block'][a - FB].append((D[a][0], a))
for s in G: print('  ', s, ' '.join('+%x: %d change / %d end;' % (o, sum(x[0] == 1 for x in L), sum(x[0] == 2 for x in L)) for o, L in sorted(G[s].items())))
print('   lamp record, words with an effect:', ' '.join('%x' % (a - lamp) for a in sorted(D) if lamp <= a < lamp + 464 and D[a][0])); print('   list record, words with an effect:', ' '.join('%x' % (a - rec) for a in sorted(D) if rec <= a < rec + 48 and D[a][0]))
S = [a for a in un if a not in own and not FB <= a < FB + 0xf3880]
if len(sys.argv) > 3:
    last = 0
    for a in sorted(S):
        if a - last > 32: print()
        last = a; print('%x[%d]=%08x' % (a, D[a][0], D[a][1]), end=' ')
    print()
