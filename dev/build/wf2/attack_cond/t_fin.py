"""t_fin.py: the finished part.json as partlive builds it (machine code files and places), in the interpreter: 2D pass and triangle; words of the SPE programs compared with the tested job files"""
import dis, inspect                                            # first: another folder in the path has a dis.py of its own
import sys, struct, json, subprocess; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post']; FN = sys.argv[1:]; sys.argv = ['x']
import t_d, t_d2, random, collections; from t_d import *
F = FN[0] if FN else 'part.json'; J = json.load(open(H + F)); at, wk = int(J['at'], 16), int(J['work'], 16); BIN = '@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe'; SY = {}; CD = []; WK = {}
for n, p in J['parts'].items():
    s = {l.split()[2]: int(l.split()[0], 16) for l in subprocess.run([BIN, H + n + '.elf'], capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3}; b = open(H + n + '.bin', 'rb').read(); b += bytes(-len(b) % 4); a = min(v for k, v in s.items() if at <= v < at + 0x1000 and k.isidentifier()); CD.append((a, b)); SY.update({k: v for k, v in s.items() if k.isidentifier()})
    if p.get('zero'): WK[n] = wk; wk = wk + p['zero'] + 127 & ~127
print({n: '%x' % v for n, v in WK.items()}, ['%x+%d' % (a, len(b)) for a, b in CD])
GAME = {0x3c69b8: 0x60650000, 0x3c6a24: 0x2c040000, 0x3cec20: 0x388000f3, 0x3db884: 0x60000000}      # words of the game itself (the live file has the words of the running build as old words)
def patch(m, v, sw=0):
    m.write(WK['mask'], struct.pack('>8I', 0, sw, 0, 0, 0, 0, 0, 0)); m.write(WK['far'], bytes(16))
    for a, b in CD: m.write(a, b)
    for n in ('mask', 'far'):
        for a, o, w in J['parts'][n]['places']: a = int(a, 16); m.w32(a, GAME[a] if v == 'game' else 0x48000001 | (SY[w.split()[1]] - a) & 0x3fffffc)
t_d2.patch = patch; t_d2.W = WK['mask']; rnd = random.Random(3)
for sn in ('r20', 'fire'):
    m, c = machine(sn); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst = m.r32(vp + 1888); base = m.read(lst, 0x4000); T = collections.Counter()
    for n in range(80):
        blob = base if not n else t_d2.mutate(base, rnd, rnd.choice(('none', 'mask', 'test'))); A = t_d2.once(m, c, lst, vp, 'game', blob); B = t_d2.once(m, c, lst, vp, 'part', blob); T['left out' if B[2][0] else 'as the game', 'same' if t_d2.visible(A[1]) == t_d2.visible(B[1]) else 'DIFFERENT', 'counter %d/%d' % (A[3], B[3])] += 1
    print(sn, '2D lists', dict(T)); S = {}; m.reset(); m.write(lst, base)              # write() changes the start state: put the list of the game back
    for v in ('game', 'part'):
        m.reset(); patch(m, v); m.w32(g + 0xdac68, 2); m.w32(g + 0xdac6c, m.r32(g + 0xdac6c) | 18); o = []; G = G0
        for k in range(3): b, r, p0 = go(m, c, 0x3c6b40); R, G, C = drawcmp.draws(m, t_d2.flat(m, b), G); o.append(sum(d[0] == 'DRAW' for d in R))
        S[v] = o
    print('   two views, draws of three pictures', S)
    # clear and triangle: the code from 3cec1c to 3cec40 is run with the stop at the clear function, then 3c81a0
    for v, sw, mat in (('game', 0, 1), ('part', 0, 1), ('part', 1, 1), ('part', 0, 0)):
        m.reset(); patch(m, v); m.w32(WK['far'], sw)
        if not mat: m.w32(0x1980000 + 28852, 0)
        m.hook(0x427994, stop=True); r = m.call(0x3cec1c, regs={'r20': 0x2c9e4c0, 'r21': 0x195ae70}, check=False); q = m.regs.r[4] if m.regs else None; bits = r.regs.r[4] & 255; r5 = r.regs.r[5]; m.unhook(0x427994); fl = m.r32(WK['far'] + 4)
        b, r2, p0 = go(m, c, 0x3c81a0); R = drawcmp.draws(m, t_d2.flat(m, b), {})[0]; D = [d for d in R if d[0] == 'DRAW']
        print('   %-4s switch %d material %d: clear bits %02x (r3 %x r5 %x), flag %d, triangle: %s, flag behind it %d' % (v, sw, mat, bits, r.regs.r[3], r5, fl, ' '.join('%x=%x' % (k, D[0][2][k]) for k in (0x324, 0x310, 0x314, 0x318, 0x320) if k in D[0][2]) if D else 'none', m.r32(WK['far'] + 4)))
    m.close()
