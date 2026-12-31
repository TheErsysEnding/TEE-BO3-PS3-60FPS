"""fxt.py approaches name [variants]: when exactly does the main thread start the effect jobs and when does it wait for them? Records entry and exit of the calls in SITES for every picture (loaded live), while the figure fires in bursts as in hitab.py.
Results per state: time of every point after the start of the effect update, mean over the pictures without fire, with fire, and with fire but one thing switched off"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x','0','x']
import struct,cload,ldfile
SITES=[(0x16f104,'Start update'),(0x16f168,'Start remaining'),(0x16f218,'417d00 Sicht'),(0x16f234,'Start portalled+post'),(0x16f42c,'Bild zeichnen d1e70'),(0x41e880,'warte dynmodel'),(0x41e890,'warte dynbrush'),(0x41e89c,'3e9e68'),(0x41e8ac,'warte update'),(0x41e8bc,'warte remaining'),
       (0x41e8cc,'warte portalled'),(0x41e8dc,'warte post'),(0x41e978,'warte sceneent'),(0x41e988,'warte dobj_skin'),(0x41e998,'warte dobj_skel'),(0x41e9a8,'warte model_skel'),(0x41ea0c,'Start marks'),(0x41f060,'warte marks')]
n=len(SITES); DATA,ROOM=ldfile.AREA['pred']; AT,CMAX=ldfile.CODE['pred']; TAB=DATA; HDR=DATA+16*32; RING=DATA+0x240; ENT=8+4*n; NE=min(220,(ROOM-0x240)//ENT)
def word(F,a): return struct.unpack_from('>I',F,a-0x10000)[0]
def source(F):
    s=' .text\n .globl _start\n_start:\n'
    for k,(a,_) in enumerate(SITES):
        x=word(F,a); assert x>>26==18 and x&3==1,'%x is no call: %08x'%(a,x); d=x&0x3fffffc; d-=0x4000000 if d&0x2000000 else 0; t=a+d; e=TAB+16*k
        s+=' .globl s%d\ns%d: mflr 0\n lis 12,%d@ha\n stw 0,%d@l(12)\n mftb 0\n stw 0,%d@l(12)\n bl a%06x\n mftb 0\n lis 12,%d@ha\n stw 0,%d@l(12)\n'%(k,k,e,e,e+4,t,e,e+8)
        if a==0x16f42c: s+=' stdu 1,-128(1)\n std 3,112(1)\n bl .commit\n ld 3,112(1)\n addi 1,1,128\n lis 12,%d@ha\n'%e
        s+=' lwz 0,%d@l(12)\n mtlr 0\n blr\n'%e
    return s
C='''typedef unsigned int u32; typedef unsigned short u16; typedef volatile u32 vu32; typedef volatile u16 vu16;
/* once per picture, after the scene was handed over: all times as 16 bit numbers in steps of 32 ticks (0.4 us) after the first point */
void commit(void)
{
    vu32 *t=(vu32*)%#xu,*h=(vu32*)%#xu; u32 i,k=h[0],b=t[1]; vu32 *o; vu16 *q;
    if(k>=h[1]) return;
    o=(vu32*)(%#xu+k*%du); o[0]=b; q=(vu16*)(o+1); q[0]=*(vu32*)0x18c4868u; q[1]=*(vu32*)h[2]>>16; q+=2;
    for(i=0;i<%du;i++){ u32 a=(t[4*i+1]-b)>>5,c=(t[4*i+2]-b)>>5; q[2*i]=a>65535?65535:a; q[2*i+1]=c>65535?65535:c; }
    h[0]=k+1;
}
'''%(TAB,HDR,RING,ENT,n)
def build(F):
    P='@BO3@/build/pred/'; open(P+'fxt.S','w',newline='\n').write(source(F)); open(P+'fxtc.c','w',newline='\n').write(C); return cload.build([P+'fxt.S',P+'fxtc.c'],AT,(),'fxt')
def bl(a,t): return 0x48000001|(t-a)&0x3fffffc
if __name__=='__main__':
    NAP=int(ARG[0]); NM=ARG[1]; VV=ARG[2] if len(ARG)>2 else 'fx'; sys.argv=['x']; import fxt as Z       # own names stay apart from those of hitab (RING, word, build exist there too)
    sys.argv=['x','0',NM,VV,'1','5']; import hitab as H; from hitab import f,z,send,get,T,E,SE,VAR,approach,off_all,r32s,time,json; EF=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); b,s=Z.build(EF); S=Z.SITES; W0=[Z.word(EF,a) for a,_ in S]
    on_='; '.join('code %x %08x'%(a,Z.bl(a,s['s%d'%k])) for k,(a,_) in enumerate(S)); of_='; '.join('code %x %08x'%(a,w) for (a,_),w in zip(S,W0)); Q=[]
    assert r32s([a for a,_ in S])==W0,'Code anders als in der Datei'
    ldfile.load(f,[(Z.TAB,bytes(16*Z.n)),(Z.HDR,struct.pack('>4I',Z.NE,Z.NE,E+SE*z+540,0)),(Z.AT,b)]); a=send(f,on_+'; r32 %x 1'%S[0][0],15,1); assert '%08x: %08x'%(S[0][0],Z.bl(S[0][0],s['s0'])) in a,a[-200:]
    H.EX[1]='w32 %x 0; '%Z.HDR                              # the ring holds 220 pictures = 3 s: from the second burst on
    try:
        for i in range(NAP):
            for var in VAR:
                R,dt,hit,B,order,d,side,cnt=approach(var,(i+1)%2); send(f,'dump %x %x'%(Z.HDR,Z.RING-Z.HDR+Z.ENT*Z.NE),12,1,.5); time.sleep(.5); q=get(f,T+'tee_dump.bin'); m=struct.unpack('>I',q[:4])[0]; o=Z.RING-Z.HDR
                P=[struct.unpack('>I%dH'%(2+2*Z.n),q[o+Z.ENT*j:o+Z.ENT*j+Z.ENT]) for j in range(min(m,Z.NE))]; Q.append((var,order,side,R,P,[list(x) for x in B],hit)); print('%d %s Seite %d %3.0f: %d Bilder, %d mit Zeiten, Salven %s'%(i+1,var,side,d,cnt,len(P),' '.join('%s%d:%d'%('' if s_ else '*',sum(1 for h_ in set(hit) if x[0]<=h_<=x[-1]+3),len(x)) for s_,x in zip(order,B))),flush=True)
    finally:
        send(f,of_,12,1); off_all(); print('zurueckgestellt',r32s([a for a,_ in S])==W0); f.quit(); json.dump(Q,open('@BO3@/logs/fxt_%s.json'%NM,'w'))
