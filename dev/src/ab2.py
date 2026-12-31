"""Quick comparison in the running match: ab2.py rounds seconds A=module.function(arg) ... is given in code; here helper functions
fps(f, secs) -> ms per picture over secs; ab(f, {name: switch function}, rounds, secs) alternates and prints mean and spread"""
import sys, re, time; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from remote import send; from ps3 import *; import phases
def fps(f, secs=8, home=True, pre=''):
    a = send(f, ('%s; ' % phases.HOME if home else '') + pre + 'wait 1200; mark a; wait %d; mark ende' % (secs * 1000), secs + 40, max(3, secs)); M = [(int(m[1]), int(m[2])) for m in re.finditer(r'mark \w+ n=(\d+) t=(\d+)', a)]
    return (M[1][1] - M[0][1]) / max(1, M[1][0] - M[0][0]) if len(M) > 1 else None
def ab(f, S, rounds=3, secs=8, order=None):
    V = {n: [] for n in S}
    for r in range(rounds):
        for n in (list(S) if r % 2 == 0 else list(S)[::-1]): S[n](f); V[n].append(fps(f, secs))
    b = None
    for n, v in V.items():
        v = [x for x in v if x]; m = sum(v) / len(v); b = b or m; print('%-22s %6.2f ms = %.1f FPS  (%+.2f)   einzeln: %s' % (n, m, 1000 / m, m - b, ' '.join('%.1f' % x for x in v)))
    return V
