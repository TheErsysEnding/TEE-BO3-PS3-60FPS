"""t3.py snap [cur] st=2,13 n=trials seed=s [v=4] [lit=file.bin]: any mixture of finished / nothing left / not yet known words in the table (also for surfaces that are visible), the drawing jobs one after the other WITHOUT loading the program again;
the chip model compares every remaining draw with the original program, python checks which surfaces are left out and which list every draw got"""
import sys; from h4 import *
A=sys.argv[1:]; opt=dict(a.split('=') for a in A if '=' in a); name=A[0]; sc=Scene(name,'cur' in A); m=sc.m; fd,pool,pic=sc.fd,sc.pool,sc.pic; V=opt.get('v','4'); STS=[int(x) for x in opt.get('st','2,13').split(',')]; N=int(opt.get('n','20')); rng=random.Random(int(opt.get('seed','1'))); LT='lit'+V; cu=AD['cull'+V]
def prepare():
    """the finished table and the lists of this picture (bone program of version V, all figures noted)"""
    q=Script(); q.seed(1,0); q.img('skin'+V); q.M(cu,open(H+'bin/cull%s.bin'%V,'rb').read()); sc.notes(q); sc.limits(q); q.A(1); sc.bone(q,'skin'+V,command(cu,0,16,1,cu,(0,0,0),mark=MARK)); q.run(0); q.D(pool+HEAD,0x100); q.D(pool+TABLE,0x8000); q.D(fd+0xda200,128); q.D(pool+sc.used,0x60000); O,t,rc=go(q,sc.regs,'t3p'+name); return O
hd,tb,cnt,mem=prepare(); tab=np.frombuffer(tb,'>u4').astype(np.int64); used2=struct.unpack_from('>I',cnt,0x68)[0]; M4=np.frombuffer(mem,'>u4').astype(np.int64); base=pool+sc.used
def block(w):
    """list address, type, ranges of the ready commands behind the word w (None = nothing left); triangles 0 = whole list"""
    if w&15==12: return None
    a=((w&0x1ffffffc)+0x30000000-(16 if V=='4' else 8 if V in('5','tall') else 0)-base)//4
    if V=='4': assert M4[a]==0 and M4[a+2]==0 and M4[a+3]==5; n=int(M4[a+1]); a+=4
    elif V in('5','tall'): assert w&15==8 and M4[a+1]==0; n=int(M4[a]); a+=2
    else: n=-1
    assert M4[a]==0x41714 and M4[a+2]==0x8181c and M4[a+5]==0x41808 and M4[a+6]==5,[hex(int(x)) for x in M4[a:a+8]]; k=int(M4[a+7]); c=k>>18&0x7ff; assert k==0x40001824|c<<18; r=tuple(int(x) for x in M4[a+8:a+8+c]); assert M4[a+8+c]==0x41808 and M4[a+9+c]==0 and M4[a+10+c]==0x20000; return int(M4[a+3]),int(M4[a+4]),r,n
slots=sorted({e[0]>>5 for e in sc.E}); assert len(slots)==len(sc.E); none=[s for s in slots if tab[s]&15==12]; print(name,'surfaces',len(slots),'nothing left',len(none),'words not finished',sum(tab[s]==0x20000 for s in slots))
NONE=0x20000000|(pool+(TABLE+0x7ffc if V in('5','tall') else NONEP)-0x30000000); pats=[]
def pattern(k):
    """what the drawing job sees: slot -> 'f' finished word, 'n' nothing left, 'l' not yet; and what stands there later"""
    if k==0: return {s:'f' for s in slots}
    if k==1: return {s:'n' for s in slots}
    if k==2: return {s:'l' for s in slots}
    if k==3: return {s:'L' for s in slots}                                      # late and then nothing left
    c=rng.random(); d=c+(1-c)*rng.random(); e=d+(1-d)*rng.random()
    if k%3==0: return {s:(lambda x:'n' if x<c else 'l' if x<d else 'L' if x<e else 'f')(rng.random()) for s in slots}
    z=rng.randrange(1,12); o={}; cur='f'                                        # runs of neighbours
    for i,s in enumerate(slots):
        if i%z==0: cur=rng.choice('fnlLnn')
        o[s]=cur
    return o
