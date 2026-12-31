"""live.py: the timed forms of the job adder for the running game -> live/jobt.S and live_job.json. words k = form k; every form counts, for calls of the main thread only, the ticks (79.8 per us) from its first to its
last instruction: work memory 64 bytes per form: +0 sum of ticks (64 bit), +8 number of calls (64 bit), +16 ticks and +24 number of calls that took longer than 50 us (thread was interrupted), +32 longest"""
import json, gen
F=[('0','old order, nothing asked for',{}),('1','order only',dict(rd=1,grp=1)),('2','order + dcbt',dict(pf=1,rd=1,grp=1)),('3','order + store into the lines',dict(pf=3,rd=1,grp=1)),('4','order + store + next lwarx in front',dict(pf=3,rd=1,grp=1,ovl=1)),('5','order, number of the queue last',dict(rd=1,grp=1,cl=1)),('6','as 5 + store into the lines of the free list and of the type',dict(pf=4,rd=1,grp=1,cl=1))]
END='''%(l)s7: mftb 4
 cmpwi 4,0
 beq- %(l)s7
 lis 6,0x1000
 ori 6,6,0x7060
 cmplw 13,6                 # main thread only
 bne- %(l)s8
 ld 5,-8(1)
 lis 7,(WORK+%(o)d)@ha
 addi 7,7,(WORK+%(o)d)@l
 sub 4,4,5
 cmpldi 4,4000
 bgt- %(l)s9
 ld 8,0(7)
 ld 9,8(7)
 add 8,8,4
 addi 9,9,1
 std 8,0(7)
 std 9,8(7)
%(l)s8: andi. 0,3,0x102
 beqlr
 b a19158
%(l)s9: ld 8,16(7)
 ld 9,24(7)
 add 8,8,4
 addi 9,9,1
 std 8,16(7)
 std 9,24(7)
 b %(l)s8
'''
def src():
    s=' .text\n'
    for i,(k,t,o) in enumerate(F):
        l='.Lt%s_'%k; s+=' .align 7\n .globl jt_%s\n# %s\njt_%s: mftb 11\n cmpwi 11,0\n beq- jt_%s\n std 11,-8(1)\n'%(k,t,k,k)+gen.text('j'+k,end=END%dict(l=l,o=64*i),**o)
    return s
if __name__=='__main__':
    open('live/jobt.S','w',newline='\n').write(src())
    C={'at':'d5d000','work':'2c9e200','variants':{'0':[],'1':['jobt']},'parts':{'jobt':{'files':['@BO3@/build/wf1/r2_server/job/live/jobt.S'],'defs':{'WORK':'work+0'},'zero':64*len(F),'places':[['d20128','81030004','b jt_0']]}}}
    json.dump(C,open('live_job.json','w',newline='\n'),indent=1)
