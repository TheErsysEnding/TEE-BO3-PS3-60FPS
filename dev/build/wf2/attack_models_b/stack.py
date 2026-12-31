"""stack.py: deepest possible stack of every job program from the text (call graph, frame sizes); indirect calls (bisl, bi of a function pointer) are listed"""
import re,sys,collections
sys.setrecursionlimit(10000)
def load(j):
    I={}
    for l in open('img/%s.txt'%j):
        p=l.split(None,2); a=int(p[0],16); I[a]=(p[1],p[2].split('#')[0].strip() if len(p)>2 else '')
    return I
def analyse(j,codeend):
    I=load(j); fn=set([0x4010])
    for a,(m,o) in I.items():
        if a<codeend and m in('brsl','brasl'): fn.add(int(o.split(',')[1],16))
    # function pointers: ila of code addresses
    ptr=collections.defaultdict(list)
    for a,(m,o) in I.items():
        if a<codeend and m=='ila':
            r=re.match(r'\$\d+,(\d+)$',o)
            if r:
                v=int(r[1])
                if 0x4010<=v<codeend and v%4==0 and v%8==0 and I.get(v,('',''))[0] not in ('stop','nop','lnop'): ptr[v].append(a)
    F=sorted(fn); info={}
    def body(f):
        # follow the flow from f; collects frame size, calls (site, target, depth at the site), indirect
        seen=set(); W=[(f,0,{})]; calls=[]; ind=[]; fr=0; tails=[]
        while W:
            a,sp,il=W.pop()
            while a in I and (a) not in seen:
                seen.add(a); m,o=I[a]
                r=re.match(r'\$(\d+),(-?\d+)$',o) if m=='il' else None
                if r: il=dict(il); il[int(r[1])]=int(r[2])
                if m=='ai':
                    r=re.match(r'\$1,\$1,(-?\d+)$',o)
                    if r: sp+=int(r[1])
                elif m=='a':
                    r=re.match(r'\$1,\$1,\$(\d+)$',o) 
                    if r: sp+=il.get(int(r[1]),0) if int(r[1]) in il else 0
                fr=min(fr,sp)
                if m in('brsl','brasl'): calls.append((a,int(o.split(',')[1],16),sp))
                elif m=='bisl': ind.append((a,o,sp))
                elif m in('br','bra'):
                    t=int(o.split()[0],16)
                    if t in fn and t!=f and sp==0: tails.append((a,t,sp)); break
                    W.append((t,sp,il)); break
                elif m=='bi':
                    if o!='$0': ind.append((a,'bi '+o,sp))
                    break
                elif m in('stop',): break
                elif m.startswith('br') and m!='brsl':
                    t=int(o.split(',')[1],16)
                    if t in fn and t!=f and sp==0: tails.append((a,t,sp))
                    else: W.append((t,sp,il))
                a+=4
        return fr,calls,ind,tails,len(seen)
    for f in set(F)|set(ptr): info[f]=body(f)
    memo={}
    def deep(f,path=()):
        if f in path: return (0,('RECURSION %x'%f,))
        if f in memo: return memo[f]
        if f not in info: return (0,('?%x'%f,))
        fr,calls,ind,tails,n=info[f]; best=(-fr,())
        for a,t,sp in calls+tails:
            d,p=deep(t,path+(f,)); 
            if -sp+d>best[0]: best=(-sp+d,((t,a),)+p)
        if not path or True: memo[f]=best
        return best
    return I,info,deep,ptr
if __name__=='__main__':
    for j,e in (('t33_depth',0x19300),('t33_sm',0x17700),('t33_bsp',0x16400)):
        I,info,deep,ptr=analyse(j,e); d,p=deep(0x4010); print('==',j,'direct calls only, from the entry: %d = %#x'%(d,d),' '.join('%x@%x'%x if isinstance(x,tuple) else x for x in p))
        print(' indirect calls:',' '.join('%x(%s)'%(a,o) for f in sorted(info) for a,o,sp in info[f][2])[:1500])
        L=[]
        for v in sorted(ptr):
            dd,pp=deep(v); L.append((dd,v,ptr[v]))
        print(' function pointers (ila):',' '.join('%x:%d(from %s)'%(v,dd,','.join('%x'%x for x in s[:3])) for dd,v,s in sorted(L,reverse=True)[:40]))
