"""unit3.py: whole recorded pictures: does any draw behind the colour correction read words of texture unit 3 (1a60..1a7c, 184c) or the mask of the second target (370) that were written before it?"""
import sys, struct; REC = sys.argv[1:] or ['frame1', 'frame2', 'frame3']; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
import pm
for rec in REC:
    m = pm.M(rec, None); st = m.R; start = None
    ss = pm.starts(m); W = {}; n = 0; cc = None; bad = []; use = 0; m370 = []; tg = set(); on = miss = 0
    for a, h, v in pm.walk(m, ss[0] if isinstance(ss, (list, tuple)) else ss):
        if not isinstance(h, int) or not v: continue
        r = h & 0xfffc; inc = not h & 0x40000000
        for k, x in enumerate(v):
            q = r + 4 * k if inc else r
            if 0x1a60 <= q < 0x1a80 or q == 0x184c: W[q] = (n, x)
            if q == 0x370: m370.append((n, x))
            if q == 0x220: tg.add(x)
            if q == 0x8e4 and x & ~3 in (0x31dc980, 0x31dcd00): cc = n + 1
            if q == 0x1808 and x:
                n += 1; e = W.get(0x1a6c, (0, 0))
                if e[1] >> 31:
                    on += 1
                    miss += any(k not in W for k in (0x1a60, 0x1a64, 0x1a68, 0x1a70, 0x1a74, 0x1a78, 0x184c))
                    if cc and n > cc:
                        use += 1; old = [hex(k) for k in (0x1a60, 0x1a64, 0x1a68, 0x1a70, 0x1a74, 0x1a78, 0x184c) if W.get(k, (-1,))[0] < cc]
                        if old: bad.append((n, old))
    print(rec, 'draws', n, 'colour correction = draw', cc, '; draws with unit 3 on: %d, behind the colour correction %d, with words from before it:' % (on, use), bad[:5], len(bad), '; draws that use words from the picture before: %d' % miss, '; writes of 370:', m370[:4], len(m370), '; values of 220:', sorted(tg))
