"""pipe2.py rec T [v4]: model of pipe.py for the stream of flat.py: reader (words, jumps, calls, conditions, programs) and worker (largest of corners, triangles, pixels) with W waiting words.
Columns: as it is (with the shorter index lists) / reports in the chip (rep) / rep + lists in one piece (no calls, no jumps between pieces) / + empty words gone / + repeated values gone
v4 = figure surfaces without a visible triangle are not in the stream (order v4)"""
import sys, json, collections, pickle; sys.path.insert(0,'@BO3@/build/wf2/mem')
import flat
from frame import *
rec=sys.argv[1]; T=int(sys.argv[2]); v4='v4' in sys.argv
m=Mem(rec); base,slot=m.h[14],m.h[15]; u=m.u
J=json.load(open('@BO3@/build/wf2/sim/'+{'frame2':'stat.json','frame3':'stat3.json'}[rec])); C={k:i for i,k in enumerate(J['cols'])}; BY={(d[C['step']],d[C['draw']]):d for d in J['draws']}
JUMP,DRAW,WORD,FP,VPW=440,14,.86,60,1.1; CM,CC=204,60
KE={8:(.8,.7),9:(.8,.7),11:(.4,.22),12:(.36,.336),14:(.66,.45),15:(.45,.4),16:(.356,.33),17:(.547,.55),18:(.3755,.4),19:(.4,.4)}
FIG=pickle.load(open('@BO3@/build/wf2/order/new_%s.pkl'%rec,'rb')); 
GONE={k for k,x in FIG.items() if len(x)==0} if v4 else set()
def back(d):
    v=d[C['vp24']]; run=d[C['vprun']]/max(v,1); kv,kt=KE.get(d[C['step']],(1,1)); x=FIG.get((d[C['step']],d[C['draw']]))
    if v4 and x is not None: n=len(x); kv=min(1,.55*3*n/max(v,1)) if v else 1; kt=n/max(d[C['tri']],1)
    tt=max(d[C['tri']]*kt,d[C['drawn']]); g=max(kv*v*max(run*1.15,4)/8, 5*d[C['drawn']]+1.8*(tt-d[C['drawn']]))
    s=d[C['shadedq']]*4; fp=d[C['fpinst']]; st=d[C['step']]; p=max(s*max(fp*.8,1)/24, s/8)
    if st in (8,9,12): p=d[C['raster']]*4/32
    return g,p
L=[]; f=collections.Counter(); st=-1; cur=0; o=flat.Out(); last=None
for li,a,w,V,inc in flat.lists(m):
    if li!=last:
        if li>=0: o.fresh()
        last=li
    if w=='jump': f['jump']+=1; f['jump kept']+=not(li>=0 and V[0]>=0x38000000 and a>=0x38000000); continue
    if w=='call': f['call']+=1; f['call kept']+=li<0; f['one']+=1; continue
    if w in ('ret','nop'): f['zero']+=1; f['zero kept']+=li<0; continue
    me=w&0xfffc; k=len(V); f['words']+=1+k; r=o.cmd(w,V) if li>=0 else [(w,V)]; f['words kept']+=sum(1+len(x) for _,x in r)
    if me==0x1800:
        q=((V[0]&0xffffff)>>4)-base-slot*96
        if 0<=q<96:
            if q%2==0: st=q//2; cur=0
            L.append((st,None,dict(f),0)); f=collections.Counter()
        else: f['report']+=1
    elif me==0x1808 and V[0]==0:
        if (st,cur) not in GONE: L.append((st,cur,dict(f),1)); f=collections.Counter()
        else:
            # the surface leaves the stream: state of the material stays (counted from the kept words of the next one), own words and the call of the matrices go
            for x in ('words','words kept','zero','one','call'): f[x]=0
        cur+=1
    elif me==0x1e98 and V[0]>>24==2: f['condition']+=1
    elif 0xb80<=me<0xc00: f['vpwords']+=k; f['vpwords kept']+=k if r else 0
    elif me==0x8e4: f['fp']+=1
def sim(W,cond,mode,reader=1):
    F=B=0.; tw=0; j=0; R=collections.defaultdict(float); lastb=0.; q=[]
    for s,d,f,isd in L:
        g=f.get
        if mode==0: w=g('words',0)+g('zero',0)+g('one',0); jmp=g('jump',0)+2*g('call',0); vp=g('vpwords',0)
        else:
            jmp=g('jump kept',0)+2*g('call kept',0); w=g('words',0)+(g('zero',0) if mode==1 else g('zero kept',0)); vp=g('vpwords',0)
            if mode==3: w=g('words kept',0)+g('zero kept',0); vp=g('vpwords kept',0)
        tw+=w
        while j<len(q) and q[j][0]<tw-W: F=max(F,q[j][1]); j+=1
        c=g('condition',0); e=BY.get((s,d)) if isd else None; tri=e[C['idx']]//3 if e else 0
        if c and s in (16,17,18,19) and tri<=T: c=0
        F+=(w*WORD+DRAW*isd+FP*g('fp',0)+VPW*vp+cond*c+22*g('report',0)+JUMP*jmp)*reader; bk=0.
        if e:
            a,p=back(e); bk=max(a,p)
            if g('condition',0) and e[C['visible']]==0 and c: bk=0.
            if e[C['skipped']]: bk=0.
        B=max(B,F)+bk; q.append((tw,B)); R[s]+=B-lastb; lastb=B
    return R
M=(('as it is',CM,0),('rep',CC,0),('one piece',CC,1),('no empty words',CC,2),('no repeats',CC,3))
print(rec,'T',T,'v4' if v4 else ''); print('   W   worker alone '+' '.join('%16s'%n for n,_,_ in M))
for W in (64,128,256,512,1024,2048,4096):
    x=[sum(sim(W,c,k).values())/5e5 for _,c,k in M]; print('%5d %12.3f '%(W,sum(sim(W,CM,0,0).values())/5e5)+' %16.3f '%x[0]+' '.join('%16s'%('%+.3f'%(y-x[0])) for y in x[1:]))
W=512; X=[sim(W,c,k) for _,c,k in M]; Y=sim(W,CM,0,0); print('per step, W=512'); print('step worker alone '+' '.join('%16s'%n for n,_,_ in M))
for s in sorted(X[0]):
    if X[0][s]/5e5>.03: print('%4d %12.3f %16.3f '%(s,Y[s]/5e5,X[0][s]/5e5)+' '.join('%16s'%('%+.3f'%((x[s]-X[0][s])/5e5)) for x in X[1:]))
