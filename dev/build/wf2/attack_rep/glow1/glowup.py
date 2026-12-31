"""glowup.py : the glow in ONE 8 bit picture as the brightness it would have alone in the finished picture: u = sqrt(1 - 2^(-1.3 glow)), 0..1 for every glow from 0 to infinity.
SQU = the small pass that makes it (160 x 90), CCU = colour correction: 1 - 2^(-1.3 (4 scene + glow)) = 1 - 2^(-5.2 scene) * (1 - u*u): as many instructions as the game's program, one 8 bit read instead of a half float read"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src']
import forms13; from fx import asm
C='{-1.2998046875, 1.0000001192092896, 0.0, 0.0}'
SQU=f'''ADD R0.xy, f[TEX0].zwzz, {{0.5, -0.5, 0, 0}}
TEX H0.xyz, R0 tex0
MUL R1.xyz, H0, {C}.x
EX2 R0.x, R1.x
EX2 R0.y, R1.y
EX2 R0.z, R1.z
ADD_sat R1.xyz, -R0, {C}.y
DIVSQ.X H0.x, R1.x, R1.x
DIVSQ.X H0.y, R1.y, R1.y
DIVSQ.X H0.z, R1.z, R1.z'''
def ccu(T='R1',m='MAD',tail=None):
    return f'''TEX H0.xyz, f[TEX0] tex2
TEX H1.xyz, f[TEX0] tex0
MUL.X H0.xyz, H0, {{-5.19921875}}.x
{m} {T}.xyz, -H1, H1, {{1}}.x
EX2.X H1.x, H0.x
MAD_sat.X H0.w, -H1.x, {T}.x, {{1}}.x
EX2.X H1.y, H0.y
DIVSQ.X H0.x, |H0.w|, H0.w
MAD_sat.X H0.w, -H1.y, {T}.y, {{1}}.x
EX2.X H1.z, H0.z
DIVSQ.X H0.y, |H0.w|, H0.w
MAD_sat.X H0.w, -H1.z, {T}.z, {{1}}.x
DIVSQ.X H0.z, |H0.w|, H0.w
'''+'\n'.join(forms13.CC8.split('\n')[13:])
CCU=ccu(); CCH=ccu('H2','MAD.X')
if __name__=='__main__':
    import cyc; from fx import words,text
    for n,t,c in (('SQU',SQU,()),('CCU',CCU,(1,)),('CCH',CCH,(1,)),('CC8',forms13.CC8,(1,))): b=asm(t); print(n,len(b),'bytes',str(cyc.report(b,c)).split('\n')[0])
    print('\n'.join('    '+x for x in text(asm(CCU))))
