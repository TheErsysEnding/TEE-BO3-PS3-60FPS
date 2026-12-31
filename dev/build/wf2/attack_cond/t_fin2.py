"""t_fin2.py: why does the two view run of r20 keep the mask? (lists that 3c6b40 runs, work words, kinds of draws)"""
import dis, inspect                                            # first: another folder in the path has a dis.py of its own
import sys; sys.argv = ['x']
import io, contextlib
src = open('t_fin.py').read().split("t_d2.patch = patch")[0]; exec(src)
for sn in ('r20', 'fire'):
    m, c = machine(sn); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); L = []
    print(sn, 'view list %x common list %x' % (m.r32(vp + 1888), m.r32(g + 0xdaae0)), 'dac6c %x' % m.r32(g + 0xdac6c))
    for v in ('game', 'part'):
        m.reset(); patch(m, v); m.w32(g + 0xdac68, 2); m.w32(g + 0xdac6c, m.r32(g + 0xdac6c) | 18); G = G0
        for k in range(2):
            b, r, p0 = go(m, c, 0x3c6b40); R, G, C = drawcmp.draws(m, t_d2.flat(m, b), G); D = [d for d in R if d[0] == 'DRAW']
            print('  ', v, k, len(D), 'mask draws', [i for i, d in enumerate(D) if drawcmp.useless(d)], 'clears', [d[1] for d in R if d[0] == 'CLEAR'], 'work', m.r32(WK['mask'], 5), 'last', ['%x' % d[2].get(0x1a00, 0) for d in D[-3:]])
    m.close()
