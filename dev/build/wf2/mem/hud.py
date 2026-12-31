"""hud.py rec: draws of the 2D step of a recording: size on the screen, texture, blending, program"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
import glob
for rec in sys.argv[1:]:
    try: m = Mem(rec)
    except Exception as e: print(rec, e); continue
    print('==', rec, ' '.join('%x+%x' % r[:2] for r in m.R), 'base', m.h[14], 'slot', m.h[15]); base, slot = m.h[14], m.h[15]
    try: H = starts(m)
    except Exception as e: print('no start', e); continue
    G = {}; C = {}; st = []; cur = None; n = 0; t = {}
    for h in H[:3]:
        for a, me, V in walk(m, h):
            if isinstance(me, str): break
            k = me & 0xffff; ni = me >> 16 & 1
            if me == 0x20001: continue
            if k == 0x1800:
                q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
                if 0 <= q < 96:
                    if q & 1: st = [x for x in st if x != q >> 1]
                    else: st.append(q >> 1)
                continue
            if k == 0x1efc:
                for i, v in enumerate(V[1:]): C[4 * V[0] + i] = v
                continue
            for i, v in enumerate(V):
                x = k if ni else k + 4 * i
                if x == 0x1808:
                    if v: cur = [v, []]
                    elif cur:
                        if st and st[-1] == 2 or (2 in st):
                            cnt = sum(c for f, c in cur[1]); at = [(j, G.get(0x1740 + 4 * j, 0), G.get(0x1680 + 4 * j, 0)) for j in range(16) if G.get(0x1740 + 4 * j, 0) >> 4 & 15]
                            j, f, o = at[0] if at else (0, 0, 0); s = f >> 8 & 255; p = []
                            for c0, c in cur[1]:
                                for z in range(min(c, 64)):
                                    b = m.b((0x30000000 if o >> 31 else 0xc0000000) + (o & 0x7fffffff) + s * (c0 + z), 8) if cur[2] == 'a' else None
                                    if b: p.append(struct.unpack('>2f', b))
                            box = '%.0f..%.0f %.0f..%.0f' % (min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p)) if p else '?'
                            print('  %3d at %x prim %d count %4d fp %8x blend %x %08x mask %x target %x tex %x %x | attr %x %x | %s' % (n, a, cur[0], cnt, G.get(0x8e4, 0), G.get(0x310, 0), G.get(0x314, 0), G.get(0x324, 0), G.get(0x210, 0), G.get(0x1a00, 0), G.get(0x1a18, 0), f, o, box)); n += 1
                        cur = None
                elif x in (0x1824, 0x1814):
                    if cur:
                        cur[1].append((v & 0xffffff, (v >> 24) + 1))
                        if len(cur) == 2: cur.append('a' if x == 0x1814 else 'i')
                else: G[x] = v
        if n: break
