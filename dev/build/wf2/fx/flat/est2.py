"""est2.py frame2 [min pixels]: like est.py, but split by the kind of picture (colour classes): what would it bring to treat textures of ONE COLOUR as known numbers in the pixel programs?  Every read of such a texture becomes MOV {number}, then the shortener of version 19 folds it.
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
CL={'normal':lambda c: abs(c[0]-128)<4 and abs(c[1]-128)<4 and c[2]>200 or abs(c[1]-128)<4 and abs(c[3]-128)<4 and c[0]!=c[1], 'white':lambda c: c[0]>250 and c[1]>250 and c[2]>250, 'rest':lambda c: 1}
def cls(c):
    for k in CL:
        if CL[k](c): return k
L=[]; K=[]; COL=collections.Counter()
for (s,p),f in sorted(FL.items()):
    b=body(p); a,q,n=conv(b,f); V=[]
    for u,c in f.items(): COL[u,c]+=PX[s,p]
    for u in sorted(f): V.append((u,f[u])); 
    K.append((s,p,f,n,V)); L+=[(a,40),(q,40)]+[(conv(b,{u:c})[1],40) for u,c in V]
lib.blob(L,'../flat/in2_%s.bin'%REC); print(len(L),'programs'); print(lib.wsl('sh @BO3_WSL@/build/wf2/fx/pd/run.sh short ../flat/in2_%s.bin ../flat/out2_%s.bin'%(REC,REC)).strip()[-200:])
O=lib.unblob('../flat/out2_%s.bin'%REC)
def num(b): D=[dec(w) for w in cyc.words(b)]; return len([i for i in D if i.op not in ('fenct','fencb','nop')]),cyc.cost(D)
T=collections.defaultdict(collections.Counter); PXU=collections.Counter(); j=0
for (s,p,f,n,V) in K:
    x=PX[s,p]; i1,c1=num(O[j][0]); i2,c2=num(O[j+1][0]); T[s]['all']+=x*(c1-c2); T[s]['instr all']+=x*(i1-i2); j+=2; R=[]
    for u,c in V:
        i,q=num(O[j][0]); j+=1; k='u%d %s'%(u,'%02x%02x%02x%02x'%c); T[s][k]+=x*(c1-q); T['sum'][k]+=x*(c1-q); T['instr'][k]+=x*(i1-i); PXU[k]+=x; R.append('%s: -%d instr -%.1f passes'%(k,i1-i,c1-q))
    if x>15000: print('step %2d %s px %7d: together -%d instr -%.1f passes; alone %s'%(s,HH[p][:8],x,i1-i2,c1-c2,'; '.join(R)))
for s in T:
    print(s,'; '.join('%s %.3f'%(k,v/12e6 if s!='instr' and not k.startswith('instr') else v/1e6) for k,v in T[s].most_common(14)))
print('pixels',[(k,v) for k,v in PXU.most_common(20)])
