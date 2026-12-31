"""fpbench.py set[,set] [rounds] [scene]: how long does the graphics chip take for each kind of pixel instruction?
The game stands in the pause menu (scene as in pausab.py) at 500/650, the chip is the limit. The program of the edge smoothing pass (960x720 pixels, c31c7840, 880 bytes)
is replaced by test programs; one cycle per pixel = 691200 / 24 / 500 MHz = 0.0576 ms. The picture is wrong meanwhile; at the end the original program is back.
fpbench.py list = print the programs only"""
import sys, struct, time; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
from fpasm import *; from fpdis import dec
VR, LEN, AT = 0xc31c7840, 880, 0xd40000; TAB = AT + 0x80; ORIG = open('@BO3@/build/fp_31c7840.bin', 'rb').read()[:LEN]
INI = [ins('MOV', 'R2', 'TEX0'), ins('MOV', 'R3', 'TEX1'), ins('MOV', 'R4', 'TEX2'), ins('MOV', 'R5', 'TEX3'), ins('MOV', 'R6', 'TEX1.wzyx')]; T0 = [ins('TEX', 'H0', 'TEX0')]
END = [ins('MOV', 'H0', 'H0')]; W = lambda L: T0 + INI + L + END; S = {}
rep = lambda n, *f: [f[i % len(f)](i) for i in range(n)]
one = lambda *a, **k: (lambda i: ins(*a, **k))
S['base'] = {'leer': T0, 'init': W([])}
R4 = lambda op, reg, *a, **k: [one(op, '%s%d%s' % (reg[0], int(reg[1:]) + j * (2 if reg[0] == 'H' else 1), k.get('m', '')), '%s%d' % (reg[0], int(reg[1:]) + j * (2 if reg[0] == 'H' else 1)), *a, **{x: y for x, y in k.items() if x != 'm'}) for j in range(3)]
S['arith'] = {
 'mad32 Kette': rep(40, one('MAD', 'R2', 'R2', 'R3', 'R4')), 'mad32 x3': rep(39, *R4('MAD', 'R2', 'R5', 'R6')), 'mad16 Kette': rep(40, one('MAD', 'H4', 'H4', 'H6', 'H8', p=1)), 'mad16 x3': rep(39, *R4('MAD', 'H4', 'H10', 'H12', p=1)),
 'mul32 Kette': rep(40, one('MUL', 'R2', 'R2', 'R3')), 'add32 Kette': rep(40, one('ADD', 'R2', 'R2', 'R3')), 'mul,add32': rep(40, one('MUL', 'R2', 'R2', 'R3'), one('ADD', 'R2', 'R2', 'R4')), 'add,mul32': rep(40, one('ADD', 'R2', 'R2', 'R4'), one('MUL', 'R2', 'R2', 'R3')),
 'mul,mad32': rep(40, one('MUL', 'R2', 'R2', 'R3'), one('MAD', 'R2', 'R2', 'R4', 'R5')), 'mov32': rep(40, one('MOV', 'R2', 'R3'), one('MOV', 'R3', 'R2')), 'dp3': rep(40, one('DP3', 'R2', 'R2', 'R3')), 'dp4': rep(40, one('DP4', 'R2', 'R2', 'R3'))}
S['paar'] = {
 'mad xyz+w': rep(40, one('MAD', 'R2.xyz', 'R2', 'R3', 'R4'), one('MAD', 'R2.w', 'R2', 'R3', 'R4')), 'mad xy+zw': rep(40, one('MAD', 'R2.xy', 'R2', 'R3', 'R4'), one('MAD', 'R2.zw', 'R2', 'R3', 'R4')), 'mad16 xyz+w': rep(40, one('MAD', 'H4.xyz', 'H4', 'H6', 'H8', p=1), one('MAD', 'H4.w', 'H4', 'H6', 'H8', p=1)),
 'mad x Kette': rep(40, one('MAD', 'R2.x', 'R2', 'R3', 'R4')), 'mad x,y,z,w': rep(40, *[one('MAD', 'R2.' + c, 'R2', 'R3', 'R4') for c in 'xyzw']), 'mul xyz+add w': rep(40, one('MUL', 'R2.xyz', 'R2', 'R3'), one('ADD', 'R2.w', 'R2', 'R4')),
 'dp3 w+mad xyz': rep(40, one('DP3', 'R2.w', 'R2', 'R3'), one('MAD', 'R2.xyz', 'R2', 'R3', 'R4')), 'mad xyz 2 Ziele': rep(40, one('MAD', 'R2.xyz', 'R2', 'R3', 'R4'), one('MAD', 'R5.w', 'R5', 'R3', 'R4')),
 'mad32 Zahl': rep(20, one('MAD', 'R2', 'R2', (1.5, .5, .25, 2), 'R4')), 'mad32 ohne Zahl': rep(20, one('MAD', 'R2', 'R2', 'R3', 'R4')), 'mad Eingang': rep(40, one('MAD', 'R2', 'TEX0', 'R3', 'R2')), 'mul Eingang': rep(40, one('MUL', 'R2', 'TEX0', 'R2'))}
