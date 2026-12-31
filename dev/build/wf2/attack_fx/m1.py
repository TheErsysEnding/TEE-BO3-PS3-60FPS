"""m1.py [snapshot]: every use of an effect_simple program by a material: technique type, state words, vertex program, arguments of the pass -> x/uses_<snap>.pkl and tables"""
import sys; sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/src']
_a=sys.argv; sys.argv=['x']; from snapmem import *; from dump import *; import zones, collections, struct, pickle
sn=_a[1] if len(_a)>1 else 'r20c'; S=Snap(sn); u=S.u32; O='@BO3@/build/wf2/attack_fx/x/'
PO={x['pool']:x for x in assets(S)}; Z={h:(z,f,o) for i,t,h,z,f,o in zones.entries(S) if t==6}
P=lambda t:[int(v) for v in S.words(0x14f2780+24*t,6)]
def free(e):
    f=set(); q=e[5]
    while q: f.add(q); q=u(q)
    return f
TC={}
def tech(t):
    if t not in TC:
        np_=u(t+4)&0xffff; R=[]
        for p in range(min(np_,4)):
            a=t+8+40*p; vd,vp,ps=u(a),u(a+4),u(a+8); cnt=S.rd(a+12,8); n=sum(cnt[:4]) if 0 else None; ar=u(a+36); R.append((vd,vp,ps,cnt.hex(),ar))
        TC[t]=(S.cs(u(t),80) if S.ok(u(t),80) else '?',u(t+4),R)
    return TC[t]
e=P(6); f=free(e); U=[]; TY=collections.Counter()
for i in range(e[2]):
    m=e[0]+0x28*i
    if m in f: continue
    w=[int(v) for v in S.words(m,10)]; ts=w[6]
    if not S.ok(ts,12+4*37): continue
    idx=S.rd(w[4],37) if S.ok(w[4],37) else b'\xff'*37
    for ty in range(37):
        t=u(ts+12+4*ty)
        if not t or not S.ok(t,48): continue
        nm,fl,R=tech(t)
        for p,(vd,vp,ps,cnt,ar) in enumerate(R):
            if ps in PO and PO[ps]['name'].startswith('effect_simple'):
                st=None if idx[ty]==255 else (u(w[9]+8*idx[ty]),u(w[9]+8*idx[ty]+4))
                U.append(dict(m=m,name=S.cs(w[0],90),zone=Z.get(m),ty=ty,p=p,tech=nm,tfl=fl,ts=S.cs(u(ts),90),ps=PO[ps]['name'].split('#')[1],vp=vp,vd=vd,args=ar,cnt=cnt,st=st,idx=idx[ty],w=w))
pickle.dump(U,open(O+'uses_%s.pkl'%sn,'wb')); print(sn,len(U),'uses,',len({x['m'] for x in U}),'materials')
C=collections.Counter((x['ps'],x['ty'],x['tech'].split('#')[0],'%x'%x['vp'],('%08x %08x'%x['st']) if x['st'] else 'no state') for x in U)
for k,v in sorted(C.items()): print(v,*k)
