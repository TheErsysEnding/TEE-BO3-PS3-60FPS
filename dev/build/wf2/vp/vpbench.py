"""vpbench.py set[,set] [rounds] [scene]: what does a vertex instruction cost, and what do shorter figure programs bring?   (needs the console: only for the leading session)
vpbench.py list [set ...] : offline, prints and calculates the programs.   vpbench.py bild [scene] : pictures of all variants of the figure programs against each other (one pause)
The game stands in the pause menu (scenes as in pausab.py). The program of most figures (list at 33138830; second one 33139d30) is switched to test programs in free main memory (32a00000...,
used before for the same purpose) by one word: a jump command over its first word; afterwards 81e9c is back. Time = step 15 (figures) from the time stamps of the chip, as in src/fpbench.py.
sets  abst: does an instruction have to wait for the result of the one right before it, two, three ... before it? registers, order of the outputs (32 instructions behind 40 MAD, all vertices on one point)
      kost: one instruction 32 times behind 40 MAD, all vertices on one point (no pixels)   ein: price of the vertex attributes   zahl: number of instructions (2 to 120 MAD)   aus: price of the outputs in a short program (0, 3, 6, 9 outputs with 2 or 7 attributes)
      neu: complete new programs of the figures against the old ones, with pixels ('Bild ..') and with all vertices on one point ('Punkt ..')
      regen: rain (list at 3301cab0, step 36), 101 instructions against 18
      sonne, lampe, tiefe: are the corners the limit in the shadow and depth passes (steps 8, 9, 12)? 'Bild +n' = the old program with n idle instructions more, 'Punkt n' = everything on one point (no pixels) with n instructions"""
