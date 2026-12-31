"""cmdseq.py record step [first draw] [draws]: the raw commands of a recorded picture in one step, readable, with addresses (what is set between two draw calls)"""
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/src')
from cmdscan import *
N = {0x100: 'NOP', 0x110: 'WAIT_FOR_IDLE', 0x64: 'SEM_OFFSET', 0x68: 'SEM_ACQUIRE', 0x6c: 'SEM_RELEASE', 0x194: 'DMA_COLOR_B', 0x18c: 'DMA_COLOR_A', 0x198: 'DMA_ZETA', 0x200: 'RT_HORIZ', 0x204: 'RT_VERT', 0x208: 'SURFACE_FORMAT', 0x20c: 'PITCH_A', 0x210: 'OFFSET_A', 0x214: 'OFFSET_Z',
0x220: 'RT_ENABLE', 0x22c: 'PITCH_Z', 0x234: 'INVALIDATE_ZCULL', 0x300: 'DITHER', 0x304: 'ALPHA_TEST_EN', 0x308: 'ALPHA_FUNC', 0x30c: 'ALPHA_REF', 0x310: 'BLEND_EN', 0x314: 'BLEND_SRC', 0x318: 'BLEND_DST', 0x320: 'BLEND_EQ', 0x324: 'COLOR_MASK', 0x328: 'STENCIL_EN', 0x380: 'DEPTH_BOUNDS_EN', 0x384: 'DB_MIN', 0x388: 'DB_MAX',
0x8c0: 'SCISSOR_H', 0x8c4: 'SCISSOR_V', 0x8e4: 'FP_ADDRESS', 0x900: 'VTXTEX_OFFSET', 0xa00: 'VIEWPORT_H', 0xa04: 'VIEWPORT_V', 0xa60: 'POLY_OFFS_P', 0xa64: 'POLY_OFFS_L', 0xa68: 'POLY_OFFS_F', 0xa6c: 'DEPTH_FUNC', 0xa70: 'DEPTH_WRITE', 0xa74: 'DEPTH_TEST_EN', 0xa78: 'PO_FACTOR', 0xb40: 'TEX_COORD_CTL', 0x142c: 'USER_CLIP', 0x1438: 'CLEAR_ZCULL', 0x1454: 'FREQ_DIV', 0x1710: 'INVAL_VTX_CACHE', 0x1714: 'INVAL_VTX_FILE', 0x1718: '?1718',
0x1740: 'VTX_FORMAT', 0x1680: 'VTX_OFFSET', 0x17c8: 'ZPIX_RESET', 0x17cc: 'ZPIX_EN', 0x1800: 'REPORT', 0x1808: 'BEGIN_END', 0x1814: 'DRAW_ARRAYS', 0x181c: 'IDX_ADDRESS', 0x1820: 'IDX_FORMAT', 0x1824: 'DRAW_INDEX', 0x1828: 'POLYGON_FRONT', 0x1830: 'CULL_FACE', 0x1834: 'FRONT_FACE', 0x183c: 'CULL_EN', 0x1b00: 'TEX_CTL3', 0x1d60: 'FP_CONTROL', 0x1d78: 'ANTI_ALIAS', 0x1d7c: '?1d7c', 0x1d84: 'ZCULL_EN', 0x1d8c: 'CLEAR_Z', 0x1d90: 'CLEAR_COLOR', 0x1d94: 'CLEAR', 0x1e9c: 'VP_LOAD', 0x1ea0: 'VP_START', 0x1ea4: 'ZCULL_CTL0', 0x1ea8: 'ZCULL_CTL1', 0x1eac: 'SCULL', 0x1e94: 'VP_CONTROL?', 0x1efc: 'VC_LOAD', 0x1fd8: 'INVAL_TEXTURE', 0x1ff0: 'VTX_ATTR_IN', 0x1ff4: 'VTX_ATTR_OUT', 0x1fc0: 'VP_TIMEOUT'}
def nm(x):
    if 0x1a00 <= x < 0x1c00: return 'TEX%d_%s' % ((x - 0x1a00) >> 5, ('OFFSET FORMAT ADDRESS CONTROL0 CONTROL1 FILTER RECT BORDER'.split())[(x & 31) >> 2])
    if 0x1840 <= x < 0x1880: return 'TEX%d_CONTROL3' % ((x - 0x1840) >> 2)
    if 0x1680 <= x < 0x16c0: return 'VTX%d_OFFSET' % ((x - 0x1680) >> 2)
    if 0x1740 <= x < 0x1780: return 'VTX%d_FORMAT' % ((x - 0x1740) >> 2)
    if 0xb40 <= x < 0xb80: return 'TEXCTL%d' % ((x - 0xb40) >> 2)
    if 0xb80 <= x < 0xc00: return 'VP_CODE'
    if 0x1f00 <= x < 0x1f80: return 'VC%d' % ((x - 0x1f00) >> 2)
    if 0x1f80 <= x < 0x2000: return 'VC%d' % ((x - 0x1f00) >> 2)
    return N.get(x, '%04x' % x)
if __name__ == '__main__':
    m = Mem(A[0]); st = int(A[1]); f = int(A[2]) if len(A) > 2 else 0; cnt = int(A[3]) if len(A) > 3 else 1; H = frame_start(m); base, slot, ng = m.h[14], m.h[15], len(NAMES)
    best = max(H, key=lambda s: sum(c['words'] for c in scan(m, s)[0].values())); step = []; d = 0
    for a, me, V in walk(m, best):
        if isinstance(me, str): print(a, me); break
        if me >= 0x20000:
            if step and step[-1] == st and f <= d < f + cnt: print('%08x %s %x' % (a, 'LISTE FREMD' if me == 0x20000 else 'AUFRUF', V[0]))
            continue
        ni = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if step and step[-1] == k >> 1:
                        if step[-1] == st: print('Ende des Schritts nach %d Aufrufen' % d); break
                        step.pop()
                else: step.append(k >> 1)
        if not step or step[-1] != st: continue
        if f <= d < f + cnt:
            o = []; i = 0
            while i < len(V):
                x = me if ni else me + 4 * i; n = nm(x); j = i
                while j + 1 < len(V) and nm(me if ni else me + 4 * j + 4) == n: j += 1
                o.append('%s=%s' % (n, ' '.join('%08x' % v for v in V[i:min(j + 1, i + 4)]) + (' ..(%d)' % (j + 1 - i) if j + 1 - i > 4 else ''))); i = j + 1
            print('%08x ' % a + '  '.join(o)[:400])
        if me == 0x1808 and V[-1] == 0: d += 1
