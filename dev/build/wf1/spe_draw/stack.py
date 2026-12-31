"""stack.py [prog]: deepest stack of an SPE program from its code: frames (ai r1,r1,-n / a r1,r1,rX with il) and all direct calls; indirect calls count as every function whose address stands in data or in an ila (outside of the unused table)"""
from dead2 import *
import collections
def analyse(p, verbose=True):
    T, b = load(p); R, ct, _ = dead2(p); F = {0x4000}; call = collections.defaultdict(set); A = sorted(T); n = len(b)
    ce = max(a for a, t in T.items() if t.startswith('bi') and not t.startswith('bis')) + 8
    ptr = set()
    for a, t in T.items():
        m = re.match(r'(brsl|brasl)\s+r\d+,0x([0-9a-f]+)', t)
        if m: F.add(int(m[2], 16))
        m = re.match(r'ila\s+r\d+,(0x[0-9a-f]+|\d+)', t)
        if m and not ct[0] <= a < ct[1]:
            v = int(m[1], 0)
            if 0x4010 <= v < ce and v % 8 == 0: ptr.add(v)
    for i in range(0, n, 4):
        v = struct.unpack_from('>I', b, i)[0]
        if 0x4010 <= v < ce and v % 8 == 0 and i + 0x4000 >= ce: ptr.add(v)
    # functions = call targets; a pointer that is no call target counts when its code ends with a return (jump tables do not)
    F |= ptr; F = sorted(F); own = {}; ind = set(); tail = collections.defaultdict(set)
    import bisect
    def fn(a): return F[bisect.bisect_right(F, a) - 1]
    for f in F:
        seen = set(); W = [f]; fr = 0; il = {}
        while W:
            a = W.pop()
            while a in T and a not in seen:
                seen.add(a); t = T[a]
                m = re.match(r'ai\s+r1,r1,-(\d+)', t)
                if m: fr = max(fr, int(m[1]))
                m = re.match(r'il\s+(r\d+),-(\d+)', t)
                if m: il[m[1]] = int(m[2])
                m = re.match(r'a\s+r1,r1,(r\d+)', t)
                if m and m[1] in il: fr = max(fr, il[m[1]])
                m = re.match(r'(sf|sfi|rotqby)\s+r1,', t)
                m = re.match(r'(brsl|brasl)\s+r\d+,0x([0-9a-f]+)', t)
                if m: call[f].add(int(m[2], 16)); a += 4; continue
                if re.match(r'bisl', t): ind.add(f); a += 4; continue
                m = re.match(r'(br\w*)\s+(?:r\d+,)?0x([0-9a-f]+)', t)
                if m:
                    v = int(m[2], 16)
                    if v in F and v != f and m[1] == 'br': tail[f].add(v)
                    else: W.append(v)
                    if m[1] in ('br', 'bra'): break
                if re.match(r'bi\s', t): break
                a += 4
        own[f] = fr
    memo = {}
    def depth(f, st=()):
        if f in memo: return memo[f]
        if f in st: return (0, ('REC %x' % f,))
        best = (0, ())
        for g in call[f]: d = depth(g, st + (f,)); best = max(best, d, key=lambda x: x[0])
        if f in ind:
            for g in ptr:
                if g in st or g == f: continue
                d = depth(g, st + (f,)); best = max(best, d, key=lambda x: x[0])
        r = (own[f] + best[0], (f,) + best[1])
        for g in tail[f]:
            d = depth(g, st + (f,)); r = max(r, (d[0], (f,) + d[1]), key=lambda x: x[0])
        memo[f] = r; return r
    d = depth(0x4000)
    if verbose: print(p, 'functions %d, with indirect calls %d, pointers %d; deepest %d bytes -> lowest %x: %s' % (len(F), len(ind), len(ptr), d[0], 0x3fc00 - d[0], ' '.join('%s:%d' % ('%x' % f if isinstance(f, int) else f, own.get(f, 0)) for f in d[1])))
    return own, call, ind, ptr, d
if __name__ == '__main__':
    for p in sys.argv[1:] or ('r_draw_depth', 'r_draw_lit', 'r_draw_lit_bsp', 'r_draw_lit_static_model'): analyse(p)
