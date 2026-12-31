import sys, collections; sys.dont_write_bytecode = True
src = open('near_jobs.py', encoding='utf8').read(); sys.argv = ['x']; exec(src[:src.index("T0 = 0; bad = 0")]); T0 = 0
s, view, fb, sw = S[0]; snap(s)
def trace(mode, lo, hi):
    V_.w = lambda a: fb if a == 0xe0be58 else W0(a); m = c.Mem(OUT + 'lold19_%s_%d_2.bin' % (s, mode)); start = V_.w(fb + 0xda2d0 + 128 + 48 * 2 + 8); Q, _ = c.records(m, 2); n = 0; print('mode', mode)
    for a, me, V in c.walk(m, start, Q):
        if isinstance(me, str): break
        if me == 0x1efc and V[0] in range(372, 512) and lo <= n <= hi: print('  draw', n, '%x' % a, 'constants', V[0], 'to', V[0] + (len(V) - 1) // 4 - 1, ' '.join('%08x' % x for x in V[1:21]))
        if me == 0x20001 and lo <= n <= hi: print('  draw', n, 'call %x' % V[0])
        if me == 0x1808 and V[0] == 0: n += 1
trace(0, 306, 313); trace(2, 5, 14)
