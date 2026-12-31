"""never.py rec: every method (register) of the 3D class that is written inside the recorded picture with all its values and counts; and the ones of the known list that are never written"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
rec = sys.argv[1]; m = Mem(rec); H = starts(m); base, slot, ng = m.h[14], m.h[15], len(NAMES)
KN = {0x1d8: '?', 0x234: 'INVALIDATE_ZCULL', 0x238: 'CYL_WRAP', 0x23c: 'CYL_WRAP1', 0x2bc: 'WINDOW_CLIP_TYPE', 0x300: 'DITHER', 0x368: 'SHADE_MODE', 0x36c: 'BLEND_EN_MRT', 0x370: 'COLOR_MASK_MRT', 0x374: 'LOGIC_OP', 0x380: 'DEPTH_BOUNDS_EN', 0x3b0: 'CONTROL0', 0x3b8: 'LINE_WIDTH', 0x3bc: 'LINE_SMOOTH', 0x3c0: 'ANISO_SPREAD', 0x8cc: 'FOG_MODE', 0xb00: 'TEXTURE_CONTROL2', 0x1428: 'SPECULAR_EN', 0x142c: 'TWO_SIDE', 0x1438: 'CLEAR_ZCULL', 0x1450: 'PERFORMANCE_PARAMS', 0x1454: 'FLAT_SHADE_OP', 0x145c: 'EDGE_FLAG', 0x1478: 'USER_CLIP', 0x147c: 'POLY_STIPPLE', 0x1710: 'INVAL_VERTEX_CACHE_FILE', 0x1718: 'PIPE_NOP', 0x1738: 'BASE_OFFSET', 0x173c: 'BASE_INDEX', 0x17cc: 'ZPASS_COUNT_EN', 0x1804: 'ZCULL_STATS_EN', 0x1838: 'POLY_SMOOTH', 0x1d64: 'INDEXED_CONST_LIMITS', 0x1d78: 'ZMIN_MAX', 0x1d7c: 'ANTI_ALIASING', 0x1d80: 'SURFACE_COMPRESSION', 0x1d84: 'ZCULL_EN', 0x1d88: 'SHADER_WINDOW', 0x1da4: 'CLIP_ID_TEST', 0x1dac: 'RESTART_EN', 0x1db0: 'RESTART', 0x1db4: 'LINE_STIPPLE', 0x1e94: 'TRANSFORM_EXEC_MODE', 0x1ea4: 'ZCULL_CONTROL0', 0x1ea8: 'ZCULL_CONTROL1', 0x1eac: 'SCULL_CONTROL', 0x1ee0: 'POINT_SIZE', 0x1ee4: 'POINT_PARAMS_EN', 0x1ee8: 'POINT_SPRITE', 0x1ef8: 'TRANSFORM_TIMEOUT', 0x1fc0: 'FREQ_DIVIDER_OP', 0x1fc4: 'ATTRIB_COLOR', 0x1fc8: 'ATTRIB_TEXCOORD', 0x1fcc: 'ATTRIB_TEXCOORD_EX', 0x1fd0: 'UCLIP0', 0x1fd4: 'UCLIP1', 0x1fd8: 'INVALIDATE_L2', 0x1fe0: 'REDUCE_DST_COLOR', 0x1fe4: '?', 0x1fe8: 'NO_PARANOID_TEXTURE_FETCHES', 0x1fec: 'SHADER_PACKER', 0x1ff8: 'BRANCH_BITS', 0x1a8: 'DMA_REPORT', 0x1ac: 'DMA_CLIP_ID', 0x1b0: 'DMA_CULL_DATA', 0x110: 'WAIT_FOR_IDLE', 0x140: 'PM_TRIGGER', 0x100: 'NOP', 0x104: 'NOTIFY', 0x1d6c: 'SEM_OFFSET', 0x1d70: 'BACKEND_SEM', 0x1d74: 'TEXTURE_SEM'}
for s in H:
    V0 = collections.defaultdict(collections.Counter); st = []; S0 = collections.defaultdict(set); n = 0
    for a, me, V in walk(m, s):
        n += 1
        if isinstance(me, str): break
        if me >= 0x20000: continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k in (1, 3): break
                else: st.append(k >> 1)
                continue
        if me >= 0x2000: V0[me][V[0] if V else 0] += 1; S0[me].add(st[-1] if st else 99); continue
        for i, v in enumerate(V):
            x = me if non else me + 4 * i
            V0[x][v] += 1; S0[x].add(st[-1] if st else 99)
    if n < 1000: continue
    print('== start', hex(s), n, 'methods')
    skip = lambda x: 0xb80 <= x < 0xc00 or 0x1680 <= x < 0x16c0 or 0x1740 <= x < 0x1780 or 0x1a00 <= x < 0x1c00 or 0x1f00 <= x < 0x1f80 or 0x1840 <= x < 0x1880 or x in (0x1efc, 0x1824, 0x1814, 0x181c, 0x8e4, 0x1818, 0x1800)
    for x in sorted(V0):
        if not skip(x): print('%04x %-22s %d values: %s | steps %s' % (x, KN.get(x, ''), len(V0[x]), '  '.join('%08x x%d' % q for q in V0[x].most_common(8)), sorted(S0[x])))
    print('never written:', '  '.join('%04x %s' % (x, n) for x, n in sorted(KN.items()) if x not in V0)); break
