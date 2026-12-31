"""which cut of the effects into jobs is the best?  real time per effect (fxone.pkl), SPEs become free at the times of the replay"""
import pickle, heapq
O = pickle.load(open('@BO3@/build/wf1/r2_waitdraw/sim/fxone.pkl', 'rb')); BASE = 7.4; OVER = 10.0
def sched(jobs, free):
    h = [x * 1000 for x in free]; heapq.heapify(h); e = 0
    for d in jobs: t = heapq.heappop(h) + d + BASE + OVER; heapq.heappush(h, t); e = max(e, t)
    return e / 1000
for sn, free in (('fire', (2.19, 2.21, 2.21, 2.32, 2.78, 2.98)), ('r20c', (1.9, 1.95, 2.0, 2.1, 2.2, 3.0))):
    q = O[sn]['fx_update_portalled']; t = [x[1] / 3200 - BASE for x in q]; el = [x[3] + x[4] + x[5] for x in q]; n = len(t)
    if sn == 'r20c': i = max(range(n), key=lambda i: t[i]); print('gc effect', i, t[i]); t[i] = 25
    print(sn, 'sum %.2f ms, %d effects, longest %.0f us' % (sum(t) / 1000, n, max(t)))
    def cut(k): return [t[i:i + k] for i in range(0, n, k)]
    def weight(a, b, lim, mx, rev=False):
        J = []; c = []; w = 0
        for i in (range(n - 1, -1, -1) if rev else range(n)):
            x = a + b * el[i]
            if c and (w + x > lim or len(c) >= mx): J.append(c); c = []; w = 0
            c.append(t[i]); w += x
        if c: J.append(c)
        return J
    k0 = int(30 * (1 - n / 1024) + 128 * n / 1024); k1 = int(15 * (1 - n / 1024) + 60 * n / 1024); k2 = int(10 * (1 - n / 1024) + 30 * n / 1024)
    for name, J in [('game %d' % k0, cut(k0)), ('mid %d' % k1, cut(k1)), ('small %d' % k2, cut(k2)), ('mid from the end', [x for x in cut(k1)][::-1]), ('small from the end', cut(k2)[::-1])] + [('weight 10+3.5e lim %d max %d%s' % (l, mx, ' rev' if r else ''), weight(10, 3.5, l, mx, r)) for r in (0, 1) for l, mx in ((300, 48), (400, 48), (500, 64), (600, 64), (800, 64))]:
        d = [sum(x) for x in J]; print('   %-36s %3d jobs longest %5.0f  end %.3f' % (name, len(J), max(d), sched(d, free)))
    print('   ideal', round((sum(free) + sum(t) / 1000) / 6, 3))