q=Script(); q.seed(int(opt.get('seed','1')),0); q.img('lit0',points=PT); q.img(LT,open(opt['lit'],'rb').read() if 'lit' in opt else None,points=PT)
for st in STS: q.fresh(); q.A(0); sc.lit(q,'lit0',st); q.run(0); q.keep(STS.index(st)); q.chip(STS.index(st),sc.stream(st))
T=[]
for k in range(N):
    P=pattern(k); o=STS if k%2 else STS[::-1]
    q.fresh(); q.M(pool+HEAD,hd); q.M(pool+HEAD+0x80,sc.cam); q.M(base,mem); q.M(fd+0xda200,cnt); sc.limits(q); t=tab.copy()
    for s in slots: t[s]={'f':int(tab[s]),'n':NONE,'l':0x20000,'L':0x20000}[P[s]]
    q.M(pool+TABLE,t.astype('>u4').tobytes())
    for st in o: q.A(0); sc.lit(q,LT,st); q.run(0); q.keep(4+STS.index(st))
    late=[s for s in slots if P[s] in 'lL']
    q.off(); u=t.copy()
    for s in late: u[s]=int(tab[s]) if P[s]=='l' else NONE
    q.M(pool+TABLE,u.astype('>u4').tobytes())
    for st in STS: i=STS.index(st); q.chip(4+i,sc.stream(st)); q.compare(i,4+i); q.op('e',4+i); q.op('c')
    T.append(P)
q.info(); O,txt,rc=go(q,sc.regs,'t3'+name+opt.get('seed','1'),dict(SECS=400),ok=(0,4)); L=[l for l in txt.split('\n') if l.strip()]; bad=[l for l in L if 'WRONG' in l or 'DIFF' in l]; print('\n'.join(bad[:12])); print('trials',len(T),'good comparisons',sum(l.startswith('good') for l in L),'of',N*len(STS),'result',rc); print('at the end of the lists different registers:',collections.Counter(l.split()[5] for l in L if 'at the end: register' in l).most_common(12))
R=[O[i] for i in range(len(STS))]; O=O[len(STS):]; tot=collections.Counter(); two=set(); err=0
for k,P in enumerate(T):
    if len(O)<2*len(STS): break
    for i,st in enumerate(STS):
        (Lb,*_),MM=O[0],O[1]; O=O[2:]; La=R[i][0]
        for fig,key,j,ia in MM:
            if fig<0: continue
            s=int(key)>>3; a=La[ia]; mode=P.get(s); tot['figure draws']+=1
            if mode is None: tot['surface outside of my list']+=1; ok=j>=0 and Lb[j][1:3]==a[1:3] and Lb[j][5]==a[5]
            else:
                w={'f':int(tab[s]),'l':int(tab[s]),'n':NONE,'L':NONE}[mode]; b=block(w)
                if j<0: ok=b is None; tot['left out '+mode]+=1
                else:
                    x=Lb[j]; whole=x[1:3]==a[1:3] and x[5]==a[5]
                    if b is None: ok=whole; two.add((i,s)); tot['two-sided: whole although nothing left']+=1
                    elif whole and (b[0],b[1])!=(a[1],a[2]): ok=True; two.add((i,s)); tot['two-sided: whole']+=1
                    else: ok=(x[1],x[2])==(b[0],b[1]); cov=sum((v>>24)+1 for v in x[5]); f=0; ok&=x[5]==b[2] or b[3]!=0
                    if b is not None and not whole:
                        f=0
                        for v in x[5]: ok&=(v&0xffffff)==f; f+=(v>>24)+1
                        ok&=(b[3]<=0 or f==3*b[3]) and f==sum((v>>24)+1 for v in b[2]); tot['short '+mode]+=1
            if not ok: err+=1; print('WRONG LIST trial',k,'step',st,'draw',ia,j,'slot',s,mode,a[1:3],Lb[j][1:3] if j>=0 else None,b) if err<10 else None
two2={(i,s) for i,s in two}; print(dict(tot),'surfaces that show their back sides:',len(two2),'errors',err)
sys.exit(1 if rc or err or bad else 0)
