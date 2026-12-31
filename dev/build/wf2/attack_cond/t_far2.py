"""t_far2.py: c_mask and c_paint of far.S with own cases and with deliberate mistakes (the test has to find each of them).
run: one picture = c_mask (called like at 3cec20), another material drawn first (corners of it wait when 3c81a0 starts), 3c81a0, the same material again behind it"""
import dis, inspect                                            # first: another folder in the path has a dis.py of its own
import sys, struct; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post']; ARG = sys.argv[1:]; sys.argv = ['x']
from t_d import *; from t_d2 import flat
AF, CW = 0xd3a200, 0x2c9eae0; ST = 0x195ae70; MATP = 0x1980000 + 28852; SRCF = open(H + 'far.S', encoding='utf8').read(); PL = ((0x3cec20, 0x388000f3, 'c_mask'), (0x3db884, 0x60000000, 'c_paint'))
def build(src): p = H + 'out/farmut.S'; open(p, 'w', newline='\n', encoding='utf8').write(src); return ppcrun.ppc([p], AF, defs=('CWORK=%#x' % CW,), syms={'a425580': 0x425580}, out='attack_cond_far')
MUT = {'k1 state word of the material not kept in 1144': ('    stw 4,1144(31)              # the next', '    nop                         # the next'),
       'k2 flag not taken back': ('    stw 12,4(11)                # once per picture', '    nop'),
       'k3 old factors left in the word': ('    rlwinm 4,4,0,0,20\n', ''),
       'k4 any material': ('    cmpw 3,4\n    bnelr\n', '    cmpw 3,4\n'),
       'k5 material not asked': ('    lwz 12,28852(12)            # material', '    li 12,1\n    lis 12,408\n    addi 12,12,28852\n    nop #'),
       'k6 technique not asked': ('    lwz 12,20(12)\n    cmpwi 12,0\n    beq 1f\n', '    lwz 12,20(12)\n    cmpwi 12,0\n'),
       'k7 colour mask without alpha': ('    oris 4,4,0x1800\n', '    oris 4,4,0x0800\n'),
       'k8 switch the wrong way round': ('    li 4,243\n    cmpwi 12,0\n    bne 1f\n', '    li 4,243\n    cmpwi 12,0\n    beq 1f\n')}
V = {'game': None, 'right': build(SRCF)}
for k, (x, y) in MUT.items(): assert SRCF.count(x) == 1, k; V[k] = build(SRCF.replace(x, y))
def st(D): q = [D[2].get(k, 0) for k in (0x324, 0x310, 0x314, 0x318, 0x320)]; return tuple(q[:1] if not q[0] else q[:2] if not q[1] else q)   # no colour written: the rest does not count
BLACK = (0x1010101, 1, 0, 0, 0x80068006)
def tri(m, c, mat, col=0xffffffff):
    """a second material through the game's own functions: begin, three corners as 3c81a0 writes them, no flush = they wait"""
    r = m.call(0x3dbbe0, mat, 2, 261); assert r.stop == 'ret', r.msg
    n, k = m.r32((406 << 16) - 27348), m.r32((406 << 16) - 27352); b = (404 << 16) + 32032
    for i in range(3): m.w32(b + (n + i) * 32, *struct.unpack('>4I', struct.pack('>4f', (0, 1, 0)[i], (0, 0, 1)[i], 0, 1)), col, 0, 0, 0); m.write((405 << 16) + 32032 + (k + i) * 2, struct.pack('>H', n + i))
    m.w32((406 << 16) - 27348, n + 3); m.w32((406 << 16) - 27352, k + 3)
