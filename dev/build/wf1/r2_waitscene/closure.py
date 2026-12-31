"""closure.py fn[,fn..] [stop=fn,fn] [v=1]: every function reachable by direct calls and branches; lists the ones with indirect calls; the common error exits are left out"""
import sys, bisect, collections; sys.path.insert(0, '@BO3@/src')
from elfppc import Elf
E = Elf('@BO3@/input/EBOOT.elf'); fs = lambda a: E.starts[bisect.bisect_right(E.starts, a) - 1]
def fe(f):
    i = bisect.bisect_right(E.starts, f); return E.starts[i] if i < len(E.starts) else E.end
STOP0 = {0x5d53c0, 0x5d4e18, 0xd4a2c8, 0x5b0068, 0x5b5b88, 0x61e378, 0x192ec, 0x61e640}
def out(f, C={}):
    if f in C: return C[f]
    T = []; ind = 0; e = fe(f)
    for a in range(f, e, 4):
        w = E.W[(a - E.B) // 4]
        if w >> 26 == 18:
            t = E._t(a, w)
            if not f <= t < e: T.append((a, t))
        elif w >> 26 == 16:
            t = a + ((w & 0xfffc) ^ 0x8000) - 0x8000 if not w & 2 else 0
            if t and not f <= t < e: T.append((a, t))
        elif w == 0x4e800421 or w == 0x4e800420: ind += 1
    C[f] = (T, ind); return C[f]
def closure(F, stop=()):
    seen = {}; Q = [(f, 0) for f in F]
    while Q:
        f, p = Q.pop()
        if f in seen or f in stop or f in STOP0 or f >= E.end: continue
        seen[f] = p
        for a, t in out(f)[0]: Q.append((fs(t), f))
    return seen
def path(S, f):
    o = [f]
    while S.get(o[-1]): o.append(S[o[-1]])
    return ' < '.join('%x' % x for x in o)
if __name__ == '__main__':
    F = [int(x, 16) for x in sys.argv[1].split(',')]; O = dict(x.split('=') for x in sys.argv[2:]); S = closure(F, [int(x, 16) for x in O.get('stop', '').split(',') if x])
    print(len(S), 'functions,', sum(fe(f) - f for f in S), 'bytes; with indirect calls:', ' '.join('%x(%d)' % (f, out(f)[1]) for f in sorted(S) if out(f)[1]))
    if O.get('v'): print(' '.join('%x' % f for f in sorted(S)))
    for t in O.get('to', '').split(','):
        if t: t = int(t, 16); print(path(S, t) if t in S else '%x not reachable' % t)
