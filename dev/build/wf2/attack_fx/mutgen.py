"""mutgen.py: fx2gen.py with one deliberate mistake (environment MUT = number)"""
import os
s=open('@BO3@/build/wf2/attack_fx/fx2gen.py',encoding='utf8').read(); M=[
 ("no absolute value at the own depth","|R2.z|","R2.z"),
 ("no correction of the near plane","a('MUL R2.xz, R2, R1.x (EQ.xyzw)')","pass"),
 ("glow with the clamped colour","f[TEX7], R1.w, R1 (NE.wwww)","f[COL0], R1.w, R1 (NE.wwww)"),
 ("no protection for alpha 0","a('MOV CC -.z, R7.w'); a('MAX R0.w, R0, {0.0001}.x (EQ.zzzz)')","pass"),
 ("factor 0.1 percent too big","a('MOV R6.w, %s.x'%c['e'])","a('MOV R6.w, %s.x'%c['e']); a('MUL R6.w, R6, {1.001}.x')"),
 ("factor 1 percent too big","a('MOV R6.w, %s.x'%c['e'])","a('MOV R6.w, %s.x'%c['e']); a('MUL R6.w, R6, {1.01}.x')"),
 ("soft edge without the rule for 0","{1, 1e-06, 1, 0}","{1, -1, 1, 0}"),
 ("second picture with the first weight","a('ADD%s R0, R3, R0 (NE.xxxx)'","a('ADD%s R0.xyz, R3, R0 (NE.xxxx)'"),
 ("fog without its weight","'MAD R1.xyz, R1, R6.w, -R4' if K else 'ADD R1.xyz, R1, -R4'","'MUL R1.xyz, R1, R6.w' if K else 'MOV R1.xyz, R1'"),
 ("weapon range 1 percent off","{2520, -2520}.x, {2520, -2520}.y (EQ.xyzw)","{2494, -2494}.x, {2494, -2494}.y (EQ.xyzw)"),
 ("16 bit square kept although two pictures blend","'(NE.wwww)' if L else '(EQ.xxxx)'","'(NE.xxxx)' if L else '(EQ.yyyy)'"),
 ("mark w not looked at","MOV CC -.z, R7.w","MOV CC -.z, R7.y"),
]
n=int(os.environ.get('MUT','0')); t,a,b=M[n]; assert s.count(a)>=1,t; NAME=t; exec(compile(s.replace(a,b),'mut','exec'))
