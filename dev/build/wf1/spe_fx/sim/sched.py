"""sched.py: model: when is the last portalled job finished, with 3..6 free SPEs: as now / longest first / free jobs help from the back of running ranges (scan 6 us per visited range, 2 us per effect that is already taken)"""
import sys; from pereff import *
import heapq
def model(R, pre, spes, how):
    """R: list of (job time, [effect times]); pre = jobs in front (times)"""
    free = [0.0] * spes; heapq.heapify(free)
    for t in pre: heapq.heappush(free, heapq.heappop(free) + t)
    J = [dict(rest=t - sum(e), eff=list(e)) for t, e in R]
    if how == 'long first': J.sort(key=lambda j: -(j['rest'] + sum(j['eff'])))
    if how != 'help':
        for j in J: heapq.heappush(free, heapq.heappop(free) + j['rest'] + sum(j['eff']))
        return max(free)
    # event simulation: every SPE takes a job, works from the front; when no job is left it takes from the back of the running job with the most left
    ev = [(t, i) for i, t in enumerate(sorted(free))]; heapq.heapify(ev); q = 0; cur = {}; end = 0
    while ev:
        t, i = heapq.heappop(ev); c = cur.get(i)
        if c is not None and c['eff']: d = c['eff'].pop(0); heapq.heappush(ev, (t + d + c['per'], i)); continue
        if q < len(J): cur[i] = c = J[q]; q += 1; c['per'] = c['rest'] / max(1, len(c['eff'])); heapq.heappush(ev, (t + 0.002, i)); continue
        cur[i] = None; L = [j for j in J if len(j['eff']) > 0 and 'per' in j]
        if not L: end = max(end, t); continue
        j = max(L, key=lambda j: len(j['eff'])); d = j['eff'].pop(); heapq.heappush(ev, (t + d + 0.006, i))
    return end
for sn, pre in (('fire', [0.13] * 7 + [0.31] * 7), ('r20c', [0.12] * 6 + [0.21] * 6)):
    R = [(t, [d for e, d in c]) for nr, lo, hi, t, c in go2(sn)]; R1 = [(t, [d for e, d in c]) for nr, lo, hi, t, c in go2(sn, cut=False)]
    for spes in (3, 4, 5, 6): print(sn, spes, 'SPEs: portalled ready after: cut 75 %.2f ms, cut 36 (now) %.2f, long first %.2f, help %.2f, help with cut 75 %.2f' % (model(R1, pre, spes, ''), model(R, pre, spes, ''), model(R, pre, spes, 'long first'), model(R, pre, spes, 'help'), model(R1, pre, spes, 'help')))
