"""full state of the mask draw and of the two stencil clears in the running HUD (fire snapshot) and in the recordings"""
import sys
from hud1 import *
n = 0
KEYS = {0x208: 'surface fmt', 0x20c: 'pitch A/Z', 0x210: 'A offset', 0x214: 'Z offset', 0x22c: 'pitch Z', 0x194: 'dma A', 0x198: 'dma Z', 0x300: 'dither', 0x304: 'atest', 0x310: 'blend', 0x314: 'src', 0x318: 'dst', 0x324: 'colour mask', 0x328: 'st en', 0x32c: 'st wmask', 0x330: 'st func', 0x334: 'st ref', 0x338: 'st fmask', 0x33c: 'st fail', 0x340: 'st zfail', 0x344: 'st zpass', 0x348: '2side', 0xa6c: 'z func', 0xa70: 'z write', 0xa74: 'z test', 0xa68: 'shade', 0x1830: 'cull face', 0x1834: 'front', 0x183c: 'cull en', 0x1d8c: 'clear z', 0x1d90: 'clear col', 0x8c0: 'sc x', 0x8c4: 'sc y', 0x1d60: 'ctl', 0x1d7c: 'aa', 0x1d84: 'zcull st'}
for a, k, G, x in D:
    if k == 'DRAW': n += 1
    if (k == 'DRAW' and n in (11, 12, 13, 15, 62)) or k.startswith('CLEAR'): print('%2d %x %s: %s' % (n, a, k, '  '.join('%s %x' % (nm, G.get(r, -1)) for r, nm in KEYS.items())))
