import sys, collections; sys.dont_write_bytecode = True
src = open('near_jobs.py', encoding='utf8').read(); sys.argv = ['x']; exec(src[:src.index("T0 = 0; bad = 0")]); T0 = 0
s, view, fb, sw = S[0]; snap(s)
for mode in (0, 2):
    V_.w = lambda a: fb if a == 0xe0be58 else W0(a); m = c.Mem(OUT + 'lold19_%s_%d_2.bin' % (s, mode)); start = V_.w(fb + 0xda2d0 + 128 + 48 * 2 + 8); Q, _ = c.records(m, 2); n = 0; print('mode', mode)
    for a, me, V in c.walk(m, start, Q):
        if isinstance(me, str): break
        if n == 375: print('  %x %05x n %d %s %s' % (a, me, len(V), 'written by the job' if a & ~15 in m.P else 'MEMORY COPY', ' '.join('%08x' % x if isinstance(x, int) else str(x)[:8] for x in V[:9])))
        if me == 0x1808 and V[0] == 0: n += 1
        if n > 375: break
