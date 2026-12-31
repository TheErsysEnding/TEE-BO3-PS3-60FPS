"""fr.py: own reader of the recordings logs/snap/frameN/frame.cmd (blocks: address, length, data) with mmap, and a walker over the chip's commands"""
import mmap, struct, json
NAMES=[n for a,n in json.load(open('@BO3@/src/bo3zm107g.json'))['gpu']]
class Fr:
    def __init__(s,name):
        f=open('@BO3@/logs/snap/%s/frame.cmd'%name,'rb'); s.m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); s.h=struct.unpack('>16I',s.m[:64]); s.B=[]; o=64
        while o+8<=len(s.m): a,n=struct.unpack('>2I',s.m[o:o+8]); s.B.append((a,n,o+8)); o+=8+n
        s.base=s.h[4]
    def off(s,a):
        for b,n,o in s.B:
            if b<=a<b+n: return o+a-b
        return None
    def u(s,a):
        o=s.off(a); return None if o is None else struct.unpack_from('>I',s.m,o)[0]
    def rd(s,a,n): o=s.off(a); return s.m[o:o+n]
    def starts(s):
        base,slot,ng=s.h[14],s.h[15],len(NAMES); want=0x01000000|(base+slot*2*ng+2)<<4; H=[]; p=struct.pack('>II',0x00041800,want)
        for b,n,o in s.B:
            if b>>28!=3: continue
            k=s.m.find(p,o,o+n)
            while k>=0: H.append(b+k-o); k=s.m.find(p,k+1,o+n)
        return H
    def walk(s,a,maxn=4000000):
        ret=[]; n=0; m=s.m; b0,bn,bo=[x for x in s.B if x[0]==0x30000000][0]; U=struct.Struct('>I').unpack_from
        while n<maxn:
            n+=1; w=U(m,bo+a-b0)[0]
            if w&0xe0000003==0x20000000:
                t=0x30000000+(w&0x1ffffffc)
                if t==a: yield a,'WAITS',[],len(ret); return
                yield a,'JUMP',[t],len(ret); a=t; continue
            if w&3==1: t=0x30000000+(w&0xfffffffc); yield a,'JUMP',[t],len(ret); a=t; continue
            if w&3==2: t=0x30000000+(w&0x1ffffffc); yield a,'CALL',[t],len(ret); ret.append(a+4); a=t; continue
            if w==0x20000:
                if not ret: yield a,'RETURN?',[],0; return
                a=ret.pop(); continue
            c=w>>18&0x7ff; me=w&0xfffc
            if c: yield a,me|(0x10000 if w&0x40000000 else 0),list(struct.unpack_from('>%dI'%c,m,bo+a+4-b0)),len(ret)
            a+=4+4*c
def steps(F,start=None):
    """walk with the number of the step: yields (step, address, method, values, depth)"""
    base,slot,ng=F.h[14],F.h[15],len(NAMES); st=[]
    if start is None: start=best(F)
    for a,me,V,d in F.walk(start):
        if me==0x1800:
            k=(V[0]>>4&0xfffff)-base-slot*2*ng
            if 0<=k<2*ng:
                if k&1:
                    if st and st[-1]==k>>1: st.pop()
                    if k in (1,3): yield (st[-1] if st else -1),a,me,V,d; return
                else: st.append(k>>1)
        yield (st[-1] if st else -1),a,me,V,d
def best(F):
    R=[]
    for s in F.starts():
        n=0
        for x in F.walk(s): 
            n+=1
            if n>200000: break
        R.append((n,s))
    return max(R)[1]
