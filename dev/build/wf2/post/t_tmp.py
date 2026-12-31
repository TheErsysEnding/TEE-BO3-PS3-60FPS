from t_mask import *; import pm
m, c = machine('r20'); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst = m.r32(vp + 1888); f2 = pm.M('frame2', None); m.write(lst, f2.rd(0x38c74200, 0x8000)); p0 = m.r32(c + 8); r = m.call(0x3cfb80, vp); p1 = m.r32(c + 8); b = m.read(p0, p1 - p0); w = struct.unpack('>%dI' % (len(b) // 4), b); print('%x %x' % (p0, p1))
i = 0; n = 0
while i < len(w):
    h = w[i]
    if h & 0xe0000003 == 0x20000000 or h & 3: print('%x: %08x' % (p0 + 4 * i, h), ' '.join('%x' % x for x in w[i - 6:i + 12])); n += 1
    if n > 3: break
    i += 1 if (h & 3 or h & 0xe0000003 == 0x20000000) else 1 + (h >> 18 & 2047)
m.close()
