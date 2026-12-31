"""hand.py: finished blood program (one picture, white mask, fog, soft edge, not in the range of the weapon) in hand-made orders: passes by the model"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post/dz/cl']; sys.argv=['x']
from exq import *; from fx import asm
c1='{1.9073777366429567e-06, -1.0, 0.125, 127.0}'; c2='{0.0004882887005805969}'; N='{3.9375, 0.0015625000232830644}'; F='{0.10774658620357513, 0.10774658620357513, 0.10774658620357513, 1.0}'; T='{0.005826293956488371, 0.008153126575052738, 0.009646615013480186, 0.0}'
A='TXP R3.xyw, f[TEX6] tex1\nMAD R3.xyw, R3, {255.0, 0.5}.x, {255.0, 0.5}.y\nMOV R4, f[TEX4]\nFLR R3.xyw, R3\n'
C='MAD R3.zw, R3.xxyw, %s.xxxy, %s.zzzw\nMOV R2.xy, f[TEX8].zwzw\nMAD R3.x, R3, %s.x, R3.z\nEX2_d8 R3.w, R3.w\n'%(c1,c1,c2)
E1='DIV R0.w, R0.z, R0.w\nMUL R4.xyz, R4, %s\n'%F; G='MOV R1, f[COL0]\nMAD R1.xyz, R1, %s, -R4\nMUL.X R1.w, R1, R0.x\nTEX R0.w, f[TEX0] tex0\nMAD H0.xyz, R1, R4.w, R4\nMUL H0.w, R1, R0'%T
D='MAD R0.z, R3.w, R2.x, -R3.x\nMUL R0.w, |R2.x|, R3.x\n'
V={
'W1':A+C+D+'SLE R0.y, R2.y, -R2.y\nMUL R2.w, R2.y, %s.x\n'%N+E1+'MAD_sat R0.x, R0.w, R2.w, R0.y\n'+G,
'W2 half':A+C+D+'SLE H0.x, R2.y, -R2.y\nMUL H0.w, R2.y, %s.x\n'%N+E1+'MAD_sat R0.x, R0.w, H0.w, H0.x\n'+G,
'W3 s in the numerator':A+C+D+'SLE R0.y, R2.y, -R2.y\nMUL R2.w, R2.y, %s.x\n'%N+E1+'MAD_sat R0.x, R0.w, R2.w, R0.y\n'+G}
if __name__=='__main__':
    for n,t in V.items(): print(n); show(asm(t),5)
