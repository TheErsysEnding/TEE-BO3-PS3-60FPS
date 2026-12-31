"""makes pbox/pbox.S: quick answers for 966828 (moving box against box)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from sched import *
D = '@BO3@/build/wf1/r2_rays/pbox/'
B = [x.strip() for x in """
 vsubfp %f10,%b0,%a1
 vsubfp %f9,%b1,%a0
 vmaxfp %P,%d,v0
 vminfp %N,%d,v0
 vandc %ad,%d,%sg
 vmaddfp %tol,%ad,%c,%c
 vsubfp %n1,%f10,%P
 vsubfp %n2,%N,%f9
 vsubfp %y1,%f10,%N
 vsubfp %y2,%P,%f9
 vmaxfp %no,%n1,%n2
 vmaxfp %ye,%y1,%y2
 vxor %mt,%tol,%sg
 vcmpgtfp %g1,%no,%tol
 vcmpgtfp %g2,%mt,%ye
 vsldoi v2,v0,%g1,12
 vsldoi v3,v1,%g2,12""".strip().split('\n')]
HEAD = """# 966828 (physics: does the moving box A touch box B during this step, and when?): r3, r4 box A, r5 its way, r6, r7 box B, r8 -> time. The old function divides six times and compares step by step.
# Nearly every call is clear without a division: the boxes stay apart along one axis from beginning to end (answer 0), or they overlap along all axes from beginning to end (answer 1, time 0). Both are asked
# here with a distance of 2^-20 x (1 + way) in reserve; every other case (touches on the way, close to a border, not a number) and boxes that do not lie on 16 bytes go to the old function. Made by pbox/pbox.py.
 .text
 .globl _start
_start:
 .globl t_box
 .align 4
t_box: or 9,3,4
 or 10,5,6
"""
load = [x.strip() for x in """
 lvx %a0,r0,r3
 lvx %a1,r0,r4
 lvx %d,r0,r5
 lvx %b0,r0,r6
 lvx %b1,r0,r7
 vspltisw %one,1
 vspltisw v1,-1
 vxor v0,v0,v0
 vcfsx %c,%one,20
 vslw %sg,v1,v1""".strip().split('\n')]
if 'vcfsx' not in LAT: LAT['vcfsx'] = 12
L, c = schedule(load + B, ['v%d' % i for i in range(2, 14)], 1, 'pbox')
L = [num(l) for l in L]
# the test of the addresses goes between the first loads
i = [k for k, l in enumerate(L) if l.split()[0] == 'lvx'][3]
L[i:i] = [' or 9,9,7', ' or 9,9,10', ' andi. 9,9,15', ' bne old']
TAIL = """
 vcmpequw. 4,2,0                # 0 or no gap in x, y, z
 bge 6,no
 vcmpequw. 5,3,1                # overlap at both ends in x, y, z
 li 0,0
 bge 6,old
 li 3,1
 stw 0,0(8)                     # time 0
 blr
no: li 3,0
 blr
old: stdu 1,-80(1)              # first instruction of 966828
 b a96682c
"""
t = HEAD + '\n'.join(' ' + l.strip() for l in L) + TAIL
open(D + 'pbox.S', 'w', encoding='utf8', newline='\n').write(t); print(t)