S['sonder'] = {k: rep(20, one(*a, **o)) for k, (a, o) in {
 'rcp': (('RCP', 'R2.x', 'R2.x'), {}), 'rsq': (('RSQ', 'R2.x', 'R2.x'), {}), 'ex2': (('EX2', 'R2.x', 'R2.x'), {}), 'lg2': (('LG2', 'R2.x', 'R2.x'), {}), 'div xyz': (('DIV', 'R2.xyz', 'R2', 'R3.x'), {}), 'divsq xyz': (('DIVSQ', 'R2.xyz', 'R2', 'R3.x'), {}),
 'nrm16': (('NRM', 'H4.xyz', 'H4'), dict(p=1)), 'nrm32': (('NRM', 'R2.xyz', 'R2'), {}), 'min': (('MIN', 'R2', 'R2', 'R3'), {}), 'slt': (('SLT', 'R2', 'R2', 'R3'), {}), 'frc': (('FRC', 'R2', 'R2'), {}), 'flr': (('FLR', 'R2', 'R2'), {}), 'sin': (('SIN', 'R2.x', 'R2.x'), {}),
 'mov H nach R': (('MOV', 'R2', 'H6'), {}), 'mov R nach H': (('MOV', 'H4', 'R3'), dict(p=1)), 'mad_sat': (('MAD', 'R2', 'R2', 'R3', 'R4'), dict(sat=1)), 'mul_x2': (('MUL', 'R2', 'R2', 'R3'), dict(sc=1)), 'dp3 half': (('DP3', 'H4.w', 'H4', 'H6'), dict(p=1)), 'mad 3 Halbe': (('MAD', 'H4', 'H4', 'H6', 'H8'), dict(p=1))}.items()}
S['textur'] = {'tex gleich x8': rep(8, one('TEX', 'H4', 'TEX0')), 'tex versch x8': rep(8, *[one('TEX', 'H4', 'TEX%d' % j) for j in range(4)]), 'tex abh x8': rep(8, one('TEX', 'R2', 'R2')), 'txl x8': rep(8, one('TXL', 'H4', 'TEX0', ('.xxxx', (0, 0, 0, 0)))),
 'tex+3mad x8': rep(32, one('TEX', 'H4', 'TEX0'), one('MAD', 'R2', 'R2', 'R3', 'R4'), one('MAD', 'R2', 'R2', 'R3', 'R4'), one('MAD', 'R2', 'R2', 'R3', 'R4')), 'mad x24': rep(24, one('MAD', 'R2', 'R2', 'R3', 'R4')),
 'tex+3mad16 x8': rep(32, one('TEX', 'H4', 'TEX0'), one('MAD', 'H6', 'H6', 'H8', 'H10', p=1), one('MAD', 'H6', 'H6', 'H8', 'H10', p=1), one('MAD', 'H6', 'H6', 'H8', 'H10', p=1)), 'fenct x8+mad x24': rep(32, one('FENCT', 'R0', no=1), one('MAD', 'R2', 'R2', 'R3', 'R4'), one('MAD', 'R2', 'R2', 'R3', 'R4'), one('MAD', 'R2', 'R2', 'R3', 'R4')),
 'nrm16 x20,mad x20': rep(40, one('NRM', 'H4.xyz', 'H4', p=1), one('MAD', 'R3', 'R3', 'R5', 'R6')), 'nrm16,mad16': rep(40, one('NRM', 'H4.xyz', 'H4', p=1), one('MAD', 'H6', 'H6', 'H8', 'H10', p=1))}
def variants(names):
    V = dict(S['base'])
    for n in names: V.update({k: W(L) for k, L in S[n].items()})
    return V
if __name__ == '__main__' and A and A[0] == 'list':
    for n in (A[1:] or list(S)):
        for k, L in S[n].items(): b = prog(L if n == 'base' else W(L)); print('%-8s %-20s %3d Befehle %4d Byte  %s' % (n, k, len(L), len(b), dec(b)[0][-2].strip() if len(L) > 1 else '')); assert len(b) <= LEN and len(dec(b)[0]) == len(L) + (0 if n == 'base' else 7)
