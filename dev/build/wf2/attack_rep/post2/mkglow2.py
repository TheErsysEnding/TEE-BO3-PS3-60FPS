"""mkglow2.py : writes glow.S (entries + the two pixel programs) for the repaired glow.c.  SPLIT2 = glowp.SPLIT of post with the right coordinates, colour correction unchanged (glowp.CCG)"""
import sys,struct,json,os; os.environ['OPENBLAS_NUM_THREADS']='1'; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src']
import glowp; from fx import asm
SPLIT2=glowp.SPLIT.replace('TEX H0.xyz, f[TEX0].zwzz tex0','ADD R0.xy, f[TEX0].zwzz, {0.5, -0.5, 0, 0}\nTEX H0.xyz, R0 tex0'); assert SPLIT2!=glowp.SPLIT
LOW=SPLIT2.replace('MUL.X H0.xyz, R1, {0.00392156862745098}.x','MOV.X H0.xyz, H4'); assert LOW!=SPLIT2                         # only for the simulator, which knows one target per draw
if __name__=='__main__':
    a,b=asm(SPLIT2),asm(glowp.CCG); assert len(a)<=192 and len(b)==400,(len(a),len(b)); d=a.ljust(192,b'\0')+b; L=struct.unpack('>%dI'%(len(d)//4),d)
    o=['# glow.S (post, repaired by attack_rep): made by mkglow2.py: the two entries of glow.c and our two pixel programs (SPLIT2 at +0, CCG at +192)','.text','.globl glow_split, glow_apply','glow_split:','    li 4,0','    b 1f','glow_apply:','    li 4,1',
       '1:  mflr 0','    bcl 20,31,2f','2:  mflr 3','    mtlr 0','    addi 3,3,glow_prog-2b','    b .glow_c','    .balign 16','glow_prog:']+['    .long '+', '.join('0x%08x'%v for v in L[i:i+8]) for i in range(0,len(L),8)]
    P='@BO3@/build/wf2/attack_rep/post2/'; open(P+'glow.S','w',newline='\n').write('\n'.join(o)+'\n')
    J=json.load(open('@BO3@/build/wf2/post/part/part_post2.json')); J['note']='repaired by attack_rep (glow no longer half a pixel beside its place). '+J['note']; J['parts']['regs']['files']=['build/wf2/attack_rep/post2/regs.S']; J['parts']['glow']['files']=['build/wf2/attack_rep/post2/glow.S','build/wf2/attack_rep/post2/glow.c']
    open(P+'part_post2.json','w',newline='\n').write(json.dumps(J,indent=1)+'\n'); print(len(a),'bytes split,',len(b),'bytes colour correction')
    for n,t in (('split2',SPLIT2),('low2',LOW),('ccg',glowp.CCG)): open('@BO3@/build/wf2/attack_rep/sim/%s.fp'%n,'wb').write(asm(t))
