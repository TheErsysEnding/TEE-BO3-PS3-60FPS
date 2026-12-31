"""ent.py snap list: the entries of the movable things of a lamp list with the words that have an effect marked (*), and what the comparison sees (.)"""
import sys; A = sys.argv[1:3]; sys.argv = ['x'] + A
exec(open('cover.py').read().split("un = [a for")[0])
fl = lambda x: struct.unpack('>f', struct.pack('>I', x))[0]
seen = set()
E = sorted({FB + 4 * (r32(key + 8 * k + 4) & 0xffff): r32(key + 8 * k, 2) + [k] for k in range(n) if r32(key + 8 * k) >> 20 & 15 in (5, 7)}.items())
for q, (e, (hi, lo, k)) in enumerate(E):
    nx = E[q + 1][0] if q + 1 < len(E) else e + 0x120; W = min((nx - e) // 4, 72); w = r32(e, W); print('key %d %08x %08x entry +%x (next after %x bytes)' % (k, hi, lo, e - FB, nx - e))
    for r in range(0, W, 9): print('      %3x: ' % (4 * r) + ' '.join('%08x%s%s' % (w[j], '*' if e + 4 * j in D and D[e + 4 * j][0] else ' ' if e + 4 * j in D else '-', '.' if e + 4 * j in C else ' ') for j in range(r, min(W, r + 9))))
