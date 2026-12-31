"""fxlive2.py: marks for the new effect programs in the RUNNING game, works in every session of the map (the places are looked up in the material pool each time), marks for fxgen.py and fxgen7.py
  fxlive2.py on s | a     s = y (mask picture white), z (one picture) where the element definitions of the map prove it;  a = z also for the two blood materials with one blending element each (only for measuring)
  fxlive2.py on m | n     the same as s | a, and w (no soft edge, only fxgen7.py reads it) where every element that uses the material has fade distance 0;  n = w also for the blood material gel_splat_wide_spec (only for measuring)
  fxlive2.py off          all marks 0 (as the game had them)
  fxlive2.py test SNAP    PC: the same with a memory snapshot in place of the console
The old programs read only x of this constant, so the marks change nothing while the old programs are in use."""
import sys, struct, pickle
D='@BO3@/build/wf2/fx/'; H=bytes.fromhex('5daffd11'); f4=lambda *v:struct.pack('>%df'%len(v),*v); POOL,NP=0x137da40,5120
ONE={'ei/gfx_gel_splat_wide_spec','ei/gfx_gel_splat_side_spec'}; SOFT={'ei/gfx_gel_splat_wide_spec'}
def rows():
    """[(place in the pool, name, number of constants, number of 'desaturation', white, one, no soft edge)] from the snapshot files made by fxlive.py make / soft1.py"""
    O=pickle.load(open(D+'x/live.pkl','rb')); EL=pickle.load(open(D+'x/elems.pkl','rb')); soft={}
    for n,i,a,b,L in EL:
        for m in L: soft.setdefault(m,[]).append(struct.unpack('>f',b[0x1f0:0x1f4])[0]!=0)
    return [(m,n,w,one,int(bool(soft.get(m)) and not any(soft[m]))) for m,n,a,w,one,*r in O]
def places(read,verbose=1):
    """read([(address, bytes)]) -> [bytes].  Looks up the constant 'desaturation' of every material; anything unexpected stops with an error"""
    p,=read([(POOL,NP*40)]); R=rows(); Q=[]
    for m,n,*k in R: w=struct.unpack_from('>10I',p,m-POOL); nc=w[5]>>4&63; Q.append((w[8],32*nc)); assert 0<nc<40 and 0x30000000<=w[8]<0x3a000000,(n,'%x'%w[8],nc)
    T=[]
    for (m,n,*k),(a,l),b in zip(R,Q,read(Q)):
        j=[i for i in range(0,l,32) if b[i:i+4]==H]; assert len(j)==1 and b[j[0]+4:j[0]+13]==b'desaturat' and b[j[0]+16:j[0]+20]==bytes(4),'%s: the constant is not where it should be'%n; T.append((a+j[0]+20,n,*k,struct.unpack('>3f',b[j[0]+20:j[0]+32])))
    if verbose: print(len(T),'materials, marks now:',sum(any(t[-1]) for t in T),'of them not 0')
    return T
def data(kind,T): return [(a,f4(w*(kind!='0'),(kind!='0')*max(one,kind in 'an' and n in ONE),(kind in 'mn')*max(ns,kind=='n' and n in SOFT))) for a,n,w,one,ns,_ in T]
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else ''; k=(sys.argv[2] if len(sys.argv)>2 else 's') if c=='on' else '0'; assert c in ('off','test') or k in ('s','a','m','n'),k
    if c in ('on','off'):
        sys.path[:0]=['@BO3@/src']; from ps3 import ftp; import ldfile; f=ftp()
        try:
            from remote import send; from ps3 import get,T
            def read(Q):
                o=[]
                for i in range(0,len(Q),50):
                    P=Q[i:i+50]; tot=sum(n for _,n in P); a=send(f,'snap '+' '.join('%x %x'%r for r in P),90,1.5,tot/4e6); assert 'snap ok' in a,a[-300:]; d=get(f,T+'tee_dump.bin'); j=64
                    for x,n in P: assert struct.unpack_from('>II',d,j)==(x,n); o.append(d[j+8:j+8+n]); j+=8+n
                return o
            B=data(k,places(read)); print(ldfile.load(f,B).strip()[-90:]); print(c,k,len(B),'materials')
        finally: f.quit()
    elif c=='test':
        sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap; S=Snap(sys.argv[2]); T=places(lambda Q:[S.rd(a,n) for a,n in Q])
        for k in '0samn': B=data(k,T); U=[struct.unpack('>3f',b) for a,b in B]; print(k,len(B),'white',sum(u[0]>0 for u in U),'one picture',sum(u[1]>0 for u in U),'no soft edge',sum(u[2]>0 for u in U),'%x..%x'%(min(a for a,b in B),max(a for a,b in B)))
