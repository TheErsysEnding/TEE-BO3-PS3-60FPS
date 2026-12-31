"""windows.py: the small pictures of the HUD (target 006e0000, 1024 x 544, step 46) in the snapshots of the running game: which rectangles are drawn (scissor), which are read later by the 2D part (texture coordinates).
Every read texel (with its neighbours for the filter) must lie inside the rectangle that the game works out for the clear: union of all windows, 2 pixels more on every side"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/post'); sys.argv = ['x', 'fire', '3000ce8c']; sys.dont_write_bytecode = True
from hud1 import *
def lists(m):
    """starts of all commands 'target 006e0000' in the command memory"""
    b, n, d, o = [r for r in m.R if r[0] == 0x30000000][0]; H = []; k = d.find(struct.pack('>I', 0x6e0000), o, o + 0x40000)
    while k >= 0:
        a = b + k - o
        if k % 4 == 0 and m.u(a - 12) in (0x00180208, 0x00200208, 0x00140208, 0x000c0208, 0x00100208): H.append(a - 12)
        k = d.find(struct.pack('>I', 0x6e0000), k + 1, o + 0x40000)
    return H
for sn in ('fire', 'r20'):
    m = S(sn); H = lists(m); print(sn, 'small targets set at', ['%x' % h for h in H])
    for h in H:
        try: D = draws(m, h, 200)
        except Exception as e: print('  %x not readable (%s)' % (h, e)); continue
        win = set(); clr = None; read = []; bad = 0; nd = 0
        for a, k, G, x in D:
            if k.startswith('CLEAR') and G.get(0x210) == 0x6e0000: clr = (G.get(0x8c0), G.get(0x8c4), k)
            if k != 'DRAW': continue
            if G.get(0x210) == 0x6e0000: nd += 1; s, t = G.get(0x8c0, 0), G.get(0x8c4, 0); win.add((s & 0xffff, t & 0xffff, s >> 16, t >> 16)); continue
            if G.get(0x1a00) == 0x6e0000:
                I, A = verts(m, G, x); uv = [z for i, z in A.items() if z is not None and i in (3, 8, 9)]
                read.append((a, [np.round(z[:4], 5).tolist() for z in uv], G.get(0x1a18), G.get(0x1a14)))
        if not win: continue
        x0, y0 = min(w[0] for w in win) - 2, min(w[1] for w in win) - 2; x1, y1 = max(w[0] + w[2] for w in win) + 2, max(w[1] + w[3] for w in win) + 2
        print('  %x: %d draws in windows %s; clear %s; rectangle for the clear %d,%d..%d,%d = %d of 557056 pixels' % (h, nd, sorted(win), clr and ['%x' % c if not isinstance(c, str) else c for c in clr], x0, y0, x1, y1, (x1 - max(x0, 0)) * (y1 - max(y0, 0))))
        for r in read: print('     read at %x' % r[0], r[1], 'size %x filter %x' % (r[2], r[3]))