import sys, struct, time, re; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/build/wf2/vp'); A = sys.argv[1:]; sys.argv = ['x']
from vplib import Mem, parse_block, ROOT; from vpx import *; from vpgen import *; import vprec
SCR, IO = 0x32a00000, 0x30000000; MAIN = (0x33138830, 0x33139d30); RAIN = (0x3301cab0,); SUN, DEP = (0x304e7950,), (0x304e77c0, 0x30597210); PLACE = {'regen': (RAIN, 36), 'sonne': (SUN, 8), 'lampe': (SUN, 9), 'tiefe': (DEP, 12)}          # programs that are switched, step that is measured
ORIG = {a: parse_block(Mem().snap('fire').u, a) for a in MAIN + RAIN + SUN + DEP}       # the programs of version 19 out of the memory copy on this PC (only for the test, never part of the patch)
def simple(L, inmask=0xc50d): c = finish([assemble(t) for t in ['ARL A0, v.t7', 'MOV R1, v.pos', 'MOV R2, v.nrm', 'MOV R3, v.t2'] + L + ['MOV HPOS, c[467].y']]); return block(c, inmask, vprec.LIT)
rep = lambda n, *L: [L[k % len(L)].replace('#', str(4 + k // len(L) % 8)) for k in range(n)]
MAD = 'MAD R1, R1, R2, R3'; I40 = rep(40, MAD); S = {}
kost = {'mad Kette': rep(32, MAD), 'mad einzeln': rep(32, 'MAD R#, R1, R2, R3'), 'mul': rep(32, 'MUL R1, R1, R2'), 'add': rep(32, 'ADD R1, R1, R2'), 'mov': rep(32, 'MOV R4, R1', 'MOV R1, R4'), 'dp3': rep(32, 'DP3 R1, R1, R2'), 'dph': rep(32, 'DPH R1, R1, R2'), 'dp4': rep(32, 'DP4 R1, R1, R2'),
 'max': rep(32, 'MAX R1, R1, R2'), 'slt': rep(32, 'SLT R1, R1, R2'), 'ssg': rep(32, 'SSG R1, R1'), 'frc': rep(32, 'FRC R1, R1'), 'mad_sat': rep(32, 'MAD_sat R1, R1, R2, R3'), 'rcp allein': rep(32, 'RCP R1.x, R1.x'), 'rsq allein': rep(32, 'RSQ R1.x, R1.x'), 'ex2 allein': rep(32, 'EX2 R1.x, R1.x'), 'lg2 allein': rep(32, 'LG2 R1.x, R1.x'), 'sin allein': rep(32, 'SIN R1.x, R1.x'),
 'mul+rcp': rep(32, 'MUL R1, R1, R2 ; RCP R4.x, R4.x'), 'mul+rsq': rep(32, 'MUL R1, R1, R2 ; RSQ R4.x, R4.x'), 'mul+ex2': rep(32, 'MUL R1, R1, R2 ; EX2 R4.x, R4.x'), 'mul+smov': rep(32, 'MUL R1, R1, R2 ; sMOV R4, R3'),
 'mad Konstante': rep(32, 'MAD R1, R1, c[465].y, R2'), 'mad 2 aus einer K.': rep(32, 'MAD R1, R1, c[465].y, c[465].z'), 'mad Eingang': rep(32, 'MAD R1, v.nrm, R1, R3'), 'mad A0': rep(32, 'MAD R1, R1, c[0+A0.x], R3'), 'mad A0 wechselnd': rep(32, *['MAD R1, R1, c[%d+A0.%s], R3' % (r, y) for y in 'xyzw' for r in range(3)]),
 'arl': rep(32, 'ARL A1, R1'), 'slt CC': rep(32, 'SLT CC.x, R1, R2'), 'slt CC, mov bedingt': rep(32, 'SLT CC.x, R1, R2', 'MOV R4, R3 (NE.xxxx)'), 'mov Ausgang': rep(32, *['MOV TEX%d, R1' % j for j in range(8)]), 'mov Ausgang gleich': rep(32, 'MOV TEX0, R1'), 'mov Ausgang+Reg': rep(32, *['MOV TEX%d/R4, R1' % j for j in range(8)]),
 'mul Ausgang+Reg': rep(32, *['MUL TEX%d/R1, R1, R2' % j for j in range(8)])}
S['kost'] = {'init': simple(I40), 'leer': simple(rep(4, MAD)), **{k: simple(I40 + L) for k, L in kost.items()}}
def chain(t, d, n=32):
    """n instructions in d chains one after the other: every instruction reads the result of the one d places before (d = 1: the one right before)"""
    return [t.replace('#', str(4 + k % d)) for k in range(n)]
abst = {**{'MAD haengt ab von der vor %d' % d: chain('MAD R#, R#, R2, R3', d) for d in (1, 2, 3, 4, 6, 8)}, **{'MUL haengt ab von der vor %d' % d: chain('MUL R#, R#, R2', d) for d in (1, 2, 3, 4)}, **{'DP3 haengt ab von der vor %d' % d: chain('DP3 R#.x, R#, R2', d) for d in (1, 2, 4)},
 'MOV unabhaengig': chain('MOV R#, R1', 8), 'MUL unabhaengig': chain('MUL R#, R1, R2', 8), 'MAD unabhaengig': chain('MAD R#, R1, R2, R3', 8), 'MAD 2 Register unabh.': chain('MAD R#, R1, R2, R1', 8), 'MAD 1 Register unabh.': chain('MAD R#, R1, R1, R1', 8), 'MAD Konstante unabh.': chain('MAD R#, R1, c[465].y, R2', 8), 'MAD Eingang unabh.': chain('MAD R#, v.nrm, R1, R2', 8),
 **{'MAD in %d Register' % n: chain('MAD R#, R1, R2, R3', n) for n in (1, 2, 16, 24)}, 'RSQ haengt ab von der vor 1': chain('RSQ R#.x, R#.x', 1), 'RSQ haengt ab von der vor 4': chain('RSQ R#.x, R#.x', 4), 'MUL+RSQ unabh.': rep(32, 'MUL R#, R1, R2 ; RSQ R3.x, R1.x'),
 'Skalar dann Vektor': rep(32, 'RSQ R4.x, R1.x', 'MUL R5, R4, R2'), 'Vektor dann Skalar': rep(32, 'MUL R4, R1, R2', 'RSQ R5.x, R4.x'), 'A0 gleich danach': rep(32, 'ARL A0, v.t7', 'MAD R1, R1, c[0+A0.x], R3'), 'A0 4 danach': rep(32, 'ARL A0, v.t7', 'MUL R4, R1, R2', 'MUL R5, R1, R2', 'MUL R6, R1, R2', 'MAD R1, R1, c[0+A0.x], R3'),
 'A0 unabh. 1 Bank': rep(32, 'MAD R#, R1, c[0+A0.x], R3'), 'Ausgang 4 mal gleich danach': rep(32, 'MUL R1, R1, R2', 'MOV TEX0, R1'), 'Ausgang gleich': rep(32, 'MUL R1, R1, R2', 'MOV TEX0, R3'), 'Ausgaenge am Anfang': rep(8, *['MOV TEX%d, R1' % j for j in range(8)]) + rep(24, 'MUL R1, R1, R2'), 'Ausgaenge am Ende': rep(24, 'MUL R1, R1, R2') + rep(8, *['MOV TEX%d, R1' % j for j in range(8)])}
S['abst'] = {'init': simple(I40), 'leer': simple(rep(4, MAD)), **{k: simple(I40 + L) for k, L in abst.items()}}
jump = lambda what: simple(I40 + [t.replace('NEXT', str(4 + 40 + k + 1)) for k, t in enumerate(what)])
S['kost'].update({'brb nicht, allein': jump(rep(16, 'BRB -> NEXT bit7=1')), 'brb genommen, allein': jump(rep(16, 'BRB -> NEXT bit7=0')), 'mul+brb nicht': jump(rep(16, 'MUL R1, R1, R2 ; BRB -> NEXT bit7=1')), 'mul+brb genommen': jump(rep(16, 'MUL R1, R1, R2 ; BRB -> NEXT bit7=0')), 'mul+bri genommen': jump(rep(16, 'MUL R1, R1, R2 ; BRI -> NEXT'))})
S['ein'] = {'init': S['kost']['init'], **{'%d Eingaenge, %d MAD' % (bin(m).count('1'), n): simple(rep(n, MAD), m) for n in (2, 10) for m in (0x4001, 0x4005, 0x410d, 0xc50d)}}
S['aus'] = {'init': S['kost']['init'], **{'%d Ausgaenge, %d Eingaenge' % (n, bin(m).count('1')): simple(rep(2, MAD) + ['MOV TEX%d, R1' % j for j in range(n)], m) for m in (0x4001, 0xc50d) for n in (0, 3, 6, 9)}}
S['zahl'] = {'init': S['kost']['init'], **{'%d MAD' % n: simple(rep(n, MAD)) for n in (2, 6, 10, 20, 30, 60, 80, 120)}}
base = {'HPOS': 'H', 'COL0': 'v.col0', 'TEX0': 'v.t0.xy', 'TEX1': 'N.xyz', 'TEX2': 'B.xyz', 'TEX3': 'T.xyz', 'TEX5': 'P.xyz', 'COL1': 'F', 'TEX6': 'A.xyz', 'TEX7': 'c380'}
def new(k, fl, both=1): return figure(generate('K', dict(base, **({'TEX4': 'M'} if k else {})), fl, fixed=ROWS), both)
def old_const(k):
    """version 19 without the two jumps: the way over the texture taken out (15 instructions instead of 46 in front)"""
    W, K, O, n = ORIG[MAIN[k]]; I = [decode(w) for w in W]; I[0].so = None; I[0].target = None; I[14].so = None; I[14].src[2] = None; return finish(I[:15] + I[46:]), {k >> 2: None for k in K}, K
def point(c):
    """all vertices on one point: position = constant"""
    c = [i.copy() for i in c]; q = 0
    for i in c:
        if i.out == 0: j = assemble('MOV HPOS, c[467].y'); j.end = i.end; j.so, j.sm, j.sd = i.so, i.sm, i.sd; j.src[2] = i.src[2] if i.so else None; assert not (i.so and i.src[2].t == 'c'); i.__dict__ if 0 else None; [setattr(i, n, getattr(j, n)) for n in Ins.FIELDS]; q += 1
    assert q == 1; return c
Ins.FIELDS = ['vo', 'so', 'vd', 'sd', 'out', 'vout', 'vm', 'sm', 'cond', 'csw', 'test', 'ccw', 'sat', 'src', 'inp', 'ci', 'ix', 'target', 'bit', 'bval', 'end', 'raw', 'ccr']
def lit_of(K): return {c: [f32(K[4 * c + j]) for j in range(4)] for c in sorted({k >> 2 for k in K})}
D1, D2 = F(dual=1), F(ex2=1); D3 = F(pair=1); VAR = {}
def add(name, f):
    """f(k) -> (code, constants) for the two programs"""
    VAR[name] = [f(0), f(1)]
add('alt', lambda k: ([decode(w) for w in ORIG[MAIN[k]][0]], lit_of(ORIG[MAIN[k]][1]))); add('alt ohne Sprung', lambda k: (old_const(k)[0], lit_of(old_const(k)[2])))
add('neu', lambda k: (new(k, SAFE), vprec.LIT)); add('neu ohne Sprung', lambda k: (new(k, SAFE, 0), vprec.LIT)); add('neu dual', lambda k: (new(k, D1), vprec.LIT)); add('neu ex2', lambda k: (new(k, D2), vprec.LIT)); add('neu paar', lambda k: (new(k, D3), vprec.LIT)); add('neu voll', lambda k: (new(k, FULL), vprec.LIT))
S['neu'] = {}
for n, (p, q) in VAR.items(): S['neu']['Bild ' + n] = (block(p[0], 0xc50d, p[1]), block(q[0], 0xc50d, q[1])); S['neu']['Punkt ' + n] = (block(point(p[0]), 0xc50d, p[1]), block(point(q[0]), 0xc50d, q[1]))
import rain
ro = [decode(w) for w in ORIG[RAIN[0]][0]]; rl = lit_of(ORIG[RAIN[0]][1]); rn = rain.new(); rnl = {**rain.LITR}
def rpoint(c, reg): c = point(c); c[[i.out for i in c].index(0)].src[0].r = reg; return c
S['regen'] = {'Bild alt': (block(ro, 0x101, rl),), 'Bild neu': (block(rn, 0x101, rnl),), 'Punkt alt': (block(rpoint(ro, 467), 0x101, rl),), 'Punkt neu': (block(rpoint(rn, 467), 0x101, rnl),)}
def idle(n): return [assemble('MAD R9, R9, R9, R9') for _ in range(n)]
def tie(a, two):
    o = [decode(w) for w in ORIG[a][0]]; more = lambda n: block(finish([i.copy() for i in o[:-1]] + idle(n) + [o[-1].copy()]), 1, {}); pt = lambda n, m: block(finish([assemble('MOV R9, v.pos' if m else 'MOV R9, c[467].y')] * (n > 1) + idle(n - 2) + [assemble('MOV HPOS, c[467].y')]), m, {467: vprec.LIT[467]})
    L = {'Bild alt': more(0), **{'Bild +%d' % n: more(n) for n in (4, 8, 16, 32)}, **{'Punkt %d' % n: pt(n, 1) for n in (1, 5, 9, 17, 33)}}; return {k: (w,) * two for k, w in L.items()}
S['sonne'] = tie(SUN[0], 1); S['lampe'] = tie(SUN[0], 1); S['tiefe'] = tie(DEP[0], 2)
REAL = {a: a for a in MAIN + RAIN + SUN + DEP}               # where the programs lie in the running game
def blockwords(a): m = Mem().snap('fire'); n = parse_block(m.u, a)[3]; return list(m.us(a, n))
def locate(f):
    """are the six programs at the known places? If not (other session): look for the same program in the newest recording of this PC and check again in the game"""
    from remote import send
    def rd(L, n=48): t = send(f, '; '.join('r32 %x %d' % (a, n) for a in L), 12, 1.5, len(L)); return {int(m[1], 16): [int(x, 16) for x in m[2].split()] for m in re.finditer(r'^([0-9a-f]{8}): ([0-9a-f ]*)$', t, re.M)}
    want = {a: blockwords(a) for a in REAL}; ok = lambda a, got: got is not None and len(got) >= 40 and got[1:len(want[a])] == want[a][1:len(got)] and got[0] == 0x81e9c
    G = rd(list(REAL)); bad = [a for a in REAL if not ok(a, G.get(a))]
    if bad:
        import os; print('other places:', ' '.join('%x' % a for a in bad))
        for name in ('frame2', 'frame1'):
            q = ROOT + 'logs/snap/%s/frame.cmd' % name
            if not os.path.exists(q): continue
            from vplib import frame, collections; m = Mem().cmd(q); U = collections.Counter()
            for d in frame(m): U[d.step, d.vp] += d.n
            for a, st in [(a, 15) for a in MAIN] + [(a, 36) for a in RAIN] + [(a, 8) for a in SUN] + [(a, 12) for a in DEP]:      # the program with the same text that draws most in this step
                c = [v for (t, v), k in U.most_common() if t == st and v not in [x for y, x in REAL.items() if y != a and y not in bad] and list(m.us(v, len(want[a])) or []) == want[a]]
                if a in bad: c = [v for v in c if v not in [REAL[y] for y in REAL if y != a and y not in bad]]; REAL[a] = c[0] if c else a; bad = [y for y in bad if y != a or not c]
            G = rd([REAL[a] for a in REAL]); bad = [a for a in REAL if not ok(a, G.get(REAL[a]))]
            if not bad: break
    assert not bad, 'other map or other version, programs not found: ' + ' '.join('%x' % a for a in bad); assert len(set(REAL.values())) == len(REAL)
def check(W):
    rd = lambda a: W[a // 4 - 16] if 0 <= a // 4 - 16 < len(W) else None; p = parse_block(rd, 64); assert p and p[3] == len(W) and p[0][-1] is not None; return p
def place(sets):
    """addresses for the programs of the chosen sets: (blocks to load, {name: switch words})"""
    B, V, a = [], {}, SCR
    for n in sets:
        main = PLACE.get(n, (MAIN, 15))[0]
        for k, W in S[n].items():
            W = W if isinstance(W, tuple) else (W,); c = []
            for p, w in zip(main, W): check(w); B.append((a, struct.pack('>%dI' % len(w), *w))); c.append('w32 %x %x' % (REAL[p], 0x20000000 | a - IO)); a = a + 4 * len(w) + 127 & ~127
            if len(W) == 1 and main == MAIN: c.append('w32 %x 81e9c' % REAL[MAIN[1]])
            V[n, k] = '; '.join(c)
    assert a < 0x32b80000, hex(a); return B, V
if __name__ == '__main__' and (not A or A[0] == 'list'):
    from check1 import verts, consts, compare
    n = 500; V = verts(n, 60); C = np.random.default_rng(1).uniform(.1, 1, (512, 4)).astype(np.float32); C[437] = (-4.39, -.0347, .075, -.0013863)
    for s in A[1:] or S:
        for k, W in S[s].items():
            for j, w in enumerate(W if isinstance(W, tuple) else (W,)):
                p = check(w); c = [decode(x) for x in p[0]]; D = C.copy()
                for q, v in p[1].items(): D[q >> 2, q & 3] = f32(v)
                o, cnt = run(c, V, D, 2, tex=lambda x, i: D[np.clip(np.nan_to_num(np.floor(x[:, 0] * 1024)).astype(int), 0, 370)]); print('%-6s %-28s %3d instructions, %3d executed, %4d words, inputs %x%s' % (s, k, len(c), cnt, len(w), [v for x, v in p[2] if x == 0x1ff0][0], '' if s != 'neu' else ''))
elif __name__ == '__main__':
    keep = check; from abw import *; import ldfile, crowd; check = keep; pict = A[0] == 'bild'      # abw / ps3 bring a function check of their own
    names = ['neu'] if pict else A[0].split(','); RN = int(A[1]) if len(A) > 1 and not pict else 3; sc = int(A[1 if pict else 2]) if len(A) > (1 if pict else 2) else 0; f = ftp(); locate(f); B, V = place(names); BACK = '; '.join('w32 %x 81e9c' % p for p in REAL.values())
    SC = [(857, -5331, 0), (857, -5331, 90), (1400, -5335, 180), (857, -5331, 180), (1400, -5335, 0), (1400, -5335, 90), (857, -5331, 45), (1400, -5335, 270)]; x, yy, yaw = SC[sc]
    a = send(f, '; '.join('r32 %x 8' % (SCR + o) for o in range(0, 0x60000, 0x10000)), 10, 1); print(a.strip()[-500:])
    ldfile.load(f, B); print(len(B), 'programs loaded', sum(len(b) for q, b in B), 'bytes from %x' % SCR, flush=True)
    try:
        a = send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500; gpu 1; wait 300' % (crowd.total(), x, yy, yaw, x, yy, yaw), 40, 1.5, 6)
        if pict:
            import zpic; from zpic import shot, np as N; KK = [k for k in V if k[1].startswith('Bild')]; P = []; order = [KK[0]] + [q for k in KK[1:] for q in (k, KK[0])]
            for i, k in enumerate(order): send(f, V[k] + '; wait 700', 20, 1.2); P.append(shot(f, 'vpb_%d_%02d' % (sc, i)))
            for i in range(len(P)):
                for j in (i + 1, i + 2):
                    if j >= len(P): continue
                    d = N.abs(P[i] - P[j]).max(2); d[:250, :300] = 0; d[:140] = 0; d[670:] = 0; print('%-22s %-22s max %3d, pixels >2: %6d, >8: %6d' % (order[i][1], order[j][1], d.max(), (d > 2).sum(), (d > 8).sum()), flush=True)
        else:
            m = re.search(r'base (\d+) reports ([0-9a-f]+)', a); base_, rp = int(m[1]), int(m[2], 16); assert base_ and rp, a; NG = 48; PART = 14
            def times(a, AD):
                R = {int(m[1], 16): [int(x, 16) for x in m[2].split()] for m in re.finditer(r'([0-9a-f]{8}):((?: [0-9a-f]{8}){8})', a)}; o = [(R[q][4] << 32 | R[q][5]) - (R[q][0] << 32 | R[q][1]) for q in AD if q in R]; return [v / 1e6 for v in o if 1e5 < v < 3e7]
            for n in names:
                STEP = PLACE.get(n, (MAIN, 15))[1]; AD = [rp + 16 * (base_ + s * 2 * NG + 2 * STEP) for s in range(4)]; rd = '; '.join('r32 %x 8' % v for v in AD); K = [k for k in V if k[0] == n]; Q = {k: [] for k in K}; REF = K[0]; KK = K[1:]; print('== set %s, time of step %d' % (n, STEP))
                for r in range(RN):
                    for i in range(0, len(KK), PART):
                        G = KK[i:i + PART]; G = [REF] + (G if r % 2 == 0 else G[::-1]) + [REF]; c = '; '.join('mark v; %s; wait 230; %s' % (V[k], rd) for k in G); assert len(c) < 3900, len(c); a = send(f, c, 40, 1, len(G) * .3); L = a.split('mark v')[1:]; assert len(L) == len(G), (len(L), len(G), a[-300:])
                        T = [times(q, AD) for q in L]; b0 = [v for q in (T[0], T[-1]) for v in q]; assert b0, a[:600]; b0 = sum(b0) / len(b0)
                        for k, q in list(zip(G, T))[:-1]:
                            if q: Q[k].append((sum(q) / len(q), sum(q) / len(q) - b0))
                send(f, BACK, 10, 1)
                for k in K:
                    v = [d for _, d in Q[k]]
                    if not v: print('%-28s no time stamps' % k[1]); continue
                    m = sum(v) / len(v); s = (sum((d - m) ** 2 for d in v) / max(1, len(v) - 1) / len(v)) ** .5; print('%-28s %7.3f ms  %+7.3f +- %.3f ms' % (k[1], sum(t for t, _ in Q[k]) / len(v), m, s), flush=True)
    finally: print(send(f, BACK + '; gpu 0; wait 200; ' + '; '.join('r32 %x 4' % p for p in REAL.values()) + '; pad 150 0008; wait 500; where', 15, 1.5).strip()[-500:]); f.quit()
