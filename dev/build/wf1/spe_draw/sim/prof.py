"""prof.py snap jobname[,jobname] [n=40] [elf=t35|orig] [img=file] [nr=k]: all jobs of this kind of one picture: cycles by function (targets of brsl) and hottest places, waiting time by place"""
import sys, bisect; sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from draw import *
def funcs(lst):
    T = {}; F = {0x4000}
    for l in open(lst):
        a, t = l.split(':', 1); T[int(a, 16)] = t.strip(); q = re.search(r'\bbrsl r\d+,0x([0-9a-f]+)', t)
        if q: F.add(int(q[1], 16))
    return T, sorted(F)
def show(P, lst, n=40, extra=()):
    T, F = funcs(lst); F = sorted(set(F) | set(extra)); C = {}; tot = sum(c + w for a, k, c, w in P)
    for a, k, c, w in P: f = F[bisect.bisect_right(F, a) - 1]; q = C.setdefault(f, [0, 0, 0, 0]); q[0] += c; q[1] += w; q[2] += k; q[3] = max(q[3], k if a == f else 0)
    print('total %.3f ms, waiting %.3f, instructions %d' % (tot / 3.2e6, sum(p[3] for p in P) / 3.2e6, sum(p[1] for p in P)))
    for f, q in sorted(C.items(), key=lambda x: -x[1][0] - x[1][1])[:n]: print('%6x %8.1f us computing %8.1f waiting  instr %8d  calls %6d' % (f, q[0] / 3200, q[1] / 3200, q[2], q[3]))
    return T, F, C
def take(S, names, nr=None, img=None):
    m = S.m; real = S.spu; cnt = collections.Counter()
    def spu(j, prog, size, a):
        n = S.name(j)
        if n not in names: return real(j, prog, size, a)
        k = cnt[n]; cnt[n] += 1
        if nr is not None and k != nr: return real(j, prog, size, a)
        m.call(SPUOPT, 6); r = real(j, prog, size, a); m.call(SPUOPT, 7); return r
    S.spu = spu; m.call(SPUOPT, 8)
def get(S): S.m.call(SPUOPT, 4); return [(int(a, 16), int(k), int(c), int(w)) for a, k, c, w in (l.split() for l in open(D + 'sim/out/spuprof.txt'))]
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); names = A[1].split(',')
    S = DSim(A[0], None if O.get('elf') == 'orig' else T35); take(S, names, int(O['nr']) if 'nr' in O else None); S.picture(); S.rest(); P = get(S); n = int(O.get('n', 40)); T, F, C = show(P, D + 'spe/%s.s' % names[0], n)
    print('hot places'); [print('%6x %8.1f us  wait %8.1f  n %7d  %s' % (a, c / 3200, w / 3200, k, T.get(a, '?')[10:])) for a, k, c, w in sorted(P, key=lambda x: -x[2] - x[3])[:n]]
