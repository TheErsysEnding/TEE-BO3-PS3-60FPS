"""sets.py snap from: memory read and written between address 'from' (first time reached in the picture) and the animation step, against the memory the animation step reads and writes; the physics jobs really run"""
import sys; from pic import *
def hit(A, B):
    A = sorted(A); B = sorted(B); o = []; j = 0
    for a, b in A:
        while j < len(B) and B[j][1] <= a: j += 1
        k = j
        while k < len(B) and B[k][0] < b: o.append((max(a, B[k][0]), min(b, B[k][1]))); k += 1
    g = []
    for u, v in o:
        if g and u - g[-1][1] <= 16: g[-1][1] = v
        else: g.append([u, v])
    return ['%x+%x' % (u, v - u) for u, v in g]
if __name__ == "__main__":
  S, F = sys.argv[1], int(sys.argv[2], 16); CALL = 0x16e7a8
  m = pic(S); m.hook(F, stop=True); r = go(m); print(m.where(r)[:200]); m.unhook(F); m.keep(); R0 = r.regs.copy()
  m.option('track', 1); m.hook(CALL, stop=True); r = m.go(R0, check=False); print(m.where(r)[:200], r.n); R1 = m.wasread(); W1 = [(a, a + len(b)) for a, o, b in m.changed()]; m.unhook(CALL); m.keep(); Rx = r.regs.copy()
  m.option('track', 1); m.hook(CALL + 4, stop=True); r = m.go(Rx, check=False); print(m.where(r)[:200], r.n); R2 = m.wasread(); W2 = [(a, a + len(b)) for a, o, b in m.changed()]
  print('bytes: between read %d written %d, animation read %d written %d' % tuple(sum(b - a for a, b in x) for x in (R1, W1, R2, W2)))
  print('written in between, read by the animation', hit(W1, R2)[:30]); print('written by the animation, read in between', hit(W2, R1)[:30]); print('written by both', hit(W1, W2)[:30])
  print('animation writes', len(W2), ['%x+%x' % (a, b - a) for a, b in W2][:12], '...', ['%x+%x' % (a, b - a) for a, b in W2][-40:])
  m.close()
