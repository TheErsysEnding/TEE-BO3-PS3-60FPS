"""fx2live.py: marks for the corrected effect programs in the RUNNING game (for the test with fpx.py; the finished part works them out itself).  From @BO3@, any scene:
  fx2live.py make          PC: places and marks (x/live2.pkl), from fx/x/live.pkl (places in the running game, checked against the recording frame2) and the snapshot r20c
  fx2live.py on [s|w|0]    console: y = the mask picture is pure white, z = one picture is enough, w = every state blends with the source alpha; s = all (default), w = without z, 0 = only w
  fx2live.py off           console: all marks 0 again (as the game had them)
The old programs read only x of this constant, so the marks change nothing while the old programs are in use."""
import sys, struct, pickle
D='@BO3@/build/wf2/attack_fx/'; H=bytes.fromhex('5daffd11'); f4=lambda *v:struct.pack('>%df'%len(v),*v)
def make():
    sys.path.insert(0,D); from lib import snap; S=snap(); u=S.u32; O=[]; used,two=pickle.load(open(D+'x/marks_r20c.pkl','rb')); other=set(); P=0x14f2780; m0,mn=u(P+24*6),u(P+24*6+8)
    for t in (28,60,102,103):
        a,z,n=u(P+24*t),u(P+24*t+4),u(P+24*t+8); q=u(P+24*t+20); fr=set()
        while a<=q<a+z*n and q not in fr: fr.add(q); q=u(q)
        for i in range(n):
            if a+z*i not in fr: other|={int(v) for v in S.words(a+z*i,z//4)}
    for m,n,a,white,one,*r,same in pickle.load(open('@BO3@/build/wf2/fx/x/live.pkl','rb')):
        st=[int(x) for x in S.words(u(m+36),2*(u(m+20)>>10&15))][::2]; w=int(all(x>>s&0x7ff in (0x165,0x125) for x in st for s in (0,16)) and bool(st)); O.append((m,n,a,white,int(m in used and m not in two and m not in other),w,same))
    pickle.dump(O,open(D+'x/live2.pkl','wb')); print(len(O),'materials, white',sum(o[3] for o in O),'one picture',sum(o[4] for o in O),'weighed',sum(o[5] for o in O),'place known in the running game',sum(o[6] for o in O)); return O
def data(kind): return [(a+4,f4(w*(kind in 'sw'),o*(kind=='s'),b*(kind!='-'))) for m,n,a,w,o,b,same in pickle.load(open(D+'x/live2.pkl','rb')) if same]
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else ''
    if c=='make': make()
    elif c=='show': B=data(sys.argv[2]); print(len(B),[sum(b[4*j:4*j+4]!=bytes(4) for a,b in B) for j in range(3)],['%x %s'%(a,b.hex()) for a,b in B[:4]])
    elif c in ('on','off'):
        k=(sys.argv[2] if len(sys.argv)>2 else 's') if c=='on' else '-'; B=data(k); sys.path[:0]=['@BO3@/src']; from ps3 import ftp; import ldfile; f=ftp()
        try:
            from remote import send; from ps3 import get,T
            for i in range(0,len(B),50):                     # look first: every place must be the constant 'desaturation' of a material
                P=[(a-20,36) for a,b in B[i:i+50]]; a=send(f,'snap '+' '.join('%x %x'%r for r in P),60,1.5); assert 'snap ok' in a,a[-300:]; d=get(f,T+'tee_dump.bin'); o=64
                for x,n in P: assert struct.unpack_from('>II',d,o)==(x,n) and d[o+8:o+20]==H+b'desaturat'[:8] and d[o+24:o+28]==bytes(4),'the materials lie elsewhere now (%x): new recording of the main memory, fx/ftab.py, fx/fxlive.py make and make again'%x; o+=8+n
            print(ldfile.load(f,B).strip()[-90:]); print(c,k,len(B),'materials')
        finally: f.quit()
