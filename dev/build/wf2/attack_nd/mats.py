"""mats.py: the pools of a snapshot: every material whose technique set has a pass that gets picture 14 hex (depth copy), with what is known about it"""
import sys, collections; sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
sn=sys.argv[1] if len(sys.argv)>1 else 'fire'; S=Snap(sn); u=S.u32
def pool(t):
    e=[int(x) for x in S.words(0x14f2780+24*t,6)]; f=set(); q=e[5]
    while q: f.add(q); q=u(q)
    return e,[e[0]+e[1]*i for i in range(e[2]) if e[0]+e[1]*i not in f]
def name(a):
    try: return S.cs(a,90)
    except Exception: return '?%x'%a
eT,TS=pool(9); eM,MT=pool(6); print(sn,'technique sets',len(TS),'of',eT[2],'materials',len(MT),'of',eM[2])
types=collections.Counter(); use=collections.defaultdict(set); progs=collections.defaultdict(set); codeimg=collections.Counter(); w48=collections.Counter()
for ts in TS:
    w48[(u(ts+4),u(ts+8))]+=1
    for i in range(37):
        t=u(ts+12+4*i)
        if not t: continue
        for k in range(u(t+4)&0xffff):
            p=t+8+40*k; a=u(p+36); n=sum(S.rd(p+12,4))
            for j in range(n):
                x,y=u(a+8*j),u(a+8*j+4); types[x>>16]+=1
                if x>>24==5: codeimg[(x>>16,y)]+=1
                if x>>24==5 and y==0x14: use[ts].add((i,k,x&0xffff,x>>16&255)); progs[name(u(u(p+8)))].add(ts)
print('argument types',{'%04x'%k:v for k,v in types.items()}); print('code pictures (type, number): count',{('%04x'%a,'%x'%b):c for (a,b),c in sorted(codeimg.items(),key=lambda x:x[0][1])})
print('sets with 14:',len(use),'programs:'); 
for p,s in sorted(progs.items()): print('   ',p,len(s))
if __name__=='__main__':
    M=[g for g in MT if u(g+24) in use]; print('materials with 14:',len(M))
    F=[g for g in M if any('effect_simple' not in name(u(u(p+8))) for t in [u(g+24)] for i in range(37) if u(t+12+4*i) for k in range(u(u(t+12+4*i)+4)&0xffff) for p in [u(t+12+4*i)+8+40*k] if (i,k) in {(a,b) for a,b,_,_ in use[t]})]
    print('foreign:',len(F)); PL={u(0x1975580+4*i):i for i in range(4096) if u(0x1975580+4*i)}
    for g in F:
        w=S.words(g,10); print('%x'%g,'%-46s'%name(w[0]),'place',PL.get(g,-1),'w1 %08x w2 %08x w3 %08x w4 %08x w5 %08x'%tuple(int(x) for x in w[1:6]),'set',name(u(int(w[6])))[:60],'techniques',sorted({i for i,_,_,_ in use[int(w[6])]}))
