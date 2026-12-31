"""valtest.py [scene]: does the chip calculate what I think?  Test programs in place of the edge smoothing pass (like src/fpbench.py), each fills the screen with an error (0 = black = as expected), a picture is taken of each.
Prints per program the mean and the largest brightness (0..255, turned back through five grey pictures) of red, green, blue.   valtest.py list = print the programs only (offline)"""
import sys, re
src = open('@BO3@/src/fpbench.py', encoding='utf8').read(); cut = src.index('def variants(names):')
b4 = open('@BO3@/build/wf2/fpopt/bench4.py', encoding='utf8').read(); pdef = b4[b4.index('def P(t):'):b4.index('import re\ndef block')]
more = 'import re\n' + pdef + r'''
def err(a, b, k=256): return P('add R2.xyz %s -%s; mul:s H0.xyz |R2| {%g %g %g %g}; mov H0.w {1 1 1 1}' % (a, b, k, k, k, k))
D = {}
for g in (0, .25, .5, .75, 1): D['grau %g' % g] = P('mov H0 {%g %g %g 1}' % (g, g, g))
vec = lambda s: 'mad R5.xyz T0.xyxx {%g %g %g %g}.xxxx {%g %g %g %g}.yzww' % ((s, -.4 * s, -.3 * s, .25 * s) * 2)
ref = '; dp3 R4.w R5 R5; divsq R3.xyz R5 R4.w; '
for s in (1, 1e-2, 1e-4, 300, 3000, 60000, 1e6): D['nrm:x von R, Laenge %g' % s] = P(vec(s) + ref + 'nrm:x H12.xyz R5') + err('R3', 'H12')
for s in (1, 1e-2, 300, 20000): D['nrm:x von H, Laenge %g' % s] = P(vec(s) + ref + 'mov:x H10.xyz R5; nrm:x H12.xyz H10') + err('R3', 'H12')
D['nrm:x vom Eingang'] = P('dp3 R4.w T0 T0; divsq R3.xyz T0 R4.w; nrm:x H12.xyz T0') + err('R3', 'H12')
D['nrm:x vom Eingang T1'] = P('dp3 R4.w T1 T1; divsq R3.xyz T1 R4.w; nrm:x H12.xyz T1') + err('R3', 'H12')
D['nrm:x vom Eingang, Minus'] = P('dp3 R4.w T0 T0; divsq R3.xyz T0 R4.w; nrm:x H12.xyz -T0') + P('add R2.xyz R3 H12; mul:s H0.xyz |R2| {256 256 256 256}; mov H0.w {1 1 1 1}')
D['nrm (32) von R, Laenge 3000'] = P(vec(3000) + ref + 'nrm R6.xyz R5') + err('R3', 'R6', 4096)
D['nrm:x von 0'] = P('mov R5.xyz {0 0 0 0}; nrm:x H12.xyz R5; mul:s H0.xyz |H12| {1 1 1 1}; mov H0.w {1 1 1 1}')
def bx(l): l[0][0][0] |= 1 << 21; return l
D['tex Bit 21 gegen 2x-1'] = P('tex H10 T0') + bx(P('tex H12 T0')) + P('mad R3.xyz H10 {2 -1 0 0}.xxxx {2 -1 0 0}.yyyy') + err('R3', 'H12', 64)
D['tex Bit 21 gegen x'] = P('tex H10 T0') + bx(P('tex H12 T0')) + err('H10', 'H12', 64)
D['SSA.x: r=|x|/4, g=|x-1|*256, b=|x+1|*256'] = P('mov R5 {0 0 0 0}') + [ins('MOV', 'R5.x', 'SSA.x')] + P('mul:s H0.x |R5| {.25 .25 .25 .25}; add R2.y R5.x {-1 -1 -1 -1}; add R2.z R5.x {1 1 1 1}; mul:s H0.yz |R2| {256 256 256 256}; mov H0.w {1 1 1 1}')
D['SSA.yzw: |x|/4'] = [ins('MOV', 'R5', 'SSA')] + P('mul:s H0.xyz |R5.yzww| {.25 .25 .25 .25}; mov H0.w {1 1 1 1}')
D['mad Eingang + zwei Zahlen'] = P('mov R3 T0; mul R3 R3 {3 0 0 0}.xxxx; add R3 R3 {-.5 0 0 0}.xxxx; mad R5 T0 {3 -.5 0 0}.xxxx {3 -.5 0 0}.yyyy') + err('R3', 'R5')
D['T0.zw, T1.zw: |x|/4'] = P('mov R5.xy T0.zwzw; mov R5.zw T1; mul:s H0.xyz |R5| {.25 .25 .25 .25}; mov H0.w {1 1 1 1}')
D['mad_x8, dp3_x4'] = P('mov R5 T0; mad:x H10.xyz R5 {.5 .25 0 0}.xxxx {.5 .25 0 0}.yyyy; mul R3.xyz H10 {8 8 8 8}') + [ins('MAD', 'H12.xyz', 'R5', ('.xxxx', (.5, .25, 0, 0)), ('.yyyy', (.5, .25, 0, 0)), p=1, sc=3)] + err('R3', 'H12', 32)
D['min(a, ex2(b)) mit b > 0'] = P('ex2:x H10.x {9 0 0 0}.xxxx; min:x H10.x H10.x {.4 0 0 0}.xxxx; mov R3.xyz {.4 .4 .4 .4}; mov H12.xyz H10.x') + err('R3', 'H12')
D = {k: T0 + v for k, v in D.items()}
'''
tail = r'''
if A and A[0] == 'list':
    for k, L in D.items(): b = prog(L); assert len(b) <= LEN, k; print('==', k, len(b)); print('\n'.join('   ' + l for l in dec(b)[0]))
else:
    from abw import *; import cload, ldfile, crowd, numpy as np; from PIL import Image; from still import still
    sc = int(A[0]) if A else 0; K = list(D); PR = [ORIG] + [prog(D[k]).ljust(LEN, b'\0') for k in K]; assert all(len(p) == LEN for p in PR)
    s = '@BO3@/build/leaf/fpb.S'; open(s, 'w', newline='\n').write('.globl fpb\nfpb: mulli 5,3,%d; lis 4,%d; ori 4,4,%d; add 4,4,5; lis 6,%d; ori 6,6,%d; rldicl 6,6,0,32; li 7,%d; mtctr 7\n1: lwz 8,0(4); stw 8,0(6); addi 4,4,4; addi 6,6,4; bdnz 1b; sync; blr\n' % (LEN, TAB >> 16, TAB & 65535, VR >> 16, VR & 65535, LEN // 4))
    b, y = cload.build([s], AT, (), 'fpb'); assert len(b) <= 0x80; f = ftp(); ldfile.load(f, [(AT, b.ljust(0x80, b'\0') + b''.join(PR))]); go = lambda i: 'mcall %x %x' % (y['fpb'], i)
    x, yy, yaw = [(857, -5331, 0), (857, -5331, 90), (1400, -5335, 180), (857, -5331, 180)][sc]; B = {0: (0x23b0000, 5120, 1280, 1080)}
    try:
        a = send(f, 'r32 %x 4' % VR, 8, 1); assert ORIG[:16].hex(' ', 4) in a, a
        send(f, 'tp %d %d 128 0 %d; wait 3000; pad 150 0008; wait 2500; gpu 1; wait 300' % (x, yy, yaw), 40, 1.5, 6); Q = {}
        for i, k in enumerate(K): Q[k] = np.asarray(Image.open(still(f, 'val_%02d' % i, B, go(1 + i) + '; wait 500; ')[0]).convert('RGB')).astype(float)
        g = np.stack([Q['grau %g' % v].mean(2) for v in (0, .25, .5, .75, 1)]); span = g[4] - g[0]; ok = (span > span.max() * .9) & (np.abs(np.diff(g, axis=0)) > 5).all(0); print('usable pixels %.1f %%, grey steps' % (100 * ok.mean()), [round(float(v[ok].mean()), 1) for v in g])
        lv = [float(v[ok].mean()) for v in g]
        for k in K:
            v = np.interp(Q[k][ok], lv, [0, 63.75, 127.5, 191.25, 255]); print('%-44s mean r %5.1f g %5.1f b %5.1f   99.9 %% below r %5.1f g %5.1f b %5.1f' % ((k,) + tuple(v.mean(0)) + tuple(np.percentile(v, 99.9, axis=0))), flush=True)
    finally: print(send(f, go(0) + '; gpu 0; wait 200; r32 %x 4; pad 150 0008; wait 500; where' % VR, 15, 1.5).strip()[-200:]); f.quit()
'''
argv = sys.argv; sys.argv = ['fpbench.py'] + argv[1:]
exec(compile(src[:cut] + more + tail, 'valtest', 'exec'), {'__name__': '__main__'})
