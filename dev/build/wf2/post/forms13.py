"""forms13.py: the second generation of the three programs, built for the passes of the chip (model: cyc.py): every pass reads at most two full registers and writes at most two.
FX13: edge smoothing, 13 passes instead of 18; CC8: colour correction, 8 instead of 10; FZ4: depth copy, 4 instead of 7"""
import sys; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
from pbsets import A_, B_, C_, D_, K, L3, CX, CY
FX13 = '''# 1
TEX H0.w, f[TEX0].zyxx, tex0 @n
ADD.X H0.z, H0.w, {0.001953125}.x
# 2
TEX H1.w, f[TEX0].xwxx, tex0 @n
ADD.X H1.x, H1.w, -H0.z
MIN.X H2.w, H0.z, H1.w
# 3
MIN.X H2.z, -H0.z, -H1.w
TEX H0.w, f[TEX0], tex0 @n
MAD.X H1.xy, H0.w, {-1, 1}, H1.x
MIN.X H2.w, H2.w, H0.w
# 4
MIN.X H2.z, H2.z, -H0.w
TEX H0.w, f[TEX0].zwzz, tex0 @n
MAD.X H3.zw, H0.w, {1, -1}.xxxy, H1.xxxy
MIN.X H2.x, H2.w, H0.w
# 5
MIN.X H2.w, H2.z, -H0.w
TEX H1, f[TEX1], tex0 @n
DP2.X H3.x, H3.zwzz, H3.zwzz
MAD_sat.X H0.zw, H1.w, {-1, 1}.xxxy, -H2.wwwx
# 6
DIVSQ.X H3.xy, H3.zwzz, H3.x
MOV R2.zw, f[TEX1].xxxy @n
MIN_x8.X H3.z, |H3.x|, |H3.y|
ADD_x4.X H3.w, H0.z, H0.w
# 7
DIV.H H4.xy, H3, H3.z @m2d
ADD CC -.w, H3.w, H2.w
MAD R3, H3.xyxy, {%r, %r, %r, %r}, R2.zwzw
# 8
TEX H0, R3, tex0
MAD R2, H4.xyxy, {%r, %r, %r, %r}, R2.zwzw
# 9
TEX H3, R3.zwzz, tex0
ADD_d2.X H0, H3, H0
# 10
TEX H3, R2.zwzz, tex0
MOV.X H1, H0 (GE.wwww)
# 11
MOV.X H2.w, {2}.x (LT.wwww)
TEX H0, R2, tex0
ADD_d2.X H3, H3, H0
# 12
ADD_d2.X H0, H3, H1
MAD CC -.xy, H0.w, {-1, 1}, H2.xwxx
# 13
MOV.X H0, H1 (GT.xxxx)
MOV.X H0, H1 (GT.yyyy)'''.replace(', tex0', ' tex0') % (A_, B_, -A_, -B_, C_, D_, -C_, -D_)
CC8 = '''TEX H0.xyz, f[TEX0] tex2
TEX H1.xyz, f[TEX0] tex0
MAD.X H0.xyz, H0, {4}.x, H1
MUL.X H0.xyz, H0, {%r}.x
EX2.X H1.x, H0.x
ADD_sat.X H0.w, -H1.x, {1}.x
EX2.X H1.y, H0.y
DIVSQ.X H0.x, |H0.w|, H0.w
ADD_sat.X H0.w, -H1.y, {1}.x
EX2.X H1.z, H0.z
DIVSQ.X H0.y, |H0.w|, H0.w
ADD_sat.X H0.w, -H1.z, {1}.x
DIVSQ.X H0.z, |H0.w|, H0.w
MAD.X H0.xyz, H0, {0.96875, 0.015625}.x, {0.96875, 0.015625}.y
TEX H0.xyz, H0 tex1
DP3 H0.w, H0, %s''' % (K, L3)
FZ4 = '''TEX R0.xyw, f[TEX0] tex0
MAD R0.w, R0, {255, -126.5}.x, {255, -126.5}.y
DP2A R0.x, R0, {%r, %r, 1}, {%r, %r, 1}.z
FLR R0.w, R0.w
EX2 R0.w, R0.w
MUL_sat R0.y, R0.x, R0.w
MUL R0.w, R0.x, R0.w
MAD R0, R0.w, {1e-19}.x, R0.y''' % (CX, CY, CX, CY)
CN8 = '''TEX H0.xyz, f[TEX0] tex0
MUL.X H0.xyz, H0, {-5.19921875}.x
EX2.X H1.x, H0.x
ADD_sat.X H0.w, -H1.x, {1}.x
EX2.X H1.y, H0.y
DIVSQ.X H0.x, |H0.w|, H0.w
ADD_sat.X H0.w, -H1.y, {1}.x
EX2.X H1.z, H0.z
DIVSQ.X H0.y, |H0.w|, H0.w
ADD_sat.X H0.w, -H1.z, {1}.x
DIVSQ.X H0.z, |H0.w|, H0.w
MAD.X H0.xyz, H0, {0.96875, 0.015625}.x, {0.96875, 0.015625}.y
TEX H0, H0 tex1'''
if __name__ == '__main__':
    import cyc; from fx import asm, words, text
    for n, t, cube in (('FX13', FX13, ()), ('CC8', CC8, (1,)), ('FZ4', FZ4, ()), ('CN8', CN8, (1,))): b = asm(t); print(n, len(b), 'bytes'); print(cyc.report(b, cube))
