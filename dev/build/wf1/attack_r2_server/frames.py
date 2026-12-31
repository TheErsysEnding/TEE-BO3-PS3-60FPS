"""frames.py (after r2_server/cmpsv.py, with my files): parts [snap ..] [cost]: whole server frames and user commands with shots, zm_t35s.elf against zm_t35s.elf + my parts (comma separated names of PARTS): all memory after every step, then the cost model
Work memory of the parts is left out. Nothing talks to the console."""
import sys; sys.path[:0]=['@BO3@/build/wf1/attack_r2_server','@BO3@/build/wf1/r2_server']; import mk, sv, collections, struct, time
def fromfile(p,places,at,**d):
    A=sys.argv; sys.argv=['x',mk.D+'t/x']; import partlive as PL; sys.argv=A; PL.O=mk.D+'t/'; b,y=PL.build('t_fr',[p],d,at); return [(at,b)]+[(a,struct.pack('>I',mk.word(a,w,y))) for a,w in places],y,len(b)
W0=0x2c9eb00
PARTS={'ik':lambda at:fromfile(mk.D+'final/ik.S',[(0x68c7cc,'b ik_ask')],at),'pose2':lambda at:fromfile(mk.D+'final/pose2.S',[(int(a,16),w) for a,w in mk.LIVE['pose2']],at,WORK=W0),
 'author':lambda at:fromfile('@BO3@/build/wf1/r2_server/final/pose2.S',[(int(a,16),w) for a,w in mk.LIVE['pose2']],at,WORK=W0)}
IGN=[(0x2c96700,0x2c98780),(0x2c9eb00,0x2ca0c80)]; MS=3192e3
def extra(names):
    at=0xd3ed00; X=[]; S={}
    for n in names:
        p,y,size=PARTS[n](at); X+=p; S.update({'%s:%s'%(n,k.lstrip('.')):v for k,v in y.items() if at<=v<at+size and not k.startswith(('.L','L'))}); at+=size+127&~127
    return X,S
def steps(m,snap,fr=2,who='server'):
    """generator: names of the steps done"""
    if who=='main': r=m.call(0x1e4de4,limit=10**8,check=False); yield 'main picture',r; return
    lt=m.r32(0x1744a00+2412); g=m.r32(0x17bb2e8+468); cl=m.r32((585<<16)+5504+124); T=lt-30; m.w32(g+4,T)
    for f in range(fr):
        r=m.call(0x328340,lt+50*(f+1),limit=10**8,check=False); yield 'server frame %d'%f,r
        for j in range(2): T+=25; m.w32(cl+19548,T); r=m.call(0x2aa9f8,0,limit=10**8,check=False); yield 'command %d.%d'%(f,j),r
def diff(a,b):
    A={}; B={}
    for M,m in ((A,a),(B,b)):
        for x,o,n in m.changed():
            for i,c in enumerate(n): M[x+i]=c
    d=[]
    for x in set(A)|set(B):
        if any(l<=x<h for l,h in IGN): continue
        u=A[x] if x in A else a.read(x,1)[0]; v=B[x] if x in B else b.read(x,1)[0]
        if u!=v: d.append(x)
    return sorted(d)
if __name__=='__main__':
    names=sys.argv[1].split(','); WHO='main' if 'main' in sys.argv[2:] else 'server'; snaps=[x for x in sys.argv[2:] if x in('fire','r20c')] or ['fire','r20c']; X,S=extra(names); print('parts',{k:'%x'%v for k,v in S.items()})
    for snap in snaps:
        if 'cost' not in sys.argv[2:]:
            a=sv.mk(snap,clean=1,who=WHO); b=sv.mk(snap,clean=1,who=WHO,extra=X)
            for (n,ra),(n2,rb) in zip(steps(a,snap,who=WHO),steps(b,snap,who=WHO)):
                d=diff(a,b); print('%s %-15s old %s %d, new %s %d (%+.2f %%), different bytes %d %s'%(snap,n,ra.stop,ra.n,rb.stop,rb.n,100*(rb.n/ra.n-1),len(d),['%x'%x for x in d[:12]]),flush=True)
            a.close(); b.close()
        R={}
        for k,x in (('old',()),('new',X)):
            m=sv.mk(snap,extra=x,who=WHO); m.costs('game'); m.option('mode',2); m.option('coldcache'); R[k]=[(n,r.n,r.cyc/MS) for n,r in steps(m,snap,who=WHO)]; m.close()
        for (n,i,c),(n2,i2,c2) in zip(R['old'],R['new']): print('   model %s %-15s %8d -> %8d instructions, %7.3f -> %7.3f ms (%+.3f)'%(snap,n,i,i2,c,c2,c2-c),flush=True)
