"""glow1p.py : the glow for the colour correction in ONE 8 bit picture as square root: SQ = small pass that makes it (160 x 90), CC1 = colour correction that reads it (square + scene in one MAD, as long as the game's own program)"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src']
import forms13; from fx import asm
K='{0.25, 2.5e-08, 4.0, 0.0}'
SQ=f'''ADD R0.xy, f[TEX0].zwzz, {{0.5, -0.5, 0, 0}}
TEX H0.xyz, R0 tex0
MIN.X H0.xyz, H0, {K}.z
MAD R1.xyz, H0, {K}.x, {K}.y
DIVSQ.X H0.x, R1.x, R1.x
DIVSQ.X H0.y, R1.y, R1.y
DIVSQ.X H0.z, R1.z, R1.z'''
_t=forms13.CC8.split('\n'); assert _t[2]=='MAD.X H0.xyz, H0, {4}.x, H1' and _t[3]=='MUL.X H0.xyz, H0, {-1.2998046875}.x'
CC1='\n'.join(_t[:2]+['MAD.X H0.xyz, H1, H1, H0','MUL.X H0.xyz, H0, {-5.19921875}.x']+_t[4:])
if __name__=='__main__':
    import cyc; from fx import words,text
    for n,t,c in (('SQ',SQ,()),('CC1',CC1,(1,))): b=asm(t); print(n,len(b),'bytes',str(cyc.report(b,c)).split('\n')[0]); print('\n'.join('    '+x for x in text(b)[:9]))
