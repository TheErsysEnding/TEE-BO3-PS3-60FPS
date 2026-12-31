"""which bytes of the heads (and of the entries) does the game read while it draws the four passes"""
import sys, struct; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/attack_post', '@BO3@/src/ppc']
import t_cube as T
H = {'fz': (0x30643ac0, 0x13b0e80), 'cc': (0x30642630, 0x13b0e10), 'cn': (0x30642940, 0x13b0e30), 'fx': (0x3062e300, 0x13b0a50)}
m = T.machine(); m.option('tb', T.TB); m.option('track', 1); T.picture(m); m.w32(m.c + 8, 0x30100000); m.call(0x3cdba8, m.vp, 2); T.run(m)
R = m.wasread(); print(type(R), len(R)); L = sorted((a, n) for a, n in R) if R and isinstance(next(iter(R)), tuple) else sorted(R)
def rd(a, n):
    s = ''
    for x in range(a, a + n):
        s += 'x' if any((q[0] <= x < q[0] + q[1]) if isinstance(q, tuple) else q == x for q in L) else '.'
    return s
for k, (h, e) in H.items(): print(k, 'head bytes read', rd(h, 16), 'entry bytes read', rd(e, 16), 'chip', rd({'fz': 0xc31fcf40, 'cc': 0xc31dc980, 'cn': 0xc31dcd00, 'fx': 0xc31c7840}[k], 16))
m.close()
