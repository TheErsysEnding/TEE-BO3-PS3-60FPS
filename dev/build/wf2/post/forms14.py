"""forms14.py: edge smoothing WITHOUT condition codes (they were never measured and are the best explanation for the 4 cycles that the model does not know): comparisons give 0 or 1, LRP chooses.
FX15: exactly the numbers of the original (also alpha), 13 passes.  FX15M: the same without LRP, 14 passes.  FX14: 12 passes, the last test calculated in one step (differs when the brightness lies on the limit; alpha not kept)
DIAG: FX13 with parts made harmless (wrong picture, only for measuring what the condition codes cost)"""
from forms13 import FX13
import re
_l = FX13.split('\n'); HEAD5 = '\n'.join(_l[:_l.index('# 7')]); R3K = [x for x in _l if x.startswith('MAD R3')][0]; R2K = [x for x in _l if x.startswith('MAD R2')][0]
R4K = R2K.replace('MAD R2', 'MAD R4')
FX15 = HEAD5 + '''
# 7: H4.w = 1 when the place is flat (then the pixel stays as it is)
DIV.H H4.xy, H3, H3.z @m2d
SLT.X H4.w, H3.w, -H2.w
''' + R3K + '''
# 8
TEX H0, R3 tex0
''' + R4K + '''
# 9
MAD.X H2.w, H4.w, {4}.x, H2.w
TEX H3, R3.zwzz tex0
ADD_d2.X H0, H3, H0
# 10
TEX H3, R4.zwzz tex0
LRP.X H1, H4.w, H1, H0
# 11
TEX H0, R4 tex0
ADD_d2.X H3, H3, H0
# 12
ADD_d2.X H0.w, H3, H1
SLT.X H0.x, H0.w, H2.x
SLT.X H2.w, -H0.w, H2.w
# 13
SLE_d2.X H0.w, H0.x, -H2.w
LRP.X H0, H0.w, H3, H1'''
FX15M = HEAD5 + '''
# 7
DIV.H H4.xy, H3, H3.z @m2d
SLT.X H4.w, H3.w, -H2.w
''' + R3K + '''
# 8
TEX H0, R3 tex0
''' + R4K + '''
# 9
MAD.X H2.w, H4.w, {4}.x, H2.w
TEX H3, R3.zwzz tex0
ADD_d2.X H0, H3, H0
# 10
TEX H3, R4.zwzz tex0
MAD.X H0, H0, -H4.w, H0
# 11
TEX H5, R4 tex0
MAD.X H1, H1, H4.w, H0
# 12
ADD_d2.X H3, H3, H5
ADD_d2.X H0.w, H3, H1
# 13
SLT.X H0.x, H0.w, H2.x
SLT.X H2.w, -H0.w, H2.w
SLE_d2.X H0.w, H0.x, -H2.w
# 14
MAD.X H1, H1, -H0.w, H1
MAD.X H0, H3, H0.w, H1'''
FX14 = HEAD5 + '''
# 7
DIV.H H4.xy, H3, H3.z @m2d
SLT.X H2.z, H3.w, -H2.w
''' + R3K + '''
# 8: twice the middle and half the width of the allowed range
ADD_x2.X H3.z, H2.x, -H2.w
ADD.X H2.w, -H2.w, -H2.x
TEX H0, R3 tex0
''' + R2K + '''
# 9
ADD.X H0.w, H0.w, -H3.z
TEX H3, R3.zwzz tex0
ADD_d2.X H0, H3, H0
# 10
TEX H3, R2.zwzz tex0
LRP.X H1.xyz, H2.z, H1, H0
MAD.X H0.w, H2.z, {4}.x, H0.w
# 11
MAD.X H2.z, H3.w, {0.5}.x, H0.w
TEX H0, R2 tex0
ADD_d2.X H3.xyz, H3, H0
MAD.X H3.w, H0.w, {0.5}.x, H2.z
# 12
SGE_d2.X H3.w, H2.w, |H3.w|
LRP.X H0, H3.w, H3, H1'''
# mixtures: only the first / only the last choice without condition codes
FX15A = FX15[:FX15.index('# 12')] + FX13[FX13.index('# 12'):]
FX15B = FX13[:FX13.index('# 12')] + FX15[FX15.index('# 12'):]
_no = lambda t: t.replace('MOV.X H1, H0 (GE.wwww)', 'MOV.X H1, H0').replace('MOV.X H2.w, {2}.x (LT.wwww)', 'MOV.X H2.w, {2}.x')
_n2 = lambda t: t.replace('MOV.X H0, H1 (GT.xxxx)', 'MOV.X H0, H1').replace('MOV.X H0, H1 (GT.yyyy)', 'MOV.X H0, H1')
_s1 = lambda t: t.replace('ADD CC -.w, H3.w, H2.w', 'ADD.X H2.z, H3.w, H2.w'); _s2 = lambda t: t.replace('MAD CC -.xy, H0.w, {-1, 1}, H2.xwxx', 'MAD.X H1.xy, H0.w, {-1, 1}, H2.xwxx')
DIAG = {'FX13': FX13, 'no condition code at all': _no(_n2(_s1(_s2(FX13)))), 'conditions out, codes still written': _no(_n2(FX13)), 'codes not written, conditions still there': _s1(_s2(FX13)), 'first group out': _no(_s1(FX13)), 'last group out': _n2(_s2(FX13)),
  'FX15': FX15, 'FX15A': FX15A, 'FX15B': FX15B, 'FX15M': FX15M, 'FX14': FX14,
  'only the 9 reads': 'TEX H0, f[TEX0].zyxx tex0 @n\nTEX H1, f[TEX0].xwxx tex0 @n\nADD.X H0, H0, H1\nTEX H1, f[TEX0] tex0 @n\nADD.X H0, H0, H1\nTEX H1, f[TEX0].zwzz tex0 @n\nADD.X H0, H0, H1\nTEX H1, f[TEX1] tex0 @n\nADD.X H0, H0, H1\nMOV R2.zw, f[TEX1].xxxy @n\n' + R3K.replace('H3.xyxy', 'H0.xyxy')
    + '\nTEX H1, R3 tex0\nADD.X H0, H0, H1\nTEX H1, R3.zwzz tex0\nADD.X H0, H0, H1\n' + R2K.replace('MAD R2', 'MAD R3').replace('H4.xyxy', 'H0.xyxy') + '\nTEX H1, R3 tex0\nADD.X H0, H0, H1\nTEX H1, R3.zwzz tex0\nADD.X H0, H0, H1'}
