"""mkz.py (mk.py of dz with the depth buffer in unit 1 of the new program; gen may be dz4gen:flr; option w2 = marks "not in the range of the weapon")
mk.py gen out [options]: cases for c/eq.c: every real material number set (and made-up ones) x engine numbers x marks; gen = module with text(name) -> new program text (fxgen of the author or own)
options: real | wild | all, n=<batches of 64 pixels>, near=<world near plane>, flags=<extra flags>, noshort"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post/dz']
from lib import *; import lib; import importlib, random, json
A=sys.argv[1:]; gen=importlib.import_module(A[0].split(':')[0]);
if ':' in A[0]: gen.KIND[0]=A[0].split(':')[1]
HZ='@BO3@/build/wf2/post/nd/'; out=A[1]; opt=dict(a.split('=') if '=' in a else (a,'1') for a in A[2:]); NB=int(opt.get('n','64')); near=float(opt.get('near','4')); extra=int(opt.get('flags','0'),0); T=templates(); rng=random.Random(int(opt.get('seed','1')))
ENG=[((.107747,0,9.28104,9.28104),1,(.486666,.681025,.805775)),((.107747,0,9.28104,9.28104),1,(0,0,0)),((.02,0,50,50),1,(30,28,22)),((.5,0,2,2),1,(.05,.04,.09)),((1.7,0,.588,.588),2,(.3,.3,.3)),((.004,0,250,250),1,(180,170,150)),((3,0,.3333,.3333),.25,(.01,.02,.005))]
WILD=[(d,k,l,f) for d in ((0,0,0,0),(1,0,0,0),(.35,0,0,0),(-.5,0,0,0)) for k in ((0,)*4,(1,0,0,0),(37,0,0,0),(1000,0,0,0)) for l in ((0,1,0,1),(0,1,.333333,.333333),(.141991,.83077,.313726,.647059),(.2,.2,0,1),(0,1,1,0),(.9,.3,.1,.8),(0,.5,0,3),(0,1,0,0),(0,1,.00001,.00001),(0,1,.5,.500001),(0,1,-.2,1.1),(.3,1,1,1)) for f in ((0,)*4,(1,0,0,0))]
M=[]
if 'real' in opt or 'all' in opt: M+=[k for k in mats()]
if 'wild' in opt or 'all' in opt: M+=[(t,d,k,l,f) for t in ROLE for d,k,l,f in WILD if ('l' in ROLE[t] or l==(0,1,0,1)) and ('k' in ROLE[t] or k==(0,)*4) and ('f' in ROLE[t] or not f[0])]
P={t:gen.assemble(t) if hasattr(gen,'assemble') else G0.asm(gen.text(t)) for t in ROLE}; C=[]; N=[]
for (t,d,k,l,f) in M:
    for ie,(e,s,ti) in enumerate(ENG if 'eng' in opt else ENG[:1] if len(M)>800 else [ENG[0],rng.choice(ENG[1:])]):
        for w in ((0,1) if 'k' in ROLE[t] else (1,)):
            for one in (0,1):
                n=(near*63/64,.1/64); v0=nums(t,d,k,l,f,e,s,ti,n); v1=nums(t,(d[0],float(w),float(one),float((-1 if 'hard' in opt else 1)*(getattr(gen,'W',0) and BL[t]<2 and 'w0' not in opt)*(2 if 'w2' in opt else 1))),k,l,f,e,s,ti,n); q=T[t]; p,c=P[t]
                o=fill(q.prog,q.con,v0); C.append((t,d,k,l,f,ie,w,one,o,q.head[1]&0xc0,n)); N.append((fill(p,[(i,0,x) for i,x in c.items()],v1),getattr(gen,'REGS',{}).get(t,8)))
blob(N,'../nd/x/n0.blob'); t=wsl('sh @BO3_WSL@/build/wf2/post/dz/run.sh short ../nd/x/n0.blob ../nd/x/n1.blob'); S=unblob('../nd/x/n1.blob'); print(t.strip()[-300:]); L=[]
with open(HZ+'x/cases.bin','wb') as fo:
    for i,(c,(p,r)) in enumerate(zip(C,S if 'noshort' not in opt else N)):
        t_,d,k,l,f,ie,w,one,o,ctl,n=c; fl=BL[t_]|(4 if w else 0)|(8 if one else 0)|extra|(2048 if 'w2' in opt else 0)|(1024 if 'hard' in opt and BL[t_]<2 else 0); fo.write(struct.pack('<8I4f',i,fl,ctl,0,len(o),len(p),NB,i+1,n[0],n[1],1/max(ENG[ie][0][0],1e-3),0)+o+p); L.append((c[:8],len(o)//16,len(p)//16,r))
print(len(L),'cases'); V=opt.get('v','3')
r=wsl('V=%s sh @BO3_WSL@/build/wf2/post/nd/runz.sh x/cases.bin %d'%(V,len(L))); open(HZ+out,'w',newline='\n').write(r)
W=collections.defaultdict(lambda:[0]*9); bad=[]; last=None
for z in r.split('\n'):
    if z.startswith('#'): bad.append((last,z)); continue
    q=z.split()
    if len(q)<13: continue
    i=int(q[0]); c=L[i][0]; last=(int(q[3]),c,q[2:]); w=W[c[0]]; w[0]+=int(q[2]); w[1]=max(w[1],int(q[3]));
    for j in range(5): w[2+j]+=int(q[4+j])
    w[7]+=int(q[10]); w[8]+=int(q[11])
for t,w in W.items(): print(t,'blend',BL[t],'pixels',w[0],'largest',w[1],'by 1..4, more',w[2:7],'NaN old/new',w[7:])
bad.sort(key=lambda x:-x[0][0])
for (m,c,q),z in bad[:int(opt.get('show','12'))]: print(m,c,q[2:9]); print('   ',z[:900])
