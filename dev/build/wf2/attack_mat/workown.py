"""workown.py: every address made of constants (address calculations too, not only stores) that lies in the work memory of the parts: does it belong to the part whose code uses it?  How far up does each part reach, against the size it asked for"""
import json, struct, sys, bisect
sys.path[:0] = ['@BO3@/build/wf2/attack_mat']; sys.argv = sys.argv[:1]
import stores as S
C = json.load(open('@BO3@/build/live/tall.json', encoding='utf8'))['parts']
W = sorted((int(q['work'], 16), k) for k, q in S.P.items() if q.get('work')); A = [w for w, k in W]; lo, hi = A[0], 0x2c9e700
print('work memory %x..%x' % (lo, hi)); use = {}
def consts(a0, size):                                       # like stores.scan, but gives every address: address calculations, loads, stores
    b = S.at(a0, size); r = {}; out = []
    for i in range(len(b) // 4):
        w = struct.unpack('>I', b[4 * i:4 * i + 4])[0]; a = a0 + 4 * i; op = w >> 26; D = w >> 21 & 31; X = w >> 16 & 31; im = w & 0xffff; s = S.sx(im)
        if op == 15: r[D] = s << 16 & 0xffffffff if X == 0 else None if r.get(X) is None else (r[X] + (s << 16)) & 0xffffffff
        elif op == 14: r[D] = s & 0xffffffff if X == 0 else None if r.get(X) is None else (r[X] + s) & 0xffffffff; (r[D] and X and out.append((a, 'addi', r[D])))
        elif op == 24: r[X] = None if r.get(D) is None else r[D] | im; (r[X] and out.append((a, 'ori', r[X])))
        elif op == 25: r[X] = None if r.get(D) is None else r[D] | im << 16
        elif 32 <= op <= 55 or op in (58, 62):
            dd = S.sx(im & 0xfffc) if op in (58, 62) else s
            if X and r.get(X) is not None: out.append((a, 'store' if op in S.ST or op == 62 else 'load', (r[X] + dd) & 0xffffffff))
            if op in S.LD: r[D] = None
        elif op == 31:
            xo = w >> 1 & 1023
            if xo == 444: r[X] = r.get(D) if D == (w >> 11 & 31) else None
            elif xo in S.SX or xo in (0, 32, 4, 68, 598, 854, 86, 54, 278, 246, 467, 144, 982): pass
            elif xo in (28, 60, 124, 284, 316, 412, 476, 24, 27, 536, 539, 792, 794, 824, 413, 826, 827, 922, 954, 986, 26, 58): r[X] = None
            else: r[D] = None
        elif op in (20, 21, 23, 26, 27, 28, 29, 30): r[X] = None
        elif op in (7, 8, 12, 13): r[D] = None
        elif op in (16, 18, 19) and w & 1:
            for x in [0] + list(range(3, 13)): r[x] = None
        elif op == 18: r = {}
    return out
bad = []
for k, q in S.P.items():
    for a, m, t in consts(int(q['at'], 16), int(q['size'])):
        if lo <= t < hi:
            i = bisect.bisect_right(A, t) - 1; o = W[i][1]; u = use.setdefault(k, [t, t, 0]); 
            if o != k: bad.append((k, a, m, t, o))
            else: u[0] = min(u[0], t); u[1] = max(u[1], t); u[2] += 1
def wsize(k):
    q = C.get(k) or C.get(k.split('_', 1)[-1]) or {}; return q.get('work')
for i, (w, k) in enumerate(W):
    nxt = A[i + 1] if i + 1 < len(A) else hi; u = use.get(k); print('  %x..%x (%5d, asked for %s) %-22s %s' % (w, nxt, nxt - w, wsize(k), k, 'highest address seen +%x, %d places' % (u[1] - w, u[2]) if u and u[2] else 'no constant address'))
print('foreign:', len(bad))
for b in bad: print('  %-22s %x %s %x belongs to %s' % b)
