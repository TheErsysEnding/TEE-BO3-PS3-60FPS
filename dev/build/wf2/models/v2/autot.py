"""autot.py: the switch bit 40 (only when the chip is late): every drawing job of the picture (8 lists, two recordings, both picture blocks) with switch 7d and different numbers of idle pictures in the command memory of the picture before.
0 .. 3 and rubbish below 0: must write exactly what switch 3d writes; 4 and more: exactly what the game writes (switch 0)"""
import sys; A = sys.argv[1:] or ['r20', 'fire']; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/models/v2', '@BO3@/build/wf2/models/v2/lit']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import jobrun as J, litrun as L, numpy as np; from msim import P32
bad = n = 0
for a in A:
    m = J.Mem(a); f0 = m.u(0xe0be58)
    for fd in (f0, 0x3422080 - f0):
        op = m.u(0x3422080 - fd + 0xca508)
        for nm, k in (('depth', 29), ('depth', 30), ('sm', 1), ('sm', 8), ('bsp', 0), ('bsp', 7), ('lit', 2), ('lit', 13)):
            def run(sw, v=None):
                ex = None if v is None else (lambda s, m_, pool: s.M(op + 0x36f080, P32(0, 0, v & 0xffffffff, 0)))
                return (L.job(m, k, 'n', sw=sw, fd=fd, extra=ex) if nm == 'lit' else J.job(m, nm, k, 'n', sw=sw, fd=fd, extra=ex))
            off, on = run(0), run(0x3d); T = []
            for v in (0, 3, 4, 1000, -1, -2147483648, 0x7fffffff):
                x = run(0x7d, v); w = off if 4 <= v else on; same = np.array_equal(x[2], w[2]) and x[3] == w[3]; n += 1; bad += not same; T.append('%d:%s%.3f' % (v, '' if same else 'DIFFERENT ', x[0][2] / 3.192e6 if isinstance(x[0], (tuple, list)) else x[0] / 3.192e6))
            print(a, '%x' % fd, nm, k, 'off %.3f on %.3f ms, on is not off: %s |' % (off[0][2] / 3.192e6 if isinstance(off[0], (tuple, list)) else off[0] / 3.192e6, on[0][2] / 3.192e6 if isinstance(on[0], (tuple, list)) else on[0] / 3.192e6, not np.array_equal(off[2], on[2])), ' '.join(T))
print('cases', n, 'wrong', bad)
