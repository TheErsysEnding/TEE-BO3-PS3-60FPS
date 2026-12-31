"""Depth-cull settings in a recorded picture: every change of the methods that matter, with the drawing step.  zc.py name"""
import sys, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from cmdscan import *
N = {0x1d84: 'ZCULL_EN', 0x1ea4: 'ZCULL_CONTROL0', 0x1ea8: 'ZCULL_CONTROL1', 0x1eac: 'SCULL_CONTROL', 0x1fd8: 'INVALIDATE_ZCULL', 0xa1c: 'ZCULL_SYNC', 0xa6c: 'DEPTH_FUNC', 0xa70: 'DEPTH_MASK', 0xa74: 'DEPTH_TEST', 0x1d78: 'ZMINMAX', 0x1d7c: 'AA_CONTROL', 0x1d80: 'SURFACE_COMPRESSION', 0x1d94: 'CLEAR', 0x1804: 'ZCULL_STATS', 0x304: 'ALPHA_TEST', 0x328: 'STENCIL_TEST', 0x208: 'SURFACE_FORMAT', 0x20c: 'PITCH_A', 0x210: 'COLOR_A', 0x214: 'ZETA', 0x194: 'DMA_COLOR_A', 0x198: 'DMA_ZETA', 0x220: 'COLOR_TARGET', 0x22c: 'PITCH_Z', 0x200: 'CLIP_H', 0x204: 'CLIP_V', 0x1d60: 'SHADER_CONTROL', 0x32c: 'STENCIL_MASK', 0x348: 'STENCIL2', 0xa60: 'POLYOFS_P', 0xa64: 'POLYOFS_L', 0xa68: 'POLYOFS_F', 0x310: 'BLEND', 0x380: 'DEPTH_BOUNDS', 0x17cc: 'ZPASS_COUNT', 0x1d8c: 'CLEAR_Z'}
def run(name, quiet=(0x1d60,)):
    m = Mem(name); H = frame_start(m); start = max(H, key=lambda s: sum(c['words'] for c in scan(m, s)[0].values())); base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []; cur = {}; O = []; cnt = collections.Counter()
    for a, me, V in walk(m, start):
        if isinstance(me, str): O.append(('?', me)); break
        if me >= 0x20000 and me < 0x30000: continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k == 3: break
                else: st.append(k >> 1); O.append(('==', k >> 1, NAMES[k >> 1][1] if k >> 1 < len(NAMES) else ''))
            continue
        for i, v in enumerate(V):
            x = me if non else me + 4 * i
            if x in N:
                if x == 0x1d60: v = v & 0xffff
                if cur.get(x) != v or x in (0x1d94, 0x1fd8, 0xa1c): cur[x] = v; O.append((N[x], '%x' % v))
            if x == 0x1808 and v: cnt[st[-1] if st else -1, tuple(cur.get(q) for q in (0xa6c, 0xa70, 0xa74, 0x304, 0x1d60, 0x310))] += 1
    return O, cnt
if __name__ == '__main__':
    O, cnt = run(sys.argv[1]); last = None; n = 0
    for o in O:
        if o[0] == '==': print('\n=== Schritt', o[1], o[2]); continue
        if o[0] in ('SHADER_CONTROL', 'BLEND', 'ALPHA_TEST', 'DEPTH_MASK', 'DEPTH_FUNC', 'POLYOFS_F') and len(sys.argv) < 3: continue
        print(o[0], o[1], end='; ')
    print(); print('Schritt, (Tiefenfunktion, Tiefe schreiben, Test, Alphatest, Shader-Steuerung, Mischen): Aufrufe')
    for k, c in sorted(cnt.items(), key=lambda t: (t[0][0], -t[1])): print(k[0], ['%x' % v if v is not None else '-' for v in k[1]], c)