elif __name__ == '__main__':
    from abw import *; import cload, ldfile, crowd
    names = A[0].split(','); RN = int(A[1]) if len(A) > 1 else 3; sc = int(A[2]) if len(A) > 2 else 0; V = variants(names); K = list(V)
    P = [ORIG] + [prog(V[k]).ljust(LEN, b'\0') for k in K]; assert all(len(p) == LEN for p in P), [k for k, p in zip(K, P[1:]) if len(p) != LEN]
    s = '@BO3@/build/leaf/fpb.S'; open(s, 'w', newline='\n').write('.globl fpb\nfpb: mulli 5,3,%d; lis 4,%d; ori 4,4,%d; add 4,4,5; lis 6,%d; ori 6,6,%d; rldicl 6,6,0,32; li 7,%d; mtctr 7\n1: lwz 8,0(4); stw 8,0(6); addi 4,4,4; addi 6,6,4; bdnz 1b; sync; blr\n' % (LEN, TAB >> 16, TAB & 65535, VR >> 16, VR & 65535, LEN // 4))
    b, y = cload.build([s], AT, (), 'fpb'); assert len(b) <= 0x80; f = ftp(); ldfile.load(f, [(AT, b.ljust(0x80, b'\0') + b''.join(P))]); go = lambda i: 'mcall %x %x' % (y['fpb'], i)
    SC = [(857, -5331, 0), (857, -5331, 90), (1400, -5335, 180), (857, -5331, 180)]; x, yy, yaw = SC[sc]; D = {}
    # time of the pass itself from the time stamps the chip writes before and after step 45 (all of the post-processing); four sets of reports, one per picture
    NG, STEP = 48, 45; KK = [k for k in K if k != 'init']; PART = 18; ok = lambda v: 1e5 < v < 2e7
    def times(a, AD):
        R = {int(m[1], 16): [int(x, 16) for x in m[2].split()] for m in re.finditer(r'([0-9a-f]{8}):((?: [0-9a-f]{8}){8})', a)}; o = []
        for x in AD:
            if x in R: w = R[x]; o.append((w[4] << 32 | w[5]) - (w[0] << 32 | w[1]))
        return [v / 1e6 for v in o if ok(v)]
    try:
        a = send(f, 'r32 %x 4' % VR, 8, 1); assert ORIG[:16].hex(' ', 4) in a, a
        a = send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500; gpu 1; wait 300' % (crowd.total(), x, yy, yaw, x, yy, yaw), 40, 1.5, 6)
        m = re.search(r'base (\d+) reports ([0-9a-f]+)', a); base, rep = int(m[1]), int(m[2], 16); assert base and rep, a; AD = [rep + 16 * (base + s * 2 * NG + 2 * STEP) for s in range(4)]; rd = '; '.join('r32 %x 8' % v for v in AD); Q = {k: [] for k in K}
        for r in range(RN):
            for i in range(0, len(KK), PART):
                G = KK[i:i + PART]; G = ['init'] + (G if r % 2 == 0 else G[::-1]) + ['init']; a = send(f, '; '.join('mark v; %s; wait 230; %s' % (go(1 + K.index(k)), rd) for k in G), 40, 1, len(G) * .3); L = a.split('mark v')[1:]; assert len(L) == len(G), (len(L), len(G), a[-300:])
                T = [times(q, AD) for q in L]; b0 = [v for q in (T[0], T[-1]) for v in q]; assert b0, a[:600]; b0 = sum(b0) / len(b0)
                for k, q in list(zip(G, T))[:-1]:
                    if q: Q[k].append((sum(q) / len(q), sum(q) / len(q) - b0))
        for k in K:
            v = [d for _, d in Q[k]]; n = len(V[k]) - 7
            if not v: print('%-24s keine Zeitstempel' % k); continue
            m = sum(v) / len(v); s = (sum((d - m) ** 2 for d in v) / max(1, len(v) - 1) / len(v)) ** .5; print('%-24s %6.3f ms  %+7.3f +- %.3f ms  %6.1f Takte je Pixel%s' % (k, sum(t for t, _ in Q[k]) / len(v), m, s, m / .0576, '  %5.2f je Befehl (%d)' % (m / .0576 / n, n) if n > 0 else ''), flush=True)
    finally: print(send(f, go(0) + '; gpu 0; wait 200; r32 %x 4; pad 150 0008; wait 500; where' % VR, 15, 1.5).strip()[-200:]); f.quit()
