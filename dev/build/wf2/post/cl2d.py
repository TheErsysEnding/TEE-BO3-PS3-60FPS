"""the 2D command list of a picture in a memory snapshot: type, size, flags, material, count, stencil level/mask flag"""
import sys
from hudfind import *
TY = {5: 'CLEAR', 22: 'QUADS', 23: 'QUADS2', 25: 'TRIS'}
def views(m):
    be = m.u(0x1947d00); R = []
    base = m.u(be + 0xda2cc); idx = m.u(be + 0xda2c4)
    for i in range(4):
        vp = base + 2608 * i; R.append((i, vp, m.u(vp + 1888) if m.u(vp) is not None else None))
    return be, base, idx, R
def cmds(m, p, maxn=2000):
    R = []
    while len(R) < maxn:
        h = m.rd(p, 24)
        if h is None: R.append((p, 'nodata', 0, 0, b'')); break
        sz, ty, fl = struct.unpack_from('>IBB', h)
        if ty == 0 or not sz or sz > 0x40000: R.append((p, 0, fl, sz, h)); break
        R.append((p, ty, fl, sz, h)); p += sz
    return R
def stinfo(ty, h):
    if ty in (22, 25): return h[14], h[15] >> 7, h[15] >> 6 & 1, struct.unpack_from('>h', h, 12)[0], struct.unpack_from('>I', h, 8)[0]
    if ty == 23: return h[18], h[19] >> 7, h[19] >> 6 & 1, struct.unpack_from('>h', h, 16)[0], struct.unpack_from('>I', h, 8)[0]
if __name__ == '__main__':
    for sn in (sys.argv[1:] or ['r20', 'fire', 'r20c']):
        m = S(sn); be, base, idx, R = views(m); print(sn, 'backend %x views %x index %x' % (be, base or 0, idx or 0), [(i, '%x' % vp, '%x' % (l or 0)) for i, vp, l in R])
        for i, vp, l in R:
            if not l: continue
            L = cmds(m, l); print('  view', i, len(L), 'commands, end', L[-1][1]); 
            for p, ty, fl, sz, h in L[:400]:
                s = stinfo(ty, h) if isinstance(ty, int) and ty in (22, 23, 25) else None
                print('     %x type %s %-7s flags %02x size %d %s' % (p, ty, TY.get(ty, ''), fl, sz, 'level %d mask %d bit6 %d n %d mat %x' % s if s else h[8:24].hex()))
