"""which materials / technique sets use the pixel program of the thermal glow program"""
import sys, struct; sys.path[:0] = ['@BO3@/build/wf2/fpload']; from snapmem import Snap
for n in ('r20c', 'fire'):
    s = Snap(n)
    for a in (0x1987248, 0x198723c, 0x1987230, 0x1987224, 0x1987218, 0x1987228):
        m = s.u32(a); ts = s.u32(m + 24); t = s.u32(ts + 20); e = s.u32(t + 16); print(n, '%x' % a, 'material', s.cs(s.u32(m)), 'set %x' % ts, s.cs(s.u32(ts)), 'tech', s.cs(s.u32(t)), 'prog %x' % e, s.cs(s.u32(e)), 'head %x place %x len %x' % (s.u32(e + 4), s.u32(e + 8), s.u32(e + 12)), 'headw %x %x' % (s.u32(s.u32(e + 4)), s.u32(s.u32(e + 4) + 12)))
    e0 = s.u32(s.u32(s.u32(s.u32(0x1987248) + 24) + 20) + 16); pool, sz, cnt = s.u32(0x14f2780 + 24 * 9), 160, s.u32(0x14f2780 + 24 * 9 + 8); fr = set(); f = s.u32(0x14f2780 + 24 * 9 + 20)
    while f: fr.add(f); f = s.u32(f)
    U = []
    for i in range(cnt):
        ts = pool + 160 * i
        if ts in fr: continue
        for k in range(37):
            t = s.u32(ts + 12 + 4 * k)
            if t and s.u32(t + 16) == e0: U.append((ts, s.cs(s.u32(ts)), k))
    print('   sets with this program:', [('%x' % a, b, k) for a, b, k in U]); pool, cnt = s.u32(0x14f2780 + 24 * 6), s.u32(0x14f2780 + 24 * 6 + 8); fr = set(); f = s.u32(0x14f2780 + 24 * 6 + 20)
    while f: fr.add(f); f = s.u32(f)
    TS = {u[0] for u in U}; print('   materials:', [('%x' % (pool + 40 * i), s.cs(s.u32(pool + 40 * i))) for i in range(cnt) if pool + 40 * i not in fr and s.u32(pool + 40 * i + 24) in TS])
