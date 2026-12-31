"""Time tree of the main thread: budget.py log t1 t2 [min_ms]  (inclusive and own time per call site)"""
import sys
A = sys.argv; sys.argv = ['x', A[1]]
import ana
from elfppc import Elf
e = Elf('@BO3@/input/EBOOT.elf'); W = [w for w in ana.W if int(A[2]) <= w['t'] <= int(A[3])]; n = len(W); mn = float(A[4]) if len(A) > 4 else .1
f = lambda k: 1 / n
T = {}
for k in {k for w in W for k in w['P']}:
    v = [w['P'].get(k, (0, 0, 0)) for w in W]; q = next(w['P'][k] for w in W if k in w['P']); T[int(k, 16)] = (sum(x[0] for x in v)/n, sum(x[1] for x in v)/n, max(x[2] for x in v), int(q[4], 16), q[5])
print(n, 'Abschnitte, fps %.1f' % (sum(w['fps'] for w in W)/n))
def show(fn, lvl, path):
    ch = sorted([(T[c][0], c) for c in e.callsites(fn) if c in T], reverse=True); s = sum(x[0] for x in ch)
    for ms, c in ch:
        t = T[c][3]; kids = sum(T[x][0] for x in e.callsites(t) if x in T) if t not in path else 0
        if ms >= mn: print('%s%6.2f ms (selbst %5.2f) x%5.1f  %x > %x %s%s' % ('   '*lvl, ms, ms - kids, T[c][1], c, t, T[c][4], '  WARTEN' if t in (0x61e640, 0x192ec, 0x5d63a0, 0x61ea14) else ''))
        if ms >= mn and t not in path and lvl < 7: show(t, lvl+1, path + [t])
show(0x1e3cf4, 0, [0x1e3cf4])
print('Wartestellen insgesamt (alle Threads):')
for c, (ms, k, m, t, nm) in sorted(T.items(), key=lambda x: -x[1][0]):
    if t in (0x61e640, 0x192ec) and ms > .05:
        import bisect; i = bisect.bisect_right(e.starts, c) - 1; print('  %6.2f ms x%5.1f  bei %x in %x' % (ms, k, c, e.starts[i]))
