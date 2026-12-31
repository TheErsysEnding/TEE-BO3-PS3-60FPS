"""fxlive.py: marks for the new effect programs in the RUNNING game (test of fxgen.py, switchable).  From @BO3@, any scene:
  fxlive.py make            PC: which materials get which marks (snapshot r20c; the places are checked against the recording frame2 of the running session) -> x/live.pkl
  fxlive.py on [w|s|a]      console: writes the marks into the unused parts y, z of the constant 'desaturation' of the effect materials: y = 1 the mask picture is pure white, z = 1 one picture is enough
                            w = only y;  s = y and z where the element definitions of the map prove it (default);  a = also the two blood materials with one blending element each (only right in pictures where they do not blend, for measuring)
  fxlive.py off             console: all marks 0 again (as the game had them)
The old programs read only x of this constant, so the marks change nothing while the old programs are in use."""
import sys, struct, pickle
D='@BO3@/build/wf2/fx/'; H=bytes.fromhex('5daffd11'); f4=lambda *v:struct.pack('>%df'%len(v),*v)
FORCE={'ei/gfx_gel_splat_wide_spec','ei/gfx_gel_splat_side_spec'}
def make():
    A=sys.argv; sys.argv=['x']; sys.path.insert(0,D)
    from fxlib import snap; import fxmat0, collections, numpy as np
    S=snap(); u=S.u32; EL=pickle.load(open(D+'x/elems.pkl','rb')); use=collections.defaultdict(list); ins=set()
    for n,i,a,b,L in EL:
        for m in L: use[m].append((b[0xbc],b[0xbe],b[0xc0],b[0xc1],n))
        ins.add(a+0xe0)
        if b[0xc9]>1: v=struct.unpack(">I",b[0xe0:0xe4])[0]; ins|={v+64*k for k in range(b[0xc9])}
    other=collections.Counter(m for a,m in pickle.load(open(D+'x/mhits.pkl','rb')) if 0x30000000<=a<0x3a000000 and u(a-4)!=6 and a not in ins)      # pointers to the material from things that are no effect element
    F=np.memmap('@BO3@/logs/snap/frame2/frame.cmd',np.uint8,'r'); at=lambda a,n:bytes(F[64+a-0x30000000:64+a-0x30000000+n]); O=[]; C=collections.Counter(); AD=pickle.load(open(D+'x/addr2.pkl','rb'))     # places in the running session (ftab.py)
    for m,name,P,K in fxmat0.rows():
        w=[int(x) for x in S.words(m,10)]; nc=w[5]>>4&63; t=[S.rd(w[8]+32*k,32) for k in range(nc)]; k=[i for i,x in enumerate(t) if x[:4]==H]
        if not k: continue
        a=AD.get(w[8]+32*k[0],0)+16; same=at(a-16-32*k[0],32*nc)==b''.join(t); img=[struct.unpack('>6I',S.rd(w[7]+24*i,24)) for i in range(((w[8] or w[9])-w[7])//24)]; mk=[S.cs(u(x[3]),40) for x in img if x[0]==0x34614347]
        white=int(all(x=='$white_reveal' for x in mk)); atlas=K.get('434a3351',(0,(0,0)))[1][:2]; blend=[e for e in use[m] if e[0]&16 and (e[1] or e[0]&4) and (e[2] or e[3])]; one=int(bool(use[m]) and not blend)      # the pointers from elsewhere are effects that a later file has replaced (nobody points to them) and tracers / lasers (f = 0)
        O.append((m,name,a,white,one,len(use[m]),len(blend),other[m],tuple(atlas),same)); C['white',white]+=1; C['one',one]+=1; C['same place in frame2',same]+=1; C['pointers from elsewhere',bool(other[m])]+=1
    print(len(O),'materials',dict(C)); pickle.dump(O,open(D+'x/live.pkl','wb')); return O
def data(kind):
    O=pickle.load(open(D+'x/live.pkl','rb')); return [(a+4,f4(w*(kind!='0'),(one if kind in 'sa' else 0) or kind=='a' and n in FORCE)) for m,n,a,w,one,*r,same in O if same]
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else ''
    if c=='make':
        for x in make():
            if '-v' in sys.argv: print(x)
    elif c in ('on','off'):
        k=(sys.argv[2] if len(sys.argv)>2 else 's') if c=='on' else '0'; B=data(k); sys.path[:0]=['@BO3@/src']; from ps3 import ftp; import ldfile; f=ftp()
        try:
            from remote import send; from ps3 import get,T
            for i in range(0,len(B),50):                     # look first: every place must be the constant 'desaturation' of a material
                P=[(a-20,32) for a,b in B[i:i+50]]; a=send(f,'snap '+' '.join('%x %x'%r for r in P),60,1.5); assert 'snap ok' in a,a[-300:]; d=get(f,T+'tee_dump.bin'); o=64
                for x,n in P: assert struct.unpack_from('>II',d,o)==(x,n) and d[o+8:o+20]==H+b'desaturat'[:8] and d[o+24:o+28]==bytes(4),'the game was started again since frame2 (%x): take a new recording of the main memory, ftab.py and make again'%x; o+=8+n
            print(ldfile.load(f,B).strip()[-90:]); print(c,k,len(B),'materials')
        finally: f.quit()
    elif c=='show': B=data(sys.argv[2]); print(len(B),sum(b[:4]!=bytes(4) for a,b in B),'white',sum(b[4:]!=bytes(4) for a,b in B),'one picture',['%x %s'%(a,b.hex()) for a,b in B[:4]])
