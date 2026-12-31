"""t_d7.py: directed cases: mask as last command, clear of colours behind a mask, type 14 behind a mask; game against all versions and mistakes"""
import sys; sys.argv = ['x', '1', '1', 'mut']; import runpy
G = runpy.run_path('@BO3@/build/wf2/attack_cond/t_d2.py', run_name='__main__'); globals().update(G)
m, c = machine('r20'); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst = m.r32(vp + 1888); base = m.read(lst, 0x4000); P = [(base[p:p + sz], ty, fl) for p, ty, fl, sz in parse(base)]
E = [x[0] for x in P if x[1] == 23 and not x[2] & 128 and not x[0][19] & 128]; M = [x[0] for x in P if x[1] == 23 and x[0][19] & 128][0]; C2 = [x[0] for x in P if x[1] == 5][0]; T14 = [x[0] for x in P if x[1] == 14][0]
def cl(bits): b = bytearray(C2); b[8] = bits; return bytes(b)
H0 = [x[0] for x in P[:8]]; M2 = bytearray(M); M2[20:200] = bytes(180); 
cases = {'normal': H0 + [M] + E[:6], 'mask last': H0 + [M] + E[:6] + [M], 'mask, clear f0, element': H0 + [M, cl(0xf0)] + E[:6], 'mask, clear f3 at the end of a root': H0 + [M] + E[:3] + [M, cl(0xf3)] + E[3:6], 'type 14 behind a mask': H0 + [M, T14] + E[:6], 'tester': H0 + [M, bytes(E[0][:18]) + b'\1' + bytes(E[0][19:])] + E[1:4]}
for n, L in cases.items():
    blob = b''.join(L) + bytes(16); A = once(m, c, lst, vp, 'game', blob); o = []
    for v in versions + ['post']:
        B = once(m, c, lst, vp, v, blob); o.append('%s: %s%s%s' % (v[:4], 'out' if B[2][0] else 'game', '' if visible(A[1]) == visible(B[1]) else ' DIFFERENT', '' if A[3] == B[3] else ' counter %d/%d' % (B[3], A[3])))
    print('%-38s' % n, ' | '.join(o))
m.close()
