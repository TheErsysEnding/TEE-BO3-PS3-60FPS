"""t_d.py: own test of part D (mask.S of post / my mask2.S).
1. the whole output function 3c6b40 for two pictures one after the other, one view and 'two views' (field dac68 = 2): number of chip draws, counter 1987548
2. memory that differs between the game and the part behind one list
3. lists changed by chance (levels, masks, order, clears, extra pictures): the draws that can be seen must be the same"""
import dis, inspect                                            # first: another folder in the path has a dis.py of its own
import sys, struct, json, random; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post']
import ppcrun, drawcmp, pm
H = '@BO3@/build/wf2/attack_cond/'; AT, W = 0xd3a000, 0x2c9eac0; CNT = 0x1987548; ARG = sys.argv[1:]
SRC = {'post': '@BO3@/build/wf2/post/part/mask.S', 'mine': H + 'mask2.S'}
CODE = {k: ppcrun.ppc([p], AT, defs=('MASKW=%#x' % W,), out='attack_cond_mask') for k, p in SRC.items()}
G0 = {int(k, 16): v for k, v in json.load(open('@BO3@/build/wf2/post/res/state2d.json')).items()}
def machine(sn):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + sn); m.map(0x40100000, 0x100000)
    try: m.map(W & ~0xfff, 0x1000)
    except Exception: pass
    ctx = m.r32(0xa79bd4); c = m.r32(ctx + 160); m.w32(c + 8, 0x30100000); m.w32(c + 4, 0x30180000); m.hook(0xa3b684, ret=0); m.write(W, bytes(32)); m.keep(); return m, c
def patch(m, v, sw=0):
    m.write(W, struct.pack('>8I', 0, sw, 0, 0, 0, 0, 0, 0))
    if v == 'game': m.w32(0x3c69b8, 0x60650000); m.w32(0x3c6a24, 0x2c040000); return
    b, s = CODE[v]; m.write(AT, b)
    for a, n in ((0x3c69b8, 'cl_scan'), (0x3c6a24, 'cl_check')): m.w32(a, 0x48000001 | (s[n] - a) & 0x3fffffc)
def go(m, c, fn, *a):
    p0 = m.r32(c + 8); r = m.call(fn, *a); p1 = m.r32(c + 8); assert r.stop == 'ret' and not r.abi, (r, r.abi, r.msg); return m.read(p0, p1 - p0) if p1 > p0 else b'', r, p0
def parse(b):
    L = []; p = 0
    while b[p + 4]: L.append((p, b[p + 4], b[p + 5], struct.unpack_from('>I', b, p)[0])); p += L[-1][3]
    return L
if __name__ == '__main__':
    print({k: (len(v[0]), {x: hex(y) for x, y in v[1].items()}) for k, v in CODE.items()})
    for sn in ('r20', 'fire'):
        m, c = machine(sn); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst = m.r32(vp + 1888); print('==', sn, 'frame %x view %x list %x, field dac68 = %d, dac6c = %x, dvar %x -> %d' % (g, vp, lst, m.r32(g + 0xdac68), m.r32(g + 0xdac6c), m.r32(0x1974524), m.read(m.r32(0x1974524) + 8, 1)[0]))
        for mode in (0, 2):
            for v in ('game', 'post', 'mine'):
                m.reset(); patch(m, v); m.w32(g + 0xdac68, mode); o = []; G = G0
                m.w32(g + 0xdac6c, m.r32(g + 0xdac6c) | 18)
                for k in range(3):
                    b, r, p0 = go(m, c, 0x3c6b40); R, G, C = drawcmp.draws(m, b, G, p0); o.append('%d words %d draws %d clears counter %d last two draws: %s' % (len(b) // 4, sum(d[0] == 'DRAW' for d in R), sum(d[0] == 'CLEAR' for d in R), m.r32(CNT), [('%x' % d[2].get(0x1a00, 0), d[6]) for d in R if d[0] == 'DRAW'][-2:]))
                print(' mode %d %-5s' % (mode, v), ' || '.join(o))
        m.close()
