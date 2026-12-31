"""cost.py: time of the drawing thread at the place of the four lamps (cost model of the interpreter: 'game' = second thread of the core busy, 'alone'), caches cold at the start of every picture"""
from world import *
import collections
def main():
    for sn in ('r20', 'fire'):
        w = World(sn); m = w.m
        for K in ('game', 'alone'):
            m.costs(K)
            def warmcalls():
                pass
            def run(on, n=40, hook=True, ch=None, other='begun'):
                w.fresh(on, hook=hook); m.option('mode', 2); T = []; X = []
                for k in range(n):
                    if ch: ch(k)
                    m.option('coldcache'); r0 = m.r32(WK, 8); x = w.pic(other=other); r1 = m.r32(WK, 8); T.append(w.r.cyc / 3192.); X.append((len(x), r1[6] - r0[6], r1[5] - r0[5]))
                m.option('mode', 0); return T, X
            T, X = run(0, hook=False); g = sum(T) / len(T); T, X = run(0); o = sum(T) / len(T)
            T, X = run(2, 60); print(sn, K, 'us per picture: game %.1f, hook with switch 0 %.1f | start: pictures 1 to 6:' % (g, o), ' '.join('%.1f(%d drawn, %d lists read)' % (t, a, b) for t, (a, b, c) in zip(T[:6], X)))
            q = collections.defaultdict(list); [q[(a, b, c)].append(t) for t, (a, b, c) in list(zip(T, X))[8:]]; print('     kept, 52 pictures: mean %.1f, highest %.1f;' % (sum(T[8:]) / len(T[8:]), max(T[8:])), ', '.join('%d lists read, %d compared: %.1f' % (k[1], k[2], sum(v) / len(v)) for k, v in sorted(q.items())))
            # everything moves in every picture: a switch word of every lamp record is changed (all of it is compared, nothing is ever saved)
            def ch(k):
                for b in w.b:
                    for i in range(4): m.w32(b.d + 0xf1140 + 464 * i + 0x44, 0x1000 + k)
            T, X = run(2, 90, ch=ch); q = collections.defaultdict(list); [q[X[k][2]].append(T[k]) for k in range(18, 90)]; assert all(a == 4 for a, _, _ in X); print('     never saves anything (all four lamps change in every picture), 72 pictures: mean %.1f, highest %.1f, lists read %d;' % (sum(T[18:]) / 72, max(T[18:]), sum(b for _, b, _ in X[18:])), ', '.join('%d compared: %.1f (%d x)' % (k, sum(v) / len(v), len(v)) for k, v in sorted(q.items())))
        m.close()
main()
