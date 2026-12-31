"""fx3live.py on | off | test SNAP: the marks y z w of the materials for the effect programs of fx3gen.py in the RUNNING game (only for the test with fpx.py in a game that was started without the part fxp;
the part works them out itself).  y = the mask picture is pure white, z = one picture is enough, w = every state blends with the source alpha: exactly the numbers of attack_fx (x/live2.pkl), the places are looked up each time."""
import sys, struct, pickle; sys.path[:0]=['@BO3@/build/wf2/fx']; import fxlive2 as L
K={n:(w,o,b) for m,n,a,w,o,b,same in pickle.load(open('@BO3@/build/wf2/attack_fx/x/live2.pkl','rb'))}
def data(on,T): return [(t[0],struct.pack('>3f',*(K[t[1]] if on else (0,0,0)))) for t in T]
if __name__=='__main__':
    c=sys.argv[1]
    if c=='test':
        sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap; S=Snap(sys.argv[2]); B=data(1,L.places(lambda Q:[S.rd(a,n) for a,n in Q])); print(len(B),'materials, white, one picture, weighed:',[sum(b[4*j:4*j+4]!=bytes(4) for a,b in B) for j in range(3)])
    else:
        assert c in ('on','off'); sys.path[:0]=['@BO3@/src']; from ps3 import ftp; import ldfile; f=ftp()
        try:
            from remote import send; from ps3 import get,T as TT
            def read(Q):
                o=[]
                for i in range(0,len(Q),50):
                    P=Q[i:i+50]; tot=sum(n for _,n in P); a=send(f,'snap '+' '.join('%x %x'%r for r in P),90,1.5,tot/4e6); assert 'snap ok' in a,a[-300:]; d=get(f,TT+'tee_dump.bin'); j=64
                    for x,n in P: assert struct.unpack_from('>II',d,j)==(x,n); o.append(d[j+8:j+8+n]); j+=8+n
                return o
            B=data(c=='on',L.places(read)); print(ldfile.load(f,B).strip()[-90:]); print(c,len(B),'materials')
        finally: f.quit()
