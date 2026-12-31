"""sets2.py snap A B C: memory read and written between A and B (first times reached) against the memory of the piece B..C; the physics jobs really run.  For every common place: who (function) touches it (watch by a second run)"""
import sys; from pic import *; from sets import hit
def piece(m, R, to):
    m.option('track', 1); m.hook(to, stop=True); r = m.go(R, check=False) if R else go(m); print(m.where(r)[:150], r.n); a = m.wasread(); w = [(x, x + len(b)) for x, o, b in m.changed()]; m.unhook(to); m.keep(); return r.regs.copy(), a, w
if __name__ == '__main__':
    S = sys.argv[1]; A, B, C = [int(x, 16) for x in sys.argv[2:5]]
    m = pic(S); R, _, _ = piece(m, None, A); R, r1, w1 = piece(m, R, B); R, r2, w2 = piece(m, R, C)
    print('bytes: first read %d written %d, second read %d written %d' % tuple(sum(b - a for a, b in x) for x in (r1, w1, r2, w2)))
    print('written first, read by the second', hit(w1, r2)[:60]); print('written by the second, read by the first', hit(w2, r1)[:60]); print('written by both', hit(w1, w2)[:60]); m.close()
