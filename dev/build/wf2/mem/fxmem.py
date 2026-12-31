"""fxmem.py rec step [step..]: per draw of a step: shaded / written pixels (simulator list stat_draws), textures with size, format, memory, levels, filter and bias, blending, vertex memory. Question: what does the chip read and write for these pixels, and from which memory?"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
F = {0x81: 'B8', 0x82: '1555', 0x83: '4444', 0x84: '565', 0x85: '8888', 0x86: 'DXT1', 0x87: 'DXT3', 0x88: 'DXT5', 0x8b: 'G8B8', 0x90: 'D24', 0x92: 'D16', 0x94: 'X16', 0x95: 'Y16X16', 0x9a: 'FP16x4', 0x9b: 'FP32x4', 0x9c: 'R32F', 0x9e: 'D8R8G8B8', 0x9f: 'Y16X16F'}
def run(rec, steps):
    m = Mem(rec); base, slot = m.h[14], m.h[15]; G = {}; st = set(); cur = None; n = {}; out = []
    for h in starts(m):
        for a, me, V in walk(m, h):
            if isinstance(me, str): break
            k = me & 0xffff; ni = me >> 16 & 1
            if me == 0x20001: continue
            if k == 0x1800:
                q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
                if 0 <= q < 96:
                    if q & 1: st.discard(q >> 1)
                    else: st.add(q >> 1); n[q >> 1] = 0
                continue
            if k == 0x1efc: continue
            for i, v in enumerate(V):
                x = k if ni else k + 4 * i
                if x == 0x1808:
                    if v: cur = [v, 0]
                    elif cur:
                        s = [z for z in st if z in steps]
                        if s:
                            s = s[0]; t = []
                            for u in range(16):
                                b = 0x1a00 + 32 * u
                                if G.get(b + 12, 0) >> 31:
                                    f = G.get(b + 4, 0); r = G.get(b + 24, 0); fi = G.get(b + 20, 0); c0 = G.get(b + 12, 0); fm = f >> 8 & 0xff
                                    t.append('t%d %dx%d %s%s%s L%d %s lod %.1f-%.1f an%d fi%x/%x bias%.2f @%x' % (u, r >> 16, r & 0xffff, F.get(fm & 0x9f | 0x80, '%x' % fm), '' if fm & 0x20 == 0 else ' lin', '' if fm & 0x40 == 0 else ' un', f >> 16 & 0xffff, 'CHIP' if f & 3 == 1 else 'MAIN', (c0 >> 19 & 0xfff) / 256, (c0 >> 7 & 0xfff) / 256, c0 >> 4 & 7, fi >> 16 & 7, fi >> 24 & 7, ((fi & 0x1fff) ^ 0x1000) / 256 - 16, G.get(b, 0)))
                            out.append((s, n[s], a, cur[1], G.get(0x8e4, 0), G.get(0x310, 0), G.get(0x314, 0), G.get(0x318, 0), G.get(0x304, 0), G.get(0x308, 0), G.get(0x30c, 0), G.get(0xa6c, 0), G.get(0xa70, 0), G.get(0x208, 0), G.get(0x210, 0), G.get(0x324, 0), t)); n[s] += 1
                        cur = None
                elif x in (0x1824, 0x1814):
                    if cur: cur[1] += (v >> 24) + 1
                else: G[x] = v
    return out
if __name__ == '__main__':
    rec = sys.argv[1]; steps = [int(x) for x in sys.argv[2:]]; S = {}
    for l in open('@BO3@/build/wf2/sim/stat_draws_%s.txt' % rec if len(sys.argv) < 0 else '@BO3@/build/wf2/sim/stat_draws.txt'):
        p = l.split()
        if p and p[0].isdigit(): S[int(p[1]), int(p[2])] = p
    for r in run(rec, steps):
        q = S.get((r[0], r[1])); print('%d:%d n %d fp %x blend %x %08x %08x alphatest %x %x %x depth %x/%x fmt %x target %x mask %x' % (r[0], r[1], r[3], *r[4:16]))
        for t in r[16]: print('      ', t)
