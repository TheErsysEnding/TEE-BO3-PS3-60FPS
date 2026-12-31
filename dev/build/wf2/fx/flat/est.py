"""est.py frame2 [min pixels]: what would it bring to treat textures of ONE COLOUR as known numbers in the pixel programs?  Every read of such a texture becomes MOV {number}, then the shortener of version 19 folds it.
Counts instructions and passes (cyc.py) before and after, weighed with the shaded pixels of the simulator."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,struct,collections,subprocess; ARG=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/mem']
import numpy as np
from tex import *; from flat import content
REC=ARG[0]; LOW=int(ARG[1]) if len(ARG)>1 else 1500
sys.path[:0]=['@BO3@/build/wf2/fx/pd','@BO3@/build/wf2/fx','@BO3@/src']
PX=collections.Counter(); HH={}
for l in open('@BO3@/build/wf2/fx/cnt/%s.txt'%REC):
    s,d,a,h,t,sh=l.split()[:6]; PX[int(s),int(a,16)]+=int(sh); HH[int(a,16)]=h
m=Mem(REC); z,R=load(REC); C={}; FL={}; ND=collections.Counter()
for i in np.nonzero((z['kind']!=9)&(z['kind']!=0))[0]:
    r=np.asarray(R[i]); p=int(r[0x8e4>>2]); s=int(z['step'][i]); ND[s,p]+=1
    if PX.get((s,p),0)<LOW: continue
    us=fpunits(m,p)[0]
    if not us: continue
    f={}
    for u in us:
        d=desc(r,u); key=(d['off'],d['loc'],d['fmt'],d['w'],d['h'],d['mip'])
        if key not in C: C[key]=content(m,d)
        c=C[key]
        if c is not None and (c[0]==c[1]).all(): f[u]=tuple(int(x) for x in c[0])
    FL[s,p]=f if (s,p) not in FL else {u:v for u,v in FL[s,p].items() if f.get(u)==v}
def body(p):
    a=(m.h[5] if p&3==1 else m.h[4])+(p&~3)
    for k in (0x3000,0x1800,0x800):
        b=m.b(a,k)
        if b: return b
TX={23,24,25,47,49,51,52,53}; sw=lambda x: x>>16|(x&0xffff)<<16
def conv(b,f):
    """-> (program cut at its end, the same with the flat reads as numbers, number of reads replaced)"""
    o=0; P=b''; Q=b''; n=0
    while 1:
        w=[sw(x) for x in struct.unpack_from('>4I',b,o)]; d=w[0]; op=d>>24&63; br=w[2]>>31; k=16 if (any(v&3==2 for v in w[1:]) and not br) or (br and w[1]&3==2) else 0; q=b[o:o+16+k]; P+=q
        if op in TX and not br and (d>>17&15) in f and k==0 and op in (23,24,25,47,49):
            c=f[d>>17&15]; d=d&~(63<<24|15<<17|15<<13)|1<<24; w[0]=d; w[1]=w[1]&~0x3ffff|2|0xe4<<9; w[2]=0xe4<<9; w[3]=0xe4<<9; q=struct.pack('>4I',*[sw(x) for x in w])+struct.pack('>4I',*[sw(struct.unpack('>I',struct.pack('>f',v/255.))[0]) for v in c]); n+=1
        Q+=q; o+=16+k
        if d&1: return P,Q,n
import lib; sys.path[:0]=['@BO3@/build/wf2/fpopt','@BO3@/build/wf2/fx','@BO3@/build/wf2/sim']; import cyc; from fitlib import dec
L=[]; K=[]
for (s,p),f in sorted(FL.items()):
    b=body(p); a,q,n=conv(b,f); K.append((s,p,f,n)); L+= [(a,40),(q,40)]
lib.blob(L,'../flat/in_%s.bin'%REC); print(len(K),'programs'); print(lib.wsl('sh @BO3_WSL@/build/wf2/fx/pd/run.sh short ../flat/in_%s.bin ../flat/out_%s.bin'%(REC,REC)).strip()[-300:])
O=lib.unblob('../flat/out_%s.bin'%REC); T=collections.defaultdict(lambda:[0.]*8)
def num(b): D=[dec(w) for w in cyc.words(b)]; return len([i for i in D if i.op not in ('fenct','fencb','nop')]),cyc.cost(D)
for j,(s,p,f,n) in enumerate(K):
    i0,c0=num(L[2*j][0]); i1,c1=num(O[2*j][0]); i2,c2=num(O[2*j+1][0]); x=PX[s,p]; t=T[s]; t[0]+=x; t[1]+=x*i0; t[2]+=x*i1; t[3]+=x*i2; t[4]+=x*c0; t[5]+=x*c1; t[6]+=x*c2; t[7]+=x*(n>0)
    if x>8000 or n and x>4000: print('step %2d %s px %7d instr %3d -> %3d -> %3d  passes %5.1f -> %5.1f -> %5.1f  flat %s'%(s,HH[p][:8],x,i0,i1,i2,c0,c1,c2,f))
print('step: pixels, share with flat, instructions as drawn / shortened / shortened with flat textures (million), ms by the pass model')
for s in sorted(T): t=T[s]; print('%2d %-22s %8d %4.0f%%  %6.2f %6.2f %6.2f   %6.3f %6.3f %6.3f  gain by flat %.3f ms'%(s,NAMES[s],t[0],100*t[7]/t[0],t[1]/1e6,t[2]/1e6,t[3]/1e6,t[4]/12e6,t[5]/12e6,t[6]/12e6,(t[5]-t[6])/12e6))
