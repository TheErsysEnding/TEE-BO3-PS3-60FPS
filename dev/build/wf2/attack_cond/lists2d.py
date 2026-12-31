"""lists2d.py: the 2D command lists in the snapshots and in the recordings, with type, flags, stencil level"""
import sys, struct; sys.path.insert(0, '@BO3@/src/ppc'); sys.path.insert(0, '@BO3@/build/wf2/post'); sys.path.insert(0, '@BO3@/build/wf2/sim'); import ppcrun
LEV = {22: 14, 25: 14, 23: 18, 27: 24}
def parse(b):
    p = 0; L = []
    while p + 8 <= len(b) and b[p + 4] and len(L) < 3000:
        sz = struct.unpack_from('>I', b, p)[0]; t = b[p + 4]
        if t > 31 or not 8 <= sz < 0x8000 or p + sz > len(b): return L, 'bad at %x: type %d size %x' % (p, t, sz)
        q = LEV.get(t); L.append((p, t, b[p + 5], sz, (b[p + q], b[p + q + 1]) if q else (b[p + 8:p + 24].hex(),) if t == 5 else None)); p += sz
    return L, 'end %x type %d' % (p, b[p + 4])
def show(L):
    o = []
    for p, t, f, sz, x in L:
        s = '%d' % t + ('e%d' % (f & 127) if f & 0x80 else '') + ('(L%d%s)' % (x[0], 'W' if x[1] & 0x80 else '') if x and t != 5 and (x[0] or x[1]) else '(%s)' % x[0] if t == 5 else '')
        o.append(s)
    # shorten runs
    r = []; 
    for s in o:
        if r and r[-1][0] == s: r[-1][1] += 1
        else: r.append([s, 1])
    return ' '.join(s if n == 1 else '%dx%s' % (n, s) for s, n in r)
if __name__ == '__main__':
    for sn in ('r20', 'r20c', 'fire'):
        m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + sn); g0 = m.r32(0x1947d00)
        for fb in sorted({g0, 0x1a8ac80, 0x1997400}):
            vp = m.r32(fb + 0xda2cc) if m.mapped(fb + 0xda2cc, 4) else 0
            if not vp or not m.mapped(vp + 1888, 4): continue
            l = m.r32(vp + 1888)
            if not l or not m.mapped(l, 0x100): print(sn, hex(fb), 'no list'); continue
            b = m.read(l, 0x10000); L, e = parse(b); print(sn, 'frame %x list %x: %d commands, %s | %s' % (fb, l, len(L), e, show(L)[:1500])); n = [m.r32(fb + a) for a in (0xda2c0, 0xda2c4, 0xda2c8, 0xda2cc)]; print('    ', [hex(x) for x in n])
        m.close()
