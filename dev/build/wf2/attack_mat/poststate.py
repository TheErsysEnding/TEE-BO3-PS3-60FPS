"""registers of the chip at the last glow pass and at the colour correction of a recorded picture"""
import sys, struct; rec = sys.argv[1] if len(sys.argv) > 1 else 'frame2'; sys.argv = ['x']
sys.path[:0] = ['@BO3@/build/wf2/mem']
from frame import Mem, walk, starts
F = Mem(rec); R = {}; hit = None; done = 0; NAM = {0x300: 'dither', 0x304: 'alpha test', 0x308: 'alpha func', 0x30c: 'alpha ref', 0x310: 'blend', 0x314: 'sfactor', 0x318: 'dfactor', 0x320: 'blend eq', 0x324: 'colour mask', 0x328: 'stencil', 0x348: 'two sided stencil', 0x374: 'logic op', 0xa6c: 'depth func', 0xa70: 'depth write', 0xa74: 'depth test', 0x1fec: 'packer', 0x1fe8: '1fe8', 0x1fdc: '1fdc', 0x368: 'shade', 0x370: 'blend mrt', 0x36c: 'mrt blend en', 0x1d60: 'fp control', 0x1d7c: 'msaa ctl', 0x208: 'format', 0x20c: 'pitch', 0x210: 'colour a', 0x220: 'target', 0x1a00: 't0 offset', 0x1a04: 't0 format', 0x1a08: 't0 address', 0x1a0c: 't0 ctl0', 0x1a10: 't0 remap', 0x1a14: 't0 filter', 0x1a18: 't0 rect', 0x1a1c: 't0 border', 0x1840: 't0 ctl3', 0x8c0: 'scissor h', 0x8c4: 'scissor v', 0x380: 'depth bounds', 0x1e94: '1e94', 0x1e98: '1e98', 0x1d84: '1d84', 0x1d88: 'window', 0x142c: 'poly', 0x183c: 'cull', 0x1830: 'cull face', 0xa1c: 'twoside', 0x1ff0: '1ff0', 0x1ff4: 'inputs', 0x1fc0: '1fc0', 0x1ee0: '1ee0', 0xb40: 'tex ctl', 0xb44: 'b44', 0x8e4: 'program', 0x1d64: '1d64', 0x1d6c: 'sem', 0x1d78: 'zcull', 0x1d80: '1d80'}
for a, k, v in walk(F, starts(F)[0]):
    if not isinstance(k, int): continue
    me = k & 0xfffc
    if me == 0x1808 and v[0]: hit = (R.get(0x210), R.get(0x1a00), R.get(0x1a20))
    if me == 0x1808 and not v[0] and hit:
        w = None
        if hit[0] == 0x64c000 and hit[1] == 0x610000: w = 'last glow pass'
        if hit[1] == 0x64c000 and hit[2] == 0x2e50000: w = 'colour correction'
        if w: print('==', rec, w, 'at %x' % a, ' '.join('%s=%s' % (n, '-' if R.get(r) is None else '%x' % R[r]) for r, n in NAM.items())); done += 1
        if w == 'colour correction': break
    for i, x in enumerate(v): R[me if k & 0x10000 else me + 4 * i] = x
print('all registers never set until here:', ' '.join('%x' % r for r in sorted(NAM) if r not in R))
print('all registers set:', ' '.join('%x=%x' % (r, R[r]) for r in sorted(R) if r < 0x8c0 or 0x1d00 <= r < 0x2000))
