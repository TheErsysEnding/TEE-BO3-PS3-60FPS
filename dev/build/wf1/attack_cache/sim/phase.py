"""phase.py: one picture (or a part of it) with a log of every access, separated by phases: P = [(address, name)], the phase begins when the address is reached (first time only when once=1).  Uses the own copy of the interpreter in ppc/"""
import os; os.environ['PPCDEV'] = '@BO3@/build/wf1/attack_cache/sim/ppc'
from pic import *; import numpy as np, collections
def run(snap, P, stop, first=None, **k):
    """log from address 'first' (default: the first phase) to 'stop' -> (machine, log, names)"""
    m = pic(snap, **k); names = [n for a, n in P]; st = {}
    m.hook(first or P[0][0], stop=True); r = go(m)
    if r.stop != 'addr': raise SystemExit('not reached: ' + m.where(r)[:200])
    m.unhook(first or P[0][0]); m.keep(); R = r.regs.copy(); m.option('track', 1); m.option('log', 1)
    for i, (a, n) in enumerate(P):
        m.hook(a, py=lambda mm, i=i: (mm.option('phase', i), 'original')[1], log=False)
    m.hook(stop, stop=True); r = m.go(R, check=False); print(snap, m.where(r)[:120], r.n, 'instructions'); L = m.log(); m.option('log', 0); m.option('track', 0)
    return m, L, names, r
STK = (0xd0000000, 0xe0000000)
def split(L, stack):
    """without the stack: records by phase -> {phase: {word: record}}"""
    a = L['a'].astype(np.int64) * 4; ok = np.ones(len(L), bool)
    for lo, hi in stack: ok &= ~((a >= lo) & (a < hi))
    return L[ok]
def conflicts(L, A, B):
    """places that phases A and B (sets of numbers) touch where at least one of them writes -> [(address, kind, pc in A, pc in B)]"""
    pa, pb = np.isin(L['ph'] - 1, list(A)), np.isin(L['ph'] - 1, list(B)); da = {}; o = []
    for t in L[pa]: da.setdefault(int(t['a']), []).append(t)
    for t in L[pb]:
        for u in da.get(int(t['a']), ()):
            k = ('W' if u['mw'] & t['rb'] else '') + ('r' if u['rb'] & t['mw'] else '') + ('B' if u['mw'] & t['mw'] else '')      # W: written by A, read by B; r: read by A, written by B; B: written by both
            if k: o.append((4 * int(t['a']), k, int(u['ph']) - 1, int(u['pr']), int(u['pw']), int(t['ph']) - 1, int(t['pr']), int(t['pw'])))
    return sorted(o)
