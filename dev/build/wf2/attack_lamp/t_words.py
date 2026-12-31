"""t_words.py: every word of the picture block (and of the lists of things) that changes the commands of a lamp list (found by running the depth job of the game, dep/dep_r20_<list>.txt) is changed in the memory of one picture:
the part (machine code) must draw this map again in the same picture.  Words that are not seen are listed with what they are"""
from world import *
import world, collections
def main():
    w = World('r20'); m = w.m; A = [b for b in w.b if b.d == 0x1997400][0]; ia = w.b.index(A); tot = collections.Counter(); left = []
    w.fresh(2); [w.pic() for _ in range(9)]
    while (w.P + 1) & 1 != ia: w.pic()
    x = w.pic(); y = w.pic(); assert x == y == () and w.block(w.P + 1) is A, (x, y)
    P = w.P; m.keep()                                    # from now on reset() goes back to this moment: all four maps are kept, the next picture is A
    lo, hi = A.d, A.d + 0xf3880; I = A.I
    for L in (25, 26, 27, 28):
        n = seen = 0
        for l in open('dep/dep_r20_%d.txt' % L):
            a, o, v, k, p = l.split(); a = int(a, 16)
            if k == '0': continue
            inb = lo <= a < hi or I + 48 * 23 <= a < I + 48 * 31
            if not inb: tot['outside (assets, tables)'] += 1; continue
            m.reset(); w.P = P; assert m.r32(a) == int(o, 16) or a in (A.recs + 48 * L + 4, A.recs + 48 * L + 8), '%x' % a
            for q in range(10):                          # the same kinds of change as in the job
                if int(p, 16) >> q & 1: break
            m.w32(a, int(v, 16)); n += 1
            try: D = w.pic(other='begun')
            except AssertionError as e: D = 'stops: %s' % (e.args[0][0],)
            if L - 25 in D if isinstance(D, tuple) else False: seen += 1
            else: left.append((L, a, int(o, 16), int(v, 16), k, D))
        print('list', L, 'words of the picture that change the commands or stop the job:', n, 'seen at once', seen, flush=True)
    print(dict(tot)); C = collections.defaultdict(list)
    for L, a, o, v, k, D in left:
        nm = 'block +%x' % (a - lo) if lo <= a < hi else 'list table +%x' % (a - I)
        if A.recs <= a < A.recs + 48 * 32: nm = 'command position of list %d, word %d' % ((a - A.recs) // 48, (a - A.recs) % 48 // 4)
        elif I + 48 * 23 <= a < I + 48 * 31: nm = 'things of list %d, word %d' % ((a - I) // 48, (a - I) % 48 // 4)
        C[(nm, k)].append((L, '%08x' % o, '%08x' % v, D))
    for (nm, k), x in sorted(C.items()): print('   not seen: %-44s %s  lists %s  %s' % (nm, 'other commands' if k == '1' else 'only another end of the job', [y[0] for y in x], x[0][1:]))
    m.close()
main()
