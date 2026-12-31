"""Attributes samples to the memory read the processor was waiting for: stall.py name thread [top] [fn]   (first user of a register that was read from memory shortly before)"""
import sys, json, collections, re; sys.path.insert(0, '@BO3@/src'); NAME, TN = sys.argv[1:3]; TOP = int(sys.argv[3]) if len(sys.argv) > 3 else 60; FN = int(sys.argv[4], 16) if len(sys.argv) > 4 else None; sys.argv = ['x']
import prof, d, numpy as np
LD = re.compile(r'^(lwz|lwzu|lwzx|lbz|lbzx|lbzu|lhz|lhzx|lha|lhax|lwa|lwax|ld|ldx|ldu|lfs|lfsx|lfsu|lfd|lfdx|lvx|lvewx|lvlx|lvrx|lwarx|ldarx)\s+([rfv]\d+|v\d+),')
def regs(t):
    """registers an instruction reads (roughly: all operands except the first one, for stores and compares also the first)"""
    p = t.split(None, 1)
    if len(p) < 2: return set()
    ops = re.findall(r'\b([rfv]\d+)\b', p[1]); w = not (p[0].startswith(('st', 'cmp', 'fcmp', 'dcb', 'mt', 'tw')) ); return set(ops[1:] if w else ops), (ops[0] if w and ops else None)
def cause(pc):
    t = d.line(pc)
    if not t: return None
    r = regs(t); src = r[0] if r else set(); a = pc
    if t.startswith('b') and len(t.split()) > 1 and not src:                    # conditional branch: look at the compare before it
        for k in range(1, 6):
            u = d.line(pc - 4 * k)
            if u.startswith(('cmp', 'fcmp')): src = regs(u)[0]; a = pc - 4 * k; break
    if not src: src = set()
    for k in range(1, 14):
        u = d.line(a - 4 * k)
        if not u: continue
        m = LD.match(u)
        if m and m[2] in src: return None if '(r1)' in u else a - 4 * k          # the stack is always in the cache
        r = regs(u)
        if r and r[1] in src and k < 4 and not m: src = (src - {r[1]}) | r[0]     # one step further back through simple arithmetic
        if u.split()[0] in ('blr', 'b', 'bl', 'bctr'): break
    return None
J = json.load(open(prof.D + NAME + '.prj')); nt = len(J['threads']); th = J['threads'].index(TN); per = J.get('words', 14); R = prof.load(NAME, nt, per); T = R[:, 4 + per * th].astype(np.int64); k = J['frame_ms'] / len(T); T = T[T >> 31 == 0]
C = collections.Counter(T.tolist()); L = collections.Counter(); F = collections.Counter(); X = {}; tot = 0
for p, c in C.items():
    if FN and prof.fstart(p) != FN: continue
    q = cause(p)
    if q: L[q] += c; F[prof.fstart(p)] += c; X.setdefault(q, collections.Counter())[p] += c; tot += c
if __name__ == '__main__':
    print('%s: %.2f ms von %.2f ms warten auf Speicher' % (TN, tot * k, len(T) * k))
    for q, c in L.most_common(TOP): print('%6.3f ms  %x in %s:  %s  | davor %s' % (c * k, q, prof.nm(prof.fstart(q)), d.line(q), ' ; '.join(d.line(q - 4 * i) for i in (4, 3, 2, 1))))
    print('je Funktion:', '  '.join('%x %.2f' % (f, c * k) for f, c in F.most_common(50)))
