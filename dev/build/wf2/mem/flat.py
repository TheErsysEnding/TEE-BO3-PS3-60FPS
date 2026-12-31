"""flat.py rec: what is left of the command stream when every list of the jobs is written in ONE piece: blocks that are called stand in the stream itself, no jumps between the pieces of a list,
no empty words, and no command that writes a value which is there already (known since the beginning of the same list).  Counts words per step and proves that at every draw / clear / report the
whole state (registers, constants, vertex program) is the same as in the original stream"""
import sys, collections, pickle; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
# commands with an effect of their own: never left out
ACT={0x100,0x110,0x1800,0x17c8,0x17cc,0x1e98,0x1808,0x1814,0x1824,0x1d94,0x1fd8,0x1710,0x1714,0x8e4,0x1a8,0x1a4,0x181c,0x1820,0x60,0x64,0x68,0x6c,0x1d6c,0x1d70,0x1d74,0x40,0x44,0x48,0x50}
def lists(m):
    """pieces of the whole picture in the order of the chip: ('ppe' or list number, [(address, words)]...) as one linear sequence of commands: yields (list, a, header, data, kind of place)"""
    H=starts(m); a=H[0]; ret=None; u=m.u; cur=-1; n=0; inlist=False
    while n<4000000:
        n+=1; w=u(a)
        if w is None: return
        if w&0xe0000003==0x20000000 or w&3==1:
            t=m.base+(w&0x1ffffffc if w&3==0 else w&0xfffffffc)
            if t==a: return
            if t>=0x38000000 and not inlist: inlist=True; cur+=1
            elif t<0x38000000 and inlist: inlist=False
            yield (cur if inlist else -1),a,'jump',(t,),ret is not None
            a=t; continue
        if w&3==2: yield (cur if inlist else -1),a,'call',(m.base+(w&0x1ffffffc),),False; ret=a+4; a=m.base+(w&0x1ffffffc); continue
        if w==0x20000: yield (cur if inlist else -1),a,'ret',(),True; a=ret; ret=None; continue
        k=w>>18&0x7ff
        if not k: yield (cur if inlist else -1),a,'nop',(),ret is not None; a+=4; continue
        b=m.b(a+4,4*k); V=struct.unpack('>%dI'%k,b) if b else (0,)*k
        yield (cur if inlist else -1),a,w,V,ret is not None; a+=4+4*k
