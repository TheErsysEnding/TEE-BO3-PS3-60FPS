import sys; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/post')
import cyc; from fx import asm, text; from ir import load, sem, regs
import forms13
K='-1.2998046875'; L='{0.29899999499320984, 0.5870000123977661, 0.11400000005960464}'
C8B='''TEX H0.xyz, f[TEX0] tex2
TEX H1.xyz, f[TEX0] tex0
MAD.X H0.xyz, H0, {4}.x, H1
MUL.X H0.xyz, H0, {%s}.x
EX2.X H1.x, H0.x
ADD_sat.X H0.w, -H1.x, {1}.x
EX2.X H1.y, H0.y
DIVSQ.X H0.x, |H0.w|, H0.w
ADD_sat.X H1.x, -H1.y, {1}.x
EX2.X H1.z, H0.z
DIVSQ.X H0.y, |H1.x|, H1.x
ADD_sat.X H1.x, -H1.z, {1}.x
DIVSQ.X H0.z, |H1.x|, H1.x
MAD.X H0.xyz, H0, {0.96875, 0.015625}.x, {0.96875, 0.015625}.y
TEX H0.xyz, H0 tex1
DP3 H0.w, H0, %s'''%(K,L)
T={}
for n,t in (('CC8',forms13.CC8),('C8B',C8B)):
    b=asm(t); P=load(b); L_=cyc.dec(b,(1,)); print(n,len(b),'bytes regs',regs(P),'model',cyc.cost(L_),'sem',sem(P,tab=T))
    try:
        for k,p in enumerate(cyc.passes(L_)): print('  ',k+1,p)
    except Exception as e: print(e)
