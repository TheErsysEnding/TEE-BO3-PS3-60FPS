"""halves.py snap: figure jobs with groups of the normal and of half the size: time of the jobs, end of the last one on 4, 5, 6 SPEs"""
import sys, heapq; import cachetest as ct; from cachetest import *
P = [(0xe4b50, 0x7c841670), (0xe4b84, 0x39200005), (0xe4b90, 0x38600005), (0xe5654, 0x7c841670), (0xe5664, 0x3a000005), (0xe5694, 0x38800005)]
def run(s, half):
    o = ct.pic
    def pic2(*a, **k):
        m = o(*a, **k)
        if half:
            for a_, w in P: m.w32(a_, w)
            m.keep()
        return m
    ct.pic = pic2
    try: m, A, w, l, t = ct.one(s, 1, 0)
    finally: ct.pic = o
    m.close(); return ct.table(l)
def span(D, n, gap):
    """jobs in the order of their numbers, one every 'gap' us from the main thread"""
    h = [0.] * n; end = 0
    for i, d in enumerate(D): t = max(heapq.heappop(h), i * gap); end = max(end, t + d); heapq.heappush(h, t + d)
    return end
for s in sys.argv[1:]:
    for half in (0, 1):
        J, a = run(s, half); 
        for ov in (8, 20):
            D = [j[2] + .175 * j[4] + ov for j in J]                              # computing + waited transfers + start of the job
            g = 12 if not half else 6; print(s, 'half' if half else 'normal', 'jobs', len(J), 'biggest %.0f us' % max(D), 'sum %.2f ms' % (sum(D) / 1000), 'start', ov, 'us | end after ms on 4 5 6 SPEs', ['%.2f' % (span(D, n, g) / 1000) for n in (4, 5, 6)], 'follow-up jobs', len(a))