class Out:
    """writes a list again; keep=set of registers that must always be written"""
    def __init__(s,drop=True): s.R={}; s.C={}; s.P={}; s.drop=drop; s.cs=None; s.ps=None; s.fresh()
    def fresh(s): s.R.clear(); s.C.clear(); s.P.clear(); s.pend=None
    def cmd(s,w,V):
        """returns the list of commands (w, V) that are left"""
        me=w&0xfffc; ni=w>>30&1; k=len(V)
        if not s.drop: return [(w,V)]
        if me==0x1efc and not ni:                                   # constants: place, then groups of 4
            i=V[0]; g=[V[1+4*j:5+4*j] for j in range((k-1)//4)]; 
            if (k-1)&3 or not g: 
                for j,v in enumerate(V[1:]): s.C.pop(i+j//4,None)
                return [(w,V)]
            same=[s.C.get(i+j)==x for j,x in enumerate(g)]; lo=0; hi=len(g)
            for j,x in enumerate(g): s.C[i+j]=x
            while lo<hi and same[lo]: lo+=1
            while hi>lo and same[hi-1]: hi-=1
            if lo==hi: return []
            D=(i+lo,)+sum(g[lo:hi],()); return [((len(D)<<18)|0x1efc,D)]
        if me==0x1e9c:                                              # place of the vertex program (and start)
            s.pend=V[0]; r=[]
            if k==2:
                if s.R.get(0x1ea0)!=V[1]: s.R[0x1ea0]=V[1]; r=[(0x41ea0,(V[1],))]
            return r
        if 0xb80<=me<0xc00:
            p=s.pend; g=[V[4*j:4*j+4] for j in range(k//4)]
            if p is None or k&3 or me!=0xb80: raise Exception('program words %x %d'%(me,k))
            same=all(s.P.get(p+j)==x for j,x in enumerate(g))
            for j,x in enumerate(g): s.P[p+j]=x
            s.pend=p+len(g)
            if same: s.open=None; return []
            r=[] if s.R.get('at')==p else [(0x41e9c,(p,))]
            s.R['at']=p+len(g); return r+[(w,V)]
        if ni or me>=0x2000 or any((me+4*j) in ACT for j in range(k)): 
            for j in range(k): s.R[me if ni else me+4*j]=V[j]
            return [(w,V)]
        same=[s.R.get(me+4*j)==v for j,v in enumerate(V)]; lo=0; hi=k
        for j,v in enumerate(V): s.R[me+4*j]=v
        while lo<hi and same[lo]: lo+=1
        while hi>lo and same[hi-1]: hi-=1
        if lo==hi: return []
        return [((hi-lo)<<18|(me+4*lo),tuple(V[lo:hi]))]
if __name__=='__main__':
    rec=sys.argv[1]; m=Mem(rec); base,slot=m.h[14],m.h[15]; st=-1; last=None
    N=collections.defaultdict(collections.Counter); o=Out(); left=collections.Counter(); gone=collections.Counter(); allw=collections.Counter()
    # state of both streams for the proof
    Q=16384; A=np.zeros(Q+512*4+512*4,np.uint32); B=A.copy(); pa=[0,0]; bad=0; checks=0
    def run(S,p,w,V):
        me=w&0xfffc; ni=w>>30&1
        if me==0x1efc and not ni:
            i=V[0]; S[Q+4*i:Q+4*i+len(V)-1]=V[1:]; return
        if me==0x1e9c:
            pa[p]=V[0]; 
            if len(V)>1: S[0x1ea0>>2]=V[1]
            return
        if 0xb80<=me<0xc00: S[Q+2048+4*pa[p]:Q+2048+4*pa[p]+len(V)]=V; pa[p]+=len(V)//4; return
        if ni: S[me>>2]=V[-1]
        else: S[me>>2:(me>>2)+len(V)]=V
    for li,a,w,V,incall in lists(m):
        if li!=last: 
            if li>=0: o.fresh()
            last=li
        c=N[st]
        if w=='jump': c['jumps']+=1; c['jumps in lists']+=li>=0; continue
        if w=='call': c['calls']+=1; c['calls in lists']+=li>=0; continue
        if w=='ret': c['words']+=1; continue
        if w=='nop': c['words']+=1; c['empty words']+=1; continue
        me=w&0xfffc; k=len(V); c['words']+=1+k; allw[me]+=1+k; c['commands']+=1
        if me==0x1800:
            q=((V[0]&0xffffff)>>4)-base-slot*96
            if 0<=q<96 and q%2==0: st=q//2
        if li>=0:
            r=o.cmd(w,V); n=sum(1+len(x) for _,x in r); c['words left']+=n; c['commands left']+=len(r); c['words of blocks left' if incall else 'words outside left']+=n; left[me]+=n
        else: r=[(w,V)]; c['words of the main list']+=1+k
        run(A,0,w,V)
        for x,y in r: run(B,1,x,y)
        if me in (0x1808,0x1d94,0x1800,0x1e98,0x17c8):
            checks+=1
            if not np.array_equal(A,B):
                bad+=1
                if bad<5: print('DIFFERENT at',hex(a),[hex(4*int(x)) for x in np.nonzero(A!=B)[0][:8]])
    print(rec,'state compared at',checks,'places, different at',bad)
    K=['words','empty words','commands','jumps','calls','words left','commands left','words of blocks left','words outside left','words of the main list']; print('step '+' '.join('%22s'%x for x in K)); T=collections.Counter()
    for s in sorted(N):
        print('%4d '%s+' '.join('%22d'%N[s][x] for x in K)); T.update(N[s])
    print(' sum '+' '.join('%22d'%T[x] for x in K))
    print('commands with the most words that stay:',[('%x'%x,n,allw[x]) for x,n in left.most_common(30)])
