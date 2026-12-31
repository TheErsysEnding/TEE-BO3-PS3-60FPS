"""t_job.py [fire|r20]: the real writer of step 36: the drawing job r_draw_lit of bo3zmt35s (SPE code, translated) for list 19 (and a made-up list 20 = the same surfaces in the range of the weapon) on the memory of the snapshot, as it is and with my part switched on.
The memory of the second run is the one that my loader (24a86c) and the end of the front end (41f0d8) leave behind, both run in the PPE interpreter."""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post/nd/lit','@BO3@/build/wf2/post/nd']; import ndlib as N; from jr import *; import re
IMG=open(H+'lit35.bin','rb').read(); P4=lambda a,v:(a,P32(v))
def prepare(sn,vp,put,on=True,mode=0):
    """memory pieces changed by the loader and by the end of the front end; put = changed memory before"""
    m=N.machine(sn); m.w32(N.WK,mode)
    for a,b in put: m.write(a,b)
    m.keep()
    if on:
        for f,g in (('.ndz_end',{}),('.ndz_views',{'r20':vp})): r=m.call(N.sym[f],regs=g); assert not r.abi and r.stop=='ret',(f,r,r.abi)
    P=[(a,b) for a,o,b in m.changed() if a<0x40000000]; m.close(); return P
def recs(x):
    """records for the shortener that the job writes: (template, length and registers word, place, mask, constants) in the order of the memory"""
    R=[]; o=[]
    for l in x.txt.split('\n'):
        q=re.match(r'\s+dma (\w+) ls (\w+) ea (\w+) n (\w+)  \((\w+)\)',l)
        if q:
            c,ls,ea,n,pc=(int(v,16) for v in q.groups())
            if c&0x20 and not c&0x40 and pc in (0x215d8,0x21ad0) and x.base<=ea<x.base+4*len(x.mem): o.append((ea,n))
    B=sorted(o); a0=None; J=[]
    for a,n in B:
        if J and J[-1][1]==a: J[-1][1]=a+n
        else: J.append([a,a+n])
    for a,e in J:
        w=[int(v) for v in x.mem[(a-x.base)//4:(e-x.base)//4]]; i=0
        while i<len(w):
            if w[i]>>24!=0xca: break
            n=w[i+1]>>8&0xff; R.append((w[i+2],w[i+1],w[i+3],tuple(w[i+4:i+8]),tuple(w[i+8:i+8+4*n]))); i+=8+4*n
    return R
def force(r):
    """for every draw in the order of the list: (template, constants) that the shortener has in hand there"""
    x,O,(D,E)=r; import bisect; pos={ad:i for i,(ad,w,v) in enumerate(O)}; S=sorted(pos); at={}
    for q in recs(x): j=bisect.bisect_left(S,q[2]); at.setdefault(pos[S[j]],[]).append(q)
    F=[]; cur=None; C={}
    for i,(ad,w,v) in enumerate(O):
        for t,ln,pl,mask,cons in at.get(i,()):
            full=ln&0xff; C={} if full else dict(C); k=0; cur=t; M=int.from_bytes(P32(*mask),'big')
            for b in range(128):
                if M>>127-b&1: C[b]=cons[4*k:4*k+4]; k+=1
            assert 4*k==len(cons) or full,(k,len(cons),hex(ln))
        if type(w) is int and w&0xfffc==0x1808 and v==(0,): F.append((cur,C))
    return F
def go(m,fd,put,kind=19): x=run(m,'l35',IMG,kind,fd,put=put,log=True,dump=0x90000); O=follow(x); return x,O,draws(O)
def gun(m,view):
    """list 20 = list 19 with bit 16 of every key set (keys written into the free place behind the lists of the picture)"""
    T=m.u(view+1904); q,n=m.u(T+48*19),m.u(T+48*19+4); K=[int(v) for v in m.arr(q,2*n)]; b=P32(*[v|(0x10000 if i&1 else 0) for i,v in enumerate(K)]); z=m.u(0x195b7f0+6248)+0xda2d0+1872*m.u(view+388)+128; return [(q,b),(T+48*20,m.arr(T+48*19,12).tobytes()),(z+48*20+12,m.arr(z+48*19+12,9).tobytes())]
if __name__=='__main__':
    for sn in (A or ['fire','r20']):
        m=Mem(sn); fd=m.u(0x195b7f0+6248); view=m.u(fd+0xda2cc); base=[(N.AT,N.code)]
        for kind,pre in ((19,[]),(20,gun(m,view))):
            a=go(m,fd,base+pre,kind); P=prepare(sn,view,pre); b=go(m,fd,base+pre+P,kind); D0,D1=a[2][0],b[2][0]; K=collections.Counter(); bad=0; rng=collections.Counter()
            for p,q in zip(D0,D1):
                bad+=p[2]!=q[2] or p[1]!=q[1] or p[3]!=q[3]; rng[tuple('%g'%F32(p[0][r]) for r in (0x394,0x398))]+=1
                for r in set(p[0])|set(q[0]):
                    if p[0].get(r)!=q[0].get(r): K['%x: %x -> %x'%(r,p[0].get(r,-1),q[0].get(r,-1))]+=1
            same=lambda O:[(w,v) for ad,w,v in O if not (type(w) is int and w&0xfffc in (0x1a20,0x1844))]; q=lambda O:[(w if type(w) is str else w&0xffffffff,v) for w,v in same(O)]
            print(sn,'list %d: draws %d %d | depth range of the draws %s | triangles, constants, vertex program different: %d | registers %s'%(kind,len(D0),len(D1),dict(rng),bad,dict(K)))
            print('   commands apart from texture 1: %d %d %s | SPE %.3f %.3f ms, transfers %d %d'%(len(a[1]),len(b[1]),'the same' if q(a[1])==q(b[1]) else 'DIFFERENT',a[0].cyc/3.192e6,b[0].cyc/3.192e6,a[0].dma,b[0].dma))
            it={int.from_bytes(N.code[N.ITEMS-N.AT+16*k+4:N.ITEMS-N.AT+16*k+8],'big'):N.ROLE[k] for k in range(8)}; F0,F1=force(a),force(b); W=collections.Counter(); bad=0; T0=collections.Counter()
            for (t0,c0),(t1,c1) in zip(F0,F1):
                if t1 in it: W[tuple('%g'%F32(v) for v in c1[0][1:4])]+=1; T0[(m.cs(m.u(m.inv(t0))+19,8) if hasattr(m,'inv') else '%x'%t0,it[t1])]+=1; bad+=c0.get(0,(0,))[0]!=c1[0][0] or {k:v for k,v in c0.items() if k}!={k:v for k,v in c1.items() if k}
                else: bad+=(t0,c0)!=(t1,c1)
            print('   records %d %d | draws with our programs %d of %d: marks y z w %s | draws with other numbers than before (apart from the marks): %d | programs %s'%(len(recs(a[0])),len(recs(b[0])),sum(t in it for t,c in F1),len(F1),dict(W),bad,sorted(T0)))
