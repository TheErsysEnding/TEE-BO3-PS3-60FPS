"""who.py rec [lo hi]: every write of the chip into the memory lo..hi (offsets in chip memory, default = the shadow maps) during the whole picture: draws, clears, blits
answers: does anything else use the memory of the shadow maps, so that a map would not survive until the next picture"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
m=M(sys.argv[1]); lo,hi=[int(x,16) for x in sys.argv[2:4]] if len(sys.argv)>3 else (0x17b0000,0x23b0000)
def best():
    b=None
    for h in frame_start(m):
        n=sum(1 for x in walk(m,h))
        if b is None or n>b[0]: b=(n,h)
    return b[1]
G={}; st=[]; base,slot,ng=m.h[14],m.h[15],len(NAMES); C=collections.OrderedDict(); loc=lambda dma: dma in (0xfeed0000,0) 
def note(kind,name,off,size,extra=''):
    if off<hi and off+size>lo: k=(st[-1] if st else -1,kind,name,'%x..%x'%(off,off+size),extra); C[k]=C.get(k,0)+1
def targets(kind,cm,zm):
    f=G.get(0x208,0); w,h=(G.get(0x200,0)>>16)+(G.get(0x200,0)&0xffff),(G.get(0x204,0)>>16)+(G.get(0x204,0)&0xffff); en=G.get(0x220,0)
    for i,(o,p,d) in enumerate(((0x210,0x20c,0x194),(0x218,0x21c,0x18c),(0x288,0x280,0x1b4),(0x28c,0x284,0x1b8))):
        if en>>i&1 and cm and loc(G.get(d,0)): note(kind,'colour%d'%i,G.get(o,0),(G.get(p,0))*h,'pitch %x h %d fmt %x'%(G.get(p,0),h,f))
    if zm and loc(G.get(0x198,0)): note(kind,'depth',G.get(0x214,0),G.get(0x22c,0)*h,'pitch %x h %d fmt %x test %x write %x'%(G.get(0x22c,0),h,f,G.get(0x374 if 0 else 0xa74,0),G.get(0xa70,0)))
for a,me,V in walk(m,best()):
    if isinstance(me,str): print('end',hex(a),me); break
    if me==0x20001: continue
    ni=me>>16; me&=0xffff
    if me==0x1800:
        k=(V[0]>>4&0xfffff)-base-slot*2*ng
        if 0<=k<2*ng:
            if k&1:
                if st and st[-1]==k>>1: st.pop()
                if k in (1,3): break
            else: st.append(k>>1)
            continue
    for i,v in enumerate(V):
        r=me+(0 if ni else 4*i); G[r]=v
        if r==0x1808 and v: targets('draw',G.get(0x324,0),G.get(0xa70,1) if 0 else 1)
        elif r==0x1d94 and v: targets('clear %x'%v,v&0xf0,v&3)
        elif r==0xa30c or r==0x830c or r==0x6400 or r==0xa400: note('blit?','%x'%r,G.get(0x630c,0),1)
        elif r&0x1fff==0x30c and r>>13 in (1,): note('m2mf',hex(r),G.get(0x2310,0),1)
for k,v in C.items(): print('%5d x step %2d %-28s %s'%(v,k[0],NAMES[k[0]] if k[0]>=0 else '-',' '.join(k[1:])))
S=collections.Counter(k for k in G if k>=0x2000); print('subchannel methods seen',[hex(k) for k in sorted(S)])
