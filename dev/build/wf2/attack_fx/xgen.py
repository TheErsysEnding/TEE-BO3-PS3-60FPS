"""xgen.py: fx2gen.py with 16 bit rounding at the places where the old program rounds (environment XV = letters: a end of the blend of two pictures, s square of one picture, m product colour x picture, g sum with the glow, v vertex colour, t scene fog)"""
import os
s=open('@BO3@/build/wf2/attack_fx/fx2gen.py',encoding='utf8').read(); V=os.environ.get('XV','as')
def rep(a,b):
    global s; assert s.count(a)>=1,a; s=s.replace(a,b)
if 'a' in V: rep("a('ADD R0, R3, R0 (NE.xxxx)')","a('ADD.X R0, R3, R0 (NE.xxxx)')")
if 's' in V: rep("a('MUL R0.xyz, R0, R0'+q)","(a('ADD CC -.w, R5.x, -R7.z') if L else None); a('MUL.X R0.xyz, R0, R0 '+('(NE.wwww)' if L else '(EQ.xxxx)')); a('MUL R0.xyz, R0, R0 (NE.xxxx)')")
if 'm' in V: rep("a('MUL R1, R1, R0 (EQ.wwww)')","a('MUL.X R1, R1, R0 (EQ.wwww)')"); rep("else: a('MUL R1, R1, R0')","else: a('MUL.X R1, R1, R0')")
if 'M' in V: rep("a('MUL R1, R1, R0 (EQ.wwww)')","a('MUL%s R1, R1, R0 (EQ.wwww)'%('' if K else '.X'))"); rep("else: a('MUL R1, R1, R0')","else: a('MUL%s R1, R1, R0'%('' if K else '.X'))")
if 'g' in V: rep("'MAD R1.xyz, f[TEX7], R1.w, R1 (NE.wwww)'","'MAD.X R1.xyz, f[TEX7], R1.w, R1 (NE.wwww)'"); rep("'MAD R1.xyz, f[TEX7], R0.x, R1 (EQ.wwww)'","'MAD.X R1.xyz, f[TEX7], R0.x, R1 (EQ.wwww)'")
if 'd' in V: rep("a('DIV_sat R0.xyz, R0, R0.w'+q)","a('DIV_sat.X R0.xyz, R0, R0.w'+q)")
if 'w' in V: rep("a('MUL R1.w, f[COL0], R0.x')","a('MUL.X R1.w, f[COL0], R0.x')")
exec(compile(s,'xgen','exec'))
if __name__=='__main__': pass