assert len(set(DIAG.values())) == len(DIAG)
if __name__ == '__main__':
    import sys; A = sys.argv[1:]; sys.argv = ['x']
    import numpy as np, ir, pbsets, cyc, numtest; from fx import asm, words, text
    for n, t in DIAG.items():
        b = asm(t); P = ir.load(b); T = {}; 'codes not' in n or ir.sem(P, tab=T); print('%-42s %2d instructions, %3d bytes, registers %d, model %s' % (n, len(P), len(b), ir.regs(P), cyc.report(b).split(' cycles')[0]))
    o = pbsets.orig(pbsets.FX, 880); O = ir.load(o[:words(o)[1]])
    for n in A or ('FX15', 'FX15A', 'FX15B', 'FX15M', 'FX14'):
        B = ir.load(asm(DIAG[n])); R = np.random.default_rng(5); tot = b8 = rgb = far = 0; big = np.zeros(6, int)
        for trunc in (0, 1):
            for rnd in range(16):
                N = 100000; inp, make = numtest.edge(N, R, rnd % 4); a = numtest.run(O, inp, make(), N, trunc); b = numtest.run(B, inp, make(), N, trunc); d = np.abs(np.round(a * 255) - np.round(b * 255)); tot += N; b8 += int((d.max(0) > 0).sum()); m = d[:3].max(0); rgb += int((m > 0).sum()); far += int((np.abs(a - b).max(0) > 0).sum()); big += np.histogram(m, [.5, 1.5, 2.5, 4.5, 9.5, 30.5, 999])[0]
        print('%-6s against the original: %d tests, 8 bit result different (with alpha) %d, colour different %d, any difference %d; sizes 1, 2, 3-4, 5-9, 10-30, more: %s' % (n, tot, b8, rgb, far, big))
