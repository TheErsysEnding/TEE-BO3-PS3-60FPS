"""cmprun.py nameA nameB [lists]: compares the command lists that two versions of the SPE job wrote (run/<name><list>.bin) for the shadow lists of the snapshot:
every list is walked like the chip does it; for every draw the complete state (all registers and constants except the index address) and the addresses of all its indices are taken.
Equal = the same triangles in the same order with the same state = the same map."""
import sys; sys.argv,A=['x'],sys.argv[1:]
sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import hashlib
import view as V_
class Mem:
    def __init__(s,f):
        s.P={}; d=open(f,'rb').read(); o=0; s.first=None; s.base=0x30000000; s.puts=[]
        while o<len(d):
            a,n=struct.unpack_from('>2I',d,o); b=d[o+8:o+8+n]; o+=8+n; s.puts.append((a,n))
            for i in range(0,n,16): s.P[a+i]=b[i:i+16]
    def rd(s,a,n):
        r=b''; x=a&~15
        while x<a+n: r+=s.P[x] if x in s.P else V_.rd(x,16); x+=16
        return r[a&15:(a&15)+n]
    def u(s,a):
        try: return struct.unpack('>I',s.rd(a,4))[0]
        except KeyError: return None
    def loc(s,a,n): b=s.rd(a,n); return b,0
def run(name,t):
    m=Mem('@BO3@/build/wf2/shadow/run/%s%d.bin'%(name,t)); start=V_.w(V_.w(0xe0be58)+0xda2d0+128+48*t+8); G={}; C={}; T=[]; S=[]; nw=0; tr=0; calls=0; end=None; nd=0
    for a,me,V in walk(m,start):
        if isinstance(me,str): end=(hex(a),me); break
        if me==0x20001: G[-1]=V[0]; calls+=1; continue
        ni=me>>16; me&=0xffff; nw+=1+len(V)
        if me==0x1efc:
            for i,v in enumerate(V[1:]): C[4*V[0]+i]=v
            continue
        for i,v in enumerate(V):
            r=me+(0 if ni else 4*i)
            if r==0x1824: 
                f,n=v&0xffffff,(v>>24)+1; I=G.get(0x181c,0)+2*f; T.append((I,n)); continue
            if r==0x1808:
                if v: T=[]; prim=v
                else:
                    if T:
                        n=sum(x[1] for x in T); h=hashlib.md5(repr((prim,sorted((k,x) for k,x in G.items() if k not in(0x181c,0x1714,0x1808) and k!=0x100),sorted(C.items()))).encode()).hexdigest(); nd+=1
                        if prim==5 and n%3: print('not a multiple of 3',hex(a),n)
                        for x,y in T: S.append((h,x,y))
                    T=[]
                continue
            G[r]=v
    # flat list: runs of consecutive indices with the same state are glued together
    F=[]
    for h,x,y in S:
        if F and F[-1][0]==h and F[-1][1]+2*F[-1][2]==x: F[-1][2]+=y
        else: F.append([h,x,y])
    return F,nd,nw,calls,end,sum(x[2] for x in F)
if __name__=='__main__':
    ok=1
    for t in ([int(x) for x in A[2].split(',')] if len(A)>2 else range(23,29)):
        a,b=run(A[0],t),run(A[1],t); same=a[0]==b[0]; ok&=same
        print('list %d: draws %d -> %d, words %d -> %d, calls %d -> %d, indices %d -> %d, runs %d / %d: %s  end %s %s'%(t,a[1],b[1],a[2],b[2],a[3],b[3],a[5],b[5],len(a[0]),len(b[0]),'SAME triangles, order and state' if same else 'DIFFERENT',a[4],b[4]))
    print('all equal' if ok else 'NOT equal')
