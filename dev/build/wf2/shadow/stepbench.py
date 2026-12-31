"""stepbench.py [rounds] [scene] [names,...]: what limits the shadow steps 8 (sun) and 9 (lamps)? and: what does joining neighbouring world draws bring?   (needs the console: only for the leading session)
stepbench.py list = offline check of the test programs.   stepbench.py karte [scene] = the shadow maps in chip memory (12 MB) bit by bit: base against 'join' (one pause)
The game stands in the pause menu (scenes as in pausab.py). Times = time stamps of the chip around steps 8, 9, 12, 15 and the whole picture. Everything is switched back at the end.
join  : one word of the SPE program r_draw_depth: surfaces whose indices follow each other are drawn with one draw (1094 of 2709 draws of step 8, 82 of 263 of step 9, 138 of 2422 of step 12)
clip8/9: window of 8x8 pixels: no pixels        punkt1/9/18: vertex program with 1, 9, 18 instructions that puts all vertices on one point: no triangles, no pixels (steps 8, 9 and 12 use the same kind of program, only 8 and 9 are switched)
skip8/9: step left out"""
import sys, struct, re; sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf2/vp']; A = sys.argv[1:]; sys.argv = ['x']
from vpx import assemble; from vpgen import finish, block
SCR, IO, VP = 0x32a00000, 0x30000000, 0x304e7950; JOIN = (0xbc9ed4, 0x0838078a, 0x0823c78a)
HEAD = ['MAD R0.xyz, v.pos.xyzx, c[392].w, c[392].xyzx', 'MUL R1, R0.y, c[377]', 'MAD R1, R0.x, c[376], R1', 'MAD R0, R0.z, c[378], R1', 'ADD R0, c[379], R0', 'MUL R1, R0.y, c[373]', 'MAD R1, R0.x, c[372], R1', 'MAD R1, R0.z, c[374], R1']; PT = ['MOV HPOS, c[375].w']
PRG = {'orig9': HEAD + ['MAD HPOS, R0.w, c[375], R1'], 'punkt1': PT, 'punkt5': HEAD[:4] + PT, 'punkt9': HEAD + PT, 'punkt18': HEAD + HEAD[1:] + HEAD[1:3] + PT}
BL = {}; a = SCR
for n, t in PRG.items(): BL[n] = (a, block(finish([assemble(x) for x in t]), 1, {})); a += 4 * len(BL[n][1]) + 127 & ~127
vp = lambda n: 'w32 %x %x' % (VP, 0x20000000 | BL[n][0] - IO if n else 0x81e9c); jn = lambda on: 'code %x %x' % (JOIN[0], JOIN[1 + on])
BASE = '; '.join([vp(None), jn(0), 'clip 8 0 0', 'skip 8 0', 'skip 9 0'])
V = {'base': '', 'join': jn(1), 'clip8': 'clip 8 8 8', 'clip9': 'clip 9 8 8', 'punkt1': vp('punkt1'), 'punkt5': vp('punkt5'), 'punkt9': vp('punkt9'), 'punkt18': vp('punkt18'), 'orig9 anderer Ort': vp('orig9'), 'skip8': 'skip 8 1', 'skip9': 'skip 9 1', 'join+clip8': jn(1) + '; clip 8 8 8'}
if __name__ == '__main__' and A and A[0] == 'list':
    from vplib import Mem, parse_block; o = parse_block(Mem().snap('frame1' if 0 else 'fire').u, VP)
    for n, (a, w) in BL.items(): print('%-10s %x %3d words %s' % (n, a, len(w), 'same instructions as the game: %s' % (parse_block(lambda x: w[(x - a) // 4] if 0 <= x - a < 4 * len(w) else None, a)[0] == o[0]) if n == 'orig9' else ''))
    print(BASE); [print('%-18s %s' % (k, v)) for k, v in V.items()]
elif __name__ == '__main__':
    from abw import *; import ldfile, crowd, time; from ps3 import get, T; KARTE = A and A[0] == 'karte'; A = A[1:] if KARTE else A
    RN = int(A[0]) if A and not KARTE else 3; sc = int(A[0]) if KARTE and A else int(A[1]) if len(A) > 1 and not KARTE else 0; f = ftp()
    if len(A) > 2: V = {k: v for k, v in V.items() if k in ['base'] + A[2].split(',')}
    SC = [(857, -5331, 0), (857, -5331, 90), (1400, -5335, 180), (857, -5331, 180), (1400, -5335, 0), (1400, -5335, 90), (857, -5331, 45), (1400, -5335, 270)]; x, yy, yaw = SC[sc]
    a = send(f, 'r32 %x 4; r32 %x 4; r32 %x 8' % (VP, JOIN[0], SCR), 10, 1); print(a.strip()[-300:]); assert '00081e9c 00000000 00000000 00801b80'[:26] in a and '%08x' % JOIN[1] in a, 'other map or other version: words not at their places'
    ldfile.load(f, [(a, struct.pack('>%dI' % len(w), *w)) for a, w in BL.values()])
    try:
        a = send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500; gpu 1; wait 300' % (crowd.total(), x, yy, yaw, x, yy, yaw), 40, 1.5, 6)
        if KARTE:
            import numpy as np; P = []; AD, N = 0xc17b0000, 0xc00000
            for k, c in enumerate((jn(0), jn(1), jn(0), jn(1))): a = send(f, c + '; wait 700; snap %x %x' % (AD, N), 40, 1.5, 1.5); assert 'snap ok' in a, a; time.sleep(2); d = get(f, T + 'tee_dump.bin'); P.append(np.frombuffer(d[72:72 + N], '>u4').reshape(-1, 1024)); open('@BO3@/logs/snap/karte%d.bin' % k, 'wb').write(d[72:72 + N])
            for i, j in ((0, 2), (0, 1), (2, 3)):
                z = (P[i] >> 8) != (P[j] >> 8); print('%s against %s: %d of %d depth values differ (lamps %d, sun near %d, sun far %d)' % (('base', 'join', 'base again', 'join again')[i], ('base', 'join', 'base again', 'join again')[j], z.sum(), z.size, z[:1024].sum(), z[1024:2048].sum(), z[2048:].sum()))
        else:
            m = re.search(r'base (\d+) reports ([0-9a-f]+)', a); base_, rp = int(m[1]), int(m[2], 16); assert base_ and rp, a; NG = 48; ST = (8, 9, 12, 15, 0); AD = {s: [rp + 16 * (base_ + q * 2 * NG + 2 * s) for q in range(4)] for s in ST}; rd = '; '.join('r32 %x 8' % v for s in ST for v in AD[s]); Q = {k: {s: [] for s in ST} for k in V}
            def times(a):
                R = {int(m[1], 16): [int(x, 16) for x in m[2].split()] for m in re.finditer(r'([0-9a-f]{8}):((?: [0-9a-f]{8}){8})', a)}; o = {}
                for s in ST: v = [((R[q][4] << 32 | R[q][5]) - (R[q][0] << 32 | R[q][1])) / 1e6 for q in AD[s] if q in R]; o[s] = [t for t in v if 0 < t < 90]
                return o
            for r in range(RN):
                for n in (list(V) if r % 2 == 0 else list(V)[::-1]):
                    a = send(f, '; '.join(x for x in (BASE, V[n], 'wait 400', rd, 'wait 150', rd) if x), 40, 1, 1); h = len(a) // 2
                    for q in (a[:h], a[h:]):
                        for s, v in times(q).items(): Q[n][s] += v
            av = lambda v: sum(v) / len(v) if v else float('nan'); sd = lambda v: (sum((x - av(v)) ** 2 for x in v) / max(1, len(v) - 1)) ** .5 if v else 0
            print('ms per picture, chip time stamps, scene %d, %d rounds; behind it the spread of the single values' % (sc, RN)); print('%-20s ' % '' + ' '.join('%22s' % ('step %d' % s if s else 'whole picture') for s in ST))
            for n in V: print('%-20s ' % n + ' '.join('%7.3f (%+.3f) s%.3f' % (av(Q[n][s]), av(Q[n][s]) - av(Q['base'][s]), sd(Q[n][s])) for s in ST), flush=True)
            send(f, BASE + '; wait 300', 10, 1); from rsxs import L
            for k in range(6): send(f, 'rsx 5000 13', 20, 1, 1); time.sleep(.5); open(L + 'sh%d.rsx' % k, 'wb').write(get(f, T + 'tee_dump.bin'))      # position samples of the unchanged picture: where inside of the steps the front end stands
            print('position samples in logs/zm6/sh0..5.rsx')
    finally: print(send(f, BASE + '; gpu 0; wait 200; r32 %x 4; r32 %x 1; pad 150 0008; wait 500; where' % (VP, JOIN[0]), 15, 1.5).strip()[-300:]); f.quit()
