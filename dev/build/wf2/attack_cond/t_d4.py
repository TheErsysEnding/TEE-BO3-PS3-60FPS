"""t_d4.py: raw words around the unexpected entries"""
from t_d3 import *
m, c = machine('r20'); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst = m.r32(vp + 1888)
blob = open(H + 'out/bad_r20_12.bin', 'rb').read()
m.reset(); patch(m, 'game'); m.write(lst, blob); b, r, p0 = go(m, c, 0x3cfb80, vp); w = struct.unpack('>%dI' % (len(b) // 4), b); i = 0; last = []
while i < len(w):
    h = w[i]
    if h & 0xe0000003 == 0x20000000 or h & 3 == 1: print('jump at', i, '%x' % h); break
    if h & 3: print('at', i, ' '.join('%x' % x for x in w[max(0, i - 24):i + 12]), '| last headers', last[-8:]); i += 1; continue
    k = h >> 18 & 2047; last.append('%d:%x*%d' % (i, h & 0xfffc, k)); i += 1 + k
print([(ty, fl, blob[p + 8] if ty == 5 else (blob[p + 18], blob[p + 19]) if ty == 23 else '') for p, ty, fl, sz in parse(blob)][:120])
m.close()
