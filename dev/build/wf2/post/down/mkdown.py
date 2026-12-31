"""mkdown.py: writes down.S (entry + our pixel programs) and the two json files (live test, final form); sums of the game's programs whose places we take come from the recording"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys, struct, json; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src']; sys.argv=['x']
import pm; from fx import asm, words
Y=1/720; E=.5/256/720; X=(.25+.5/256)/960                      # a row of the scene; half a step of the filter's fraction (the chip cuts it off: 127 of 256 as in the game's pass); distance of the two probes
MIX='''
MAD R0, R0, {0.50390625, 0.49609375, 0.5}.x, {0.50390625, 0.49609375, 0.5}.z
MAD R0, R1, {0.50390625, 0.49609375, 0.5}.y, R0
FLR R0, R0
MUL H0, R0, {0.00392156862745098}.x
'''
# the chip's own filter with the steps of the first copy (3 columns, 2 rows), as the game's pass has them
A='''
ADD R1, f[TEX0].xyxy, {0, %r, 0, %r}
MOV R2, {0.003125, 0, 0, 0.002777777777777778}
TXD R0, R1.xyyy, R2.xyyy, R2.zwww tex0
TXD R1, R1.zwww, R2.xyyy, R2.zwww tex0
MAD R0, R0, {255, 0.5}.x, {255, 0.5}.y
MAD R1, R1, {255, 0.5}.x, {255, 0.5}.y
FLR R0, R0
FLR R1, R1'''%(-Y-E,Y-E)+MIX
# four plain reads: the two probes of the chip at -+ 65/256 of a column, their mean rounded up
B='''
ADD R0, f[TEX0].xyxy, {%r, %r, %r, %r}
ADD R1, f[TEX0].xyxy, {%r, %r, %r, %r}
TEX R2, R0.xyyy tex0
TEX R0, R0.zwww tex0
TEX R3, R1.xyyy tex0
TEX R1, R1.zwww tex0
ADD R0, R0, R2
ADD R1, R1, R3
MAD R0, R0, {127.5, 0.75}.x, {127.5, 0.75}.y
MAD R1, R1, {127.5, 0.75}.x, {127.5, 0.75}.y
FLR R0, R0
FLR R1, R1'''%(-X,-Y-E,X,-Y-E,-X,Y-E,X,Y-E)+MIX
M64=(1<<64)-1
def sums(b):
    a=s=0
    for v in struct.unpack('>%dQ'%(len(b)//8),b): a=(a*3+v)&M64; s^=v; s=(s<<7|s>>57)&M64
    return a,s
if __name__=='__main__':
    P='@BO3@/build/wf2/post/down/'; p=[asm(A),asm(B)]; m=pm.M('frame1',None); print('programs: %d and %d units'%tuple(len(x)//16 for x in p)); assert len(p[0])<=27*16 and len(p[1])<=28*16
    o=[m.rd(0xc31dbc40,27*16),m.rd(0xc31dc280,28*16)]
    for q in ('frame2','frame3'):
        k=pm.M(q,None); assert [k.rd(0xc31dbc40,27*16),k.rd(0xc31dc280,28*16)]==o,q
    TRI=lambda h: [0x41808,5,0x40481818,0,0,0,0x3f800000,0,0,0x44200000,0,0,0x3f800000,0x40000000,0,0,h,0,0x3f800000,0,0x40000000,0x41808,0]
    TEX=lambda a,s,q,c: [0x81a00,a,0x1a529,0x41a18,s,0x41840,q,0x41a10,0xaae4,0x81a08,0x10010303,c,0x41a14,0x2024000]
    TAR=lambda f,a: [0x180208,f,0xa00,a,0,0,0x40,0x4022c]
    W=TRI(0x44340000)+TRI(0x43b40000)+TEX(0xf80000,0x3c002d0,0x101000,0x80060070)+TEX(0x520000,0x1400168,0x100a00,0x80060000)+TAR(0x8080148,0x520000)+TAR(0x7080148,0x610000); assert len(W)==90
    pg=lambda k,mat,first: (lambda s: [mat,len(o[k])//16,len(p[k])//8,first,s[0]>>32,s[0]&0xffffffff,s[1]>>32,s[1]&0xffffffff])(sums(o[k]))
    L=[struct.unpack('>%dI'%(len(x)//4),x) for x in p]; rows=lambda v,n=8: ['    .long '+', '.join('0x%08x'%x for x in v[i:i+n]) for i in range(0,len(v),n)]
    t=['# down.S (post): made by mkdown.py: the entry of down.c, the words of the two draws as the game writes them, our pixel programs (%d and %d units; the second one only for the test)'%(len(p[0])//16,len(p[1])//16),'.text','.globl down_draw','down_draw:','    mflr 0','    bcl 20,31,1f','1:  mflr 3','    mtlr 0','    addi 3,3,down_data-1b','    b .down_c','    .balign 16','down_data:']+rows(W)
    t+=['# places: material, units of the game, 8 byte words of ours, begin of ours, two sums of the program of the game']+rows(pg(0,0x198721c,0))+['.if TEST']+rows(pg(1,0x1987234,len(p[0])//8))+['.endif']+rows(L[0],4)+['.if TEST']+rows(L[1],4)+['.endif']
    open(P+'down.S','w',newline='\n').write('\n'.join(t)+'\n'); D={'DOWNW':'work+0','NREG':8}
    J={'note':'post: the first two passes of the post-processing in one pass. word 2c9ea40: 0 = on (filter of the chip with given steps), 1 = as the game, 2 = on (four plain reads); word 2c9ea78: number of registers of the pass (hex, 0 = 8)','at':'d5f800','work':'2c9ea40','parts':{'down':{'files':['build/wf2/post/down/down.S','build/wf2/post/down/down.c'],'defs':dict(D,TEST=1),'zero':64,'places':[['3d52ac','60000000','bl down_draw']]}},'variants':{'0':[],'1':['down']}}
    open(P+'live.json','w',newline='\n').write(json.dumps(J,indent=1)+'\n'); J['parts']['down']['defs']['TEST']=0; J['note']='post: the first two passes of the post-processing in one pass (form for the build, without the second program of the test)'; open(P+'part.json','w',newline='\n').write(json.dumps(J,indent=1)+'\n')
    for n,x in zip('ab',p): open(P+'down_%s.fp'%n,'wb').write(x)
