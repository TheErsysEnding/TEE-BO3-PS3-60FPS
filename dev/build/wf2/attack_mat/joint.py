"""joint.py [config.json]: which parts change the same SPE program or the same function of the game; ranges in local store addresses"""
import sys, json, struct, collections; sys.stdout.reconfigure(encoding='utf8'); A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src']
import spemods; e = spemods.e
cfg = A[0] if A else '@BO3@/build/live/tall.json'; J = json.load(open(cfg, encoding='utf8'))
M = []
for n, t, p, s, z, rec, c in spemods.mods():
    o = e.o(s) if s else None
    if s and o and e.f[o:o + 4] == b'\x7fELF':
        f = e.f[o:o + z]; ph, = struct.unpack_from('>I', f, 28); pn, = struct.unpack_from('>H', f, 44); seg = []
        for i in range(pn):
            pt, po, pv, pp, fs, ms, fl, al = struct.unpack_from('>8I', f, ph + 32 * i)
            if pt == 1: seg.append((s + po, s + po + fs, pv, ms))
        M.append((s, s + z, n, seg))
    elif s: M.append((s, s + z, n, [(s, s + z, 0x4000, z)]))
def where(a):
    for lo, hi, n, seg in M:
        if lo <= a < hi:
            for x, y, v, ms in seg:
                if x <= a < y: return 'SPE ' + n, a - x + v
            return 'SPE ' + n + ' (file)', a - lo
    return 'PPE %x' % spemods.own(a), a
def main():
    T = collections.defaultdict(lambda: collections.defaultdict(list))
    for k, q in J['parts'].items():
        for a, o, w in q['places']: m, l = where(int(a, 16)); T[m][k].append((l, o, w, a))
    for a, o, w in J.get('words', []): m, l = where(int(a, 16)); T[m]['WORDS'].append((l, o, w, a))
    def rng(L):
        L = sorted(x[0] for x in L); r = []
        for x in L:
            if r and x - r[-1][1] == 4: r[-1][1] = x
            else: r.append([x, x])
        return ' '.join('%x' % a if a == b else '%x-%x' % (a, b + 4) for a, b in r)
    for m in sorted(T, key=lambda m: (not m.startswith('SPE'), m)):
        P = T[m]
        if m.startswith('SPE') or len(P) > 1:
            print('==', m, next(('image %x..%x, program in local store %s' % (lo, hi, ', '.join('%x-%x (+%x)' % (v, v + y - x, ms - (y - x)) for x, y, v, ms in seg)) for lo, hi, n, seg in M if m == 'SPE ' + n), ''))
            for k, L in P.items(): print('    %-24s %4d words: %s' % (k, len(L), rng(L)[:900]))
if __name__ == '__main__': main()
