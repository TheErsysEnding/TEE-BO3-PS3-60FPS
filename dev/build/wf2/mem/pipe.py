"""pipe.py rec: model of the chip as two stations with a queue between them: the reader (words, jumps, conditions, programs; prices of cmdbench) and the worker (largest of
corners, triangles, pixels of every draw; numbers of sim's calculating copy).  The reader runs ahead as long as fewer than W words are waiting.
Shows per step: worker alone, reader alone, both; and what is won when the conditions are read from the chip's memory, when calls cost nothing, when there are no jumps at all"""
import sys, json, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; T=int(sys.argv[2]) if len(sys.argv)>2 else 0
m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; u=m.u; a=H[0]; ret=[]; n=0; st=-1; no=0
J=json.load(open('@BO3@/build/wf2/sim/'+{'frame2':'stat.json','frame3':'stat3.json'}[rec])); C={k:i for i,k in enumerate(J['cols'])}; BY={(d[C['step']],d[C['draw']]):d for d in J['draws']}
JUMP,DRAW,WORD,FP,VPW=440,14,.86,60,1.1; CM,CC=204,60
KE={8:(.8,.7),9:(.8,.7),11:(.4,.22),12:(.36,.336),14:(.66,.45),15:(.45,.4),16:(.356,.33),17:(.547,.55),18:(.3755,.4),19:(.4,.4)} if 'lists' in sys.argv else {}   # corners, triangles left by the own index lists of models / order / shadow
def back(d):
    v=d[C['vp24']]; run=d[C['vprun']]/max(v,1); kv,kt=KE.get(d[C['step']],(1,1)); tt=max(d[C['tri']]*kt,d[C['drawn']]); g=max(kv*v*max(run*1.15,4)/8, 5*d[C['drawn']]+1.8*(tt-d[C['drawn']]))
    s=d[C['shadedq']]*4; fp=d[C['fpinst']]; st=d[C['step']]
    p=max(s*max(fp*.8,1)/24, d[C['raster']]*4/64/4 if 0 else 0, s/8)
    if st in (8,9,12): p=max(d[C['raster']]*4/32 if 'raster' in C else 0,0)
    return g,p
def bone(q):
    # nothing but constants up to the return
    while True:
        w=u(q)
        if w==0x20000: return True
        if w is None or (w&0xfffc)!=0x1efc and w: return False
        q+=4+4*(w>>18&0x7ff)
def kind(q):
    # bones: only constants; small: at most 60 words and no vertex program; else 'call'
    if st==15 and bone(q): return 'bones'
    n=0; vp=False
    while True:
        w=u(q)
        if w==0x20000 or w is None: break
        k=w>>18&0x7ff; me=w&0xfffc; vp|=0xb80<=me<0xc00; n+=1+k; q+=4+4*k
    return 'call' if vp or n>60 else 'small'
L=[]; f=collections.Counter(); cur=0
while n<4000000:
    n+=1; w=u(a)
    if w is None: break
    if w&0xe0000003==0x20000000 or w&3==1:
        t=m.base+(w&0x1ffffffc if w&3==0 else w&0xfffffffc)
        if t==a: break
        f['jump']+=1; a=t; continue
    if w&3==2: q0=m.base+(w&0x1ffffffc); f[kind(q0)]+=1; ret.append(a+4); a=m.base+(w&0x1ffffffc); continue
    if w==0x20000: f['ret']+=1; a=ret.pop(); continue
    k=w>>18&0x7ff; me=w&0xfffc; f['words']+=1+k
    if not k: a+=4; continue
    if me==0x1800:
        v=u(a+4); q=((v&0xffffff)>>4)-base-slot*96
        if 0<=q<96:
            if q%2==0: st=q//2; cur=0
            L.append((st,None,dict(f),0)); f=collections.Counter()
        else: f['report']+=1
    elif me==0x1808 and u(a+4)==0:
        L.append((st,cur,dict(f),1)); f=collections.Counter(); cur+=1
    elif me==0x1e98 and u(a+4)>>24==2: f['condition']+=1
    elif 0xb80<=me<0xc00: f['vpwords']+=k
    elif me==0x8e4: f['fp']+=1
    a+=4+4*k
miss=sum((s,d) not in BY for s,d,_,q in L if q and 8<=s<=36); print(len(L),'pieces, draws without numbers',miss)
def sim(cond=CM,call=2*JUMP,jump=JUMP,W=512,reader=1,worker=1,bones=2*JUMP,small=2*JUMP):
    F=B=0.; done=[]; words=[]; tw=0; j=0; R=collections.defaultdict(float); last=0.; q=[]
    for s,d,f,isd in L:
        w=f.get('words',0); tw+=w
        while j<len(q) and q[j][0]<tw-W: F=max(F,q[j][1]); j+=1
        c=f.get('condition',0); e=BY.get((s,d)) if isd else None
        tri=e[C['idx']]//3 if e else 0
        if c and s in (16,17,18,19) and tri<=T: c=0
        fr=(w*WORD+DRAW*isd+FP*f.get('fp',0)+VPW*f.get('vpwords',0)+cond*c+22*f.get('report',0)+jump*f.get('jump',0)+call*f.get('call',0)+bones*f.get('bones',0)+small*f.get('small',0))*reader
        F+=fr; bk=0.
        if e:
            g,p=back(e); bk=max(g,p)
            if f.get('condition',0) and e[C['visible']]==0 and c: bk=0.
            if e[C['skipped']]: bk=0.
        B=max(B,F)+bk*worker; q.append((tw,B)); R[s]+=B-last; last=B
    return R
if 'calls' in sys.argv:
    print('bones',sum(f.get('bones',0) for _,_,f,_ in L),'blocks with a vertex program',sum(f.get('call',0) for _,_,f,_ in L),'small blocks',sum(f.get('small',0) for _,_,f,_ in L),'jumps',sum(f.get('jump',0) for _,_,f,_ in L))
    print('   W     now   chip conditions   material blocks inline   small blocks inline   bones inline   all blocks   all with chip conditions   no jumps either')
    for W in (64,128,256,512,1024,2048,4096):
        t=lambda **k: sum(sim(W=W,**k).values())/5e5
        a=t(); print('%5d %7.3f '%(W,a)+' '.join('%+8.3f'%(t(**k)-a) for k in (dict(cond=CC),dict(call=0),dict(small=0),dict(bones=0),dict(call=0,bones=0,small=0),dict(cond=CC,call=0,bones=0,small=0),dict(cond=CC,call=0,bones=0,small=0,jump=0))))
    sys.exit()
V=[('worker alone',dict(reader=0)),('reader alone',dict(worker=0)),('both W=128',dict(W=128)),('both W=512',dict()),('both W=1024',dict(W=1024)),('chip cond',dict(cond=CC)),('no calls',dict(call=0,bones=0,small=0)),('chip, no calls',dict(cond=CC,call=0,bones=0,small=0)),('chip, no jumps',dict(cond=CC,call=0,bones=0,small=0,jump=0))]
X=[sim(**k) for _,k in V]; print('step '+' '.join('%14s'%n for n,_ in V))
for s in sorted(X[0]):
    if max(x[s] for x in X)/5e5>.03: print('%4d '%s+' '.join('%14.3f'%(x[s]/5e5) for x in X))
print(' sum '+' '.join('%14.3f'%(sum(x.values())/5e5) for x in X))
