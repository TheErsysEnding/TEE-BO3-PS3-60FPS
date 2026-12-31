"""rawp.py: the raw words that the game writes for the last glow pass and the colour correction (interpreter, snapshot r20c)"""
from t_cube import *
import struct
S = {}; 
def lists(): p0 = m.r32(c + 8); r = m.call(0x3d5ae0, vp); return p0, m.r32(c + 8)
lists(); L = []
def before(mm): L.append(('call', mm.r32(c + 8)))
for x, n in ((0x3d5808, 'P11'), (0x3d580c, 'P11 end'), (0x3d5904, 'CC'), (0x3d5908, 'CC end')):
    pass
p0, p1 = lists(); w = struct.unpack('>%dI' % ((p1 - p0) // 4), m.read(p0, p1 - p0)); B = [i for i in range(len(w) - 1) if w[i] == 0x41808 and w[i + 1]]; print(len(B), 'draws')
for k in (10, 12):
    i = B[k]; a = i
    j = B[k - 1]
    while not (w[j] == 0x41808 and w[j + 1] == 0): j += 1
    V = w[j + 2:i + 40]; print('--- draw', k, 'words from the end of the draw before to BEGIN:', i - j - 2); out = []; q = 0
    while q < len(V):
        h = V[q]; n = h >> 18 & 2047; 
        if h & 0xa0000003 or not n: out.append('%08x' % h); q += 1; continue
        out.append('[%x x%d%s] %s' % (h & 0xfffc, n, ' ni' if h >> 30 & 1 else '', ' '.join('%x' % v for v in V[q + 1:q + 1 + min(n, 9)]))); q += 1 + n
    print('\n'.join(out))
m.close()
