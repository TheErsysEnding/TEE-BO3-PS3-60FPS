"""fxdef7.py: like fxdef6, but the exact materials (texture + numbers of the finished program), with the settings of the elements that use exactly this material"""
from fxlib import *; import fxmat0, fxgen
S=snap(); EL=pickle.load(open(D+'x/elems.pkl','rb')); R=fxmat0.rows(); TX=collections.defaultdict(set); MI={r[0]:r for r in R}
for r in R:
    w=[int(x) for x in S.words(r[0],10)]
    for k in range(((w[8] or w[9])-w[7])//24 if w[7] else 0):
        d=struct.unpack('>6I',S.rd(w[7]+24*k,24))
        if S.ok(d[3],8): TX[S.u32(d[3]+4)].add(r[0])
EM=collections.defaultdict(collections.Counter)
for n,i,a,b,L in EL:
    for m in L: EM[m]['%02x fps %d %dx%d type %d'%(b[0xbc],b[0xbe],1<<b[0xc0],1<<b[0xc1],b[0xc8])]+=1
def cv(m,h): return MI[m][3].get(h,(0,None))[1]
def near(a,b): return a is not None and b is not None and all(abs(x-y)<=1e-4*max(1,abs(x)) for x,y in zip(a,b))
out=[]
for k in (2,3):
    J=json.load(open(D+'x/mk%d.json'%k)); I=pickle.load(open(D+'x/id%d.pkl'%k,'rb'))
    for st,no,h,n,wh,one,f0,t2,t0,w,hh in J['draws']:
        if st!=36 or h not in I: continue
        nm,v=I[h]; r=fxgen.ROLE[nm]; ms=[m for m in TX.get(int(t0,16),()) if nm in MI[m][2]]
        for role,hs,cnt in (('l','4bfb8031',4),('k','5b979c26',1),('t',None,3)):
            if role in r and hs: q=v[r.index(role)][:cnt]; ms=[m for m in ms if near(q,(cv(m,hs) or (None,)*4)[:cnt] if cv(m,hs) else None)]
        out.append((k,no,h,n,one,f0,t0,ms))
if __name__=='__main__':
    for k,no,h,n,one,f0,t0,ms in out: print(k,no,h[:8],n,'equal' if one else 'DIFFERENT','f0' if f0 else 'f>0',t0,[(MI[m][1],dict(EM[m])) for m in ms][:3])
