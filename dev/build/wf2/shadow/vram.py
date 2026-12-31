"""vram.py: chip memory (249 MB) in 64 KB blocks: used by the recorded pictures frame2 / frame3 (targets, clears, textures with all levels, programs, vertex and index data)? content zero? equal in both recordings?"""
import sys; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/mem']; from sm import *; import collections
N=0xf900000>>16; use={}; why=collections.defaultdict(collections.Counter)
BPP={0x81:1,0x82:2,0x83:2,0x84:2,0x85:4,0x86:.5,0x87:1,0x88:1,0x8b:2,0x8d:4,0x8e:4,0x8f:2,0x90:4,0x91:4,0x92:2,0x93:2,0x94:2,0x95:4,0x97:2,0x98:2,0x99:4,0x9a:8,0x9b:16,0x9c:4,0x9d:2,0x9e:4,0x9f:4}
def mark(u,a,n,k):
    if n<=0: return
    a0,a1=a>>16,(a+n-1)>>16
    if a1<N+1: u[a0:a1+1]=1; why[k][(a>>20)]+=1
for rec in ('frame2','frame3'):
    m=M(rec); u=np.zeros(N,np.uint8); seen=set()
    for o in draws(m,tuple(range(48))):
        if isinstance(o,tuple): continue
        g=o.G; h=(g.get(0x204,0)>>16)+(g.get(0x204,0)&0xffff); en=g.get(0x220,0)
        for i,(a,p,d) in enumerate(((0x210,0x20c,0x194),(0x218,0x21c,0x18c),(0x288,0x280,0x1b4),(0x28c,0x284,0x1b8))):
            k=(a,g.get(a,0),g.get(p,0),h)
            if en>>i&1 and g.get(d,0)==0xfeed0000 and k not in seen: seen.add(k); mark(u,g.get(a,0),g.get(p,0)*h,'target')
        k=(0x214,g.get(0x214,0),g.get(0x22c,0),h)
        if g.get(0x198,0)==0xfeed0000 and k not in seen: seen.add(k); mark(u,g.get(0x214,0),g.get(0x22c,0)*h,'depth')
        if not o.prim: continue
        for t in range(16):
            b=0x1a00+32*t
            if not g.get(b+12,0)>>31: continue
            off,f,rc,c3=g.get(b,0),g.get(b+4,0),g.get(b+24,0),g.get(0x1840+4*t,0)
            if f&3!=1: continue
            k=(off,f,rc,c3)
            if k in seen: continue
            seen.add(k); fo=f>>8&0x9f; w,hh=rc>>16,rc&0xffff; mips=max(1,f>>16&15); cube=6 if f>>2&1 else 1; dep=max(1,c3>>20) if f>>4&15==3 else 1; bp=BPP.get(fo,4); pit=c3&0xfffff; tot=0
            for l in range(mips):
                ww,h2,dd=max(1,w>>l),max(1,hh>>l),max(1,dep>>l)
                if bp<=1 and fo in (0x86,0x87,0x88): sz=((ww+3)//4)*((h2+3)//4)*(8 if fo==0x86 else 16)
                else: sz=int(ww*h2*bp)
                if f>>13&1 and pit: sz=pit*(h2 if fo not in(0x86,0x87,0x88) else (h2+3)//4)
                tot+=sz*dd
            mark(u,off,(tot+127&~127)*cube,'texture')
        w=g.get(0x8e4,0)
        if w&3==1 and w not in seen: seen.add(w); mark(u,w&~3,4096,'program')
        for i in range(16):
            vf,vo=g.get(0x1740+4*i,0),g.get(0x1680+4*i,0)
            if vf>>4&15 and not vo>>31 and (vo,vf) not in seen: seen.add((vo,vf)); mark(u,vo,65536,'vertices')
    use[rec]=u; print(rec,'blocks used %d of %d = %.1f MB'%(u.sum(),N,u.sum()/16))
A,B=[np.array([0]) for _ in range(2)]; m2,m3=M('frame2'),M('frame3'); z=np.zeros(N,bool); eq=np.zeros(N,bool); same1=np.zeros(N,bool)
for i in range(N):
    a=m2.arr(0xc0000000+(i<<16),16384,'>u4'); b=m3.arr(0xc0000000+(i<<16),16384,'>u4'); z[i]=(a==a[0]).mean()>.98; eq[i]=np.array_equal(a,b)
U=use['frame2']|use['frame3']; np.savez('@BO3@/build/wf2/shadow/vram.npz',use=U,const=z,eq=eq)
print('unused in both %.1f MB; of these one single value %.1f MB; equal in both recordings %.1f MB'%((U==0).sum()/16,((U==0)&z).sum()/16,((U==0)&eq).sum()/16))
def runs(c,mn):
    O=[]; i=0
    while i<N:
        if c[i]:
            j=i
            while j<N and c[j]: j+=1
            if j-i>=mn: O.append((i,j))
            i=j
        else: i+=1
    return O
print('constant and unused, 256 KB or more:',['%x..%x (%.2f MB, value %08x)'%(i<<16,j<<16,(j-i)/16,m2.u(0xc0000000+(i<<16))) for i,j in runs((U==0)&z,4)])
print('not used by the pictures, 2 MB or more:',['%x..%x %.1f MB const %.0f%% equal %.0f%%'%(i<<16,j<<16,(j-i)/16,100*z[i:j].mean(),100*eq[i:j].mean()) for i,j in runs(U==0,32)])
