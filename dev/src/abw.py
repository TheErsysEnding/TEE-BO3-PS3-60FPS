"""Fast comparison through switch words: abw(f, [(name, 'w32 ..; w32 ..'), ...], rounds, ms): changes over every second or two in balanced order and compares neighbours.
With the scene moving, single windows differ by 2 ms; the paired difference over many changes is good to about 0.2 ms."""
import sys, re, time, math; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from remote import send; from ps3 import *
def abw(f, V, rounds=12, ms=1500, settle=250, pre='', quiet=False):
    k = len(V); D = {n: [] for n, _ in V}; part = max(1, min(rounds, 60 // (k * 2), (3700 - len(pre) - len(V[0][1])) // sum(len(w) + 50 for _, w in V))); done = 0
    while done < rounds:
        n = min(part, rounds - done); c = pre + ('; ' if pre else '')
        for r in range(n):
            o = V if (done + r) % 2 == 0 else V[::-1]
            for name, w in o: c += '%s; wait %d; mark v; wait %d; mark w; ' % (w, settle, ms)
        assert len(c) < 3900, len(c)
        a = send(f, c + V[0][1], 60, 1.5, n * k * (ms + settle) / 1000); M = [(int(m[1]), int(m[2])) for m in re.finditer(r'mark [vw] n=(\d+) t=(\d+)', a)]
        if len(M) != 2 * n * k: print('unvollstaendig', len(M), a[-200:]); return D
        i = 0
        for r in range(n):
            o = V if (done + r) % 2 == 0 else V[::-1]
            for name, w in o: (c0, t0), (c1, t1) = M[i], M[i + 1]; D[name].append((t1 - t0) / max(1, c1 - c0)); i += 2
        done += n
    b = V[0][0]
    for name, _ in V:
        v = D[name]; d = [x - y for x, y in zip(v, D[b])]; m = sum(v) / len(v); e = sum(d) / len(d); s = math.sqrt(sum((x - e) ** 2 for x in d) / max(1, len(d) - 1) / len(d))
        if not quiet: print('%-26s %6.2f ms = %.1f FPS   Unterschied %+.2f +- %.2f ms' % (name, m, 1000 / m, e, s))
    return D
bl = lambda a, t: 0x48000001 | (t - a) & 0x3fffffc
