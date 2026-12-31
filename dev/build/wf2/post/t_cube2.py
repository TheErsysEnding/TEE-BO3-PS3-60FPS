"""more checks for part/cube.S: every input that changes the constants must lead to a new cube; who else uses picture 70 as a target"""
import re, struct
from t_cube import *
import d
m.map(W, 0x1000); m.write(W, bytes(0x1000)); m.write(AT, open(P + 'cube.bin', 'rb').read()); m.w32(0x3d488c, 0x48000001 | (AT - 0x3d488c) & 0x3fffffc); m.call(0x3d5ae0, vp); m.call(0x3d5ae0, vp); m.keep()
pb = m.r32(vp + 1884); S = 0x195b7f0; T0 = {}
def con():
    m.hook(AT, stop=True); r = m.call(0x3d5ae0, vp, check=False); assert r.stop == 'addr', r; x = m.read(S + 2592, 48) + m.read(S + 3776, 256); m.unhook(AT); return x
c0 = con(); m.reset(); ok = bad = red = 0; b0 = m.r32(W, 4); L = []
for off in list(range(40, 424, 4)) + list(range(5752, 5780, 4)):
    v = m.r32(pb + off); f = struct.unpack('>f', struct.pack('>I', v))[0]; nv = struct.unpack('>I', struct.pack('>f', f * 1.01 + .01))[0] if abs(f) < 1e6 and off not in (400, 5752) else v ^ 0x01010101 if off == 5752 else v
    if off == 400: nv = 1 << 16 | (v & 65535)
    m.w32(pb + off, nv); ch = con() != c0; m.reset(); m.w32(pb + off, nv); r = m.call(0x3d5ae0, vp); w = m.r32(W, 4); dr = w[3] > b0[3]
    if ch != dr: bad += 1; L.append((off, ch, dr))
    else: ok += 1; red += dr
    assert not r.abi and m.r32(0x1959528, 2) == (0, 0); m.reset()
print('inputs tried %d: as expected %d (%d of them drew the cube again), wrong %d' % (ok + bad, ok, red, bad), L[:5])
m.w32(m.r32(m.r32(m.r32(m.r32(0x198714c) + 992) + 28) + 12) + 8, 0x06878400); m.call(0x3d5ae0, vp); print('other picture address -> drawn', m.r32(W + 12) - b0[3]); m.reset(); m.w32(W + 4, 1); m.call(0x3d5ae0, vp); print('switch 1 -> drawn', m.r32(W + 12) - b0[3]); m.reset(); m.close()