bad = {}
for sn in ('r20', 'fire'):
    m, c = machine(sn); S = m.r32(MATP); TE = m.r32(m.r32(S + 24) + 20); other = None
    # another material with technique 2: the first one the 2D step has (its record stands in the state record behind the picture)
    for a in range(0x1980000 + 28700, 0x1980000 + 29100, 4):
        x = m.r32(a)
        if x and x != S and x & 3 == 0 and 0x1000000 < x < 0x3a000000 and m.mapped(x, 64):
            try: ts = m.r32(x + 24); ok = m.mapped(ts, 64) and m.r32(ts + 20) and m.mapped(m.r32(ts + 20), 8)
            except Exception: ok = 0
            if ok: other = x; break
    b = m.read(m.r32(other), 40); print(sn, 'other material %x %s' % (other, b[:b.index(0)].decode('latin1')))
    for case in ('normal', 'switch 1', 'no material', 'no technique', 'other corners wait'):
        for v, X in V.items():
            m.reset(); m.w32(MATP, S); m.w32(m.r32(S + 24) + 20, TE)                   # write() changes the start state, so everything is put back here
            if X: m.write(AF, X[0]); m.write(CW, bytes(8))
            for a, o, n in PL: m.w32(a, 0x48000001 | (X[1][n] - a) & 0x3fffffc if X else o)
            if case == 'switch 1' and X: m.w32(CW, 1)
            if case == 'no material': m.w32(MATP, 0)
            if case == 'no technique': m.w32(m.r32(S + 24) + 20, 0)
            out = []; G = dict(G0); G.update({0x324: 0x1010101, 0x310: 0, 0x314: 0, 0x318: 0, 0x320: 0})
            for pic in range(2):
                m.hook(0x427994, stop=True); r = m.call(0x3cec1c, regs={'r20': CW - 0x40, 'r21': ST}, check=False); bits = r.regs.r[4] & 255; assert r.regs.pc == 0x427994 and r.regs.r[3] == ST, r; m.unhook(0x427994)
                if case == 'other corners wait': tri(m, c, other)
                p0 = m.r32(c + 8); r = m.call(0x3c81a0); assert r.stop == 'ret' and not r.abi, (r, r.msg); p1 = m.r32(c + 8); R, G, _ = drawcmp.draws(m, flat(m, m.read(p0, p1 - p0)) if p1 > p0 else b'', G); D = [d for d in R if d[0] == 'DRAW']
                fl = m.r32(CW + 4) if X else 0; tri(m, c, other); p0 = m.r32(c + 8); r = m.call(0x3db9a8); assert r.stop == 'ret' and not r.abi; p1 = m.r32(c + 8); R, G, _ = drawcmp.draws(m, flat(m, m.read(p0, p1 - p0)), G); E = [d for d in R if d[0] == 'DRAW']
                out.append((bits, [st(d) for d in D], [st(d) for d in E], fl))
            if v == 'game': g = out; continue
            ok = 1
            for (gb, gd, ge, _), (b, d, e, fl) in zip(g, out):
                cleared = b & 0xf0 == 0xf0; ok &= b & 15 == gb & 15 and e == ge and fl == 0 and len(d) == len(gd)
                if case in ('switch 1', 'no material', 'no technique'): ok &= cleared and d == gd
                else: ok &= (cleared and d == gd) or (not cleared and d[:-1] == gd[:-1] and d[-1:] == [BLACK])
                if case == 'normal' or case == 'other corners wait': ok &= not cleared
            if v == 'right' or (not ok and v not in bad): print('  %-20s %-45s %s' % (case, v, 'right' if ok else 'WRONG'), [('%02x' % o[0], [tuple('%x' % (y or 0) for y in x) for x in o[1]], [tuple('%x' % (y or 0) for y in x) for x in o[2]], o[3]) for o in out][:1], 'game', [('%02x' % o[0], [tuple('%x' % (y or 0) for y in x) for x in o[1]], [tuple('%x' % (y or 0) for y in x) for x in o[2]]) for o in g][:1])
            if not ok: bad.setdefault(v, []).append((sn, case))
    m.close()
print({k: len(bad.get(k, [])) for k in V}); print('mistakes found: %d of %d, right version wrong in %d cases' % (sum(k in bad for k in MUT), len(MUT), len(bad.get('right', []))))
