"""mkglow1.py : writes glow.S (entries + the two pixel programs of glowup.py) and the two part files (live = with switches and the test of the registers, final = for the patch)"""
import sys,struct,json; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/attack_rep/glow1']
import glowup; from fx import asm
a,b=asm(glowup.SQU),asm(glowup.CCU); assert len(a)==208 and len(b)==368,(len(a),len(b)); d=a.ljust(256,b'\0')+b; L=struct.unpack('>%dI'%(len(d)//4),d); P='@BO3@/build/wf2/attack_rep/glow1/'
o=['# glow.S (attack_rep): made by mkglow1.py: the two entries of glow.c and our two pixel programs (SQU at +0, CCU at +256)','.text','.globl glow_split, glow_apply','glow_split:','    li 4,0','    b 1f','glow_apply:','    li 4,1',
   '1:  mflr 0','    bcl 20,31,2f','2:  mflr 3','    mtlr 0','    addi 3,3,glow_prog-2b','    b .glow_c','    .balign 16','glow_prog:']+['    .long '+', '.join('0x%08x'%v for v in L[i:i+8]) for i in range(0,len(L),8)]
open(P+'glow.S','w',newline='\n').write('\n'.join(o)+'\n')
J=json.load(open('@BO3@/build/wf2/attack_rep/post2/part_post2.json')); J['note']='glow in ONE 8 bit picture (attack_rep): word 2c9ea80 0 = new, 1 = as the game.  regs of post unchanged: word 2c9ea00 = number of registers of the 4-tap passes (hex, 2 = the game), 2c9ea04 the same for the blur passes'
J['parts']['regs']['files']=['build/wf2/attack_rep/post2/regs.S']; J['parts']['glow']['files']=['build/wf2/attack_rep/glow1/glow.S','build/wf2/attack_rep/glow1/glow.c']; open(P+'live.json','w',newline='\n').write(json.dumps(J,indent=1)+'\n')
F=dict(J); F['note']='for the patch: glow in ONE 8 bit picture, always on (switch word = first word of its 128 bytes of work memory: 1 = as the game)'; F['parts']={'glow':J['parts']['glow']}; F['variants']={'0':[],'1':['glow']}; open(P+'final/part.json','w',newline='\n').write(json.dumps(F,indent=1)+'\n'); print('written',len(a),len(b))
