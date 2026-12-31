"""the block of the plain program: all words, and which registers it sets; state at all draws with this program in steps 8 and 9 (1ff0, 1ff4, formats)"""
import sys,collections; from fr import *
def sums(b):
    w=a=0
    for i in range(7,50): w=((w<<5|w>>27)&0xffffffff)^b[i]; a=((((a<<7|a>>25)&0xffffffff))+w)&0xffffffff
    return w,a
for name in sys.argv[1:]:
    F=Fr(name); s=best(F); G={}; B=collections.Counter(); cur=None; T=collections.Counter()
    for st,a,me,V,d in steps(F,s):
        if me=='CALL': cur=V[0]; B[(st,cur)]+=1; continue
        if isinstance(me,str): continue
        ni=me>>16; m=me&0xffff
        for i,v in enumerate(V):
            r=m if ni else m+4*i; G[r]=v
            if r==0x1808 and v and st in (8,9):
                b=struct.unpack('>128I',F.rd(cur-16,512)); pl=sums(b)==(0x29d28c37,0xb81285c6)
                T[(st,pl,'%x'%G.get(0x1ff0,-1),'%x'%G.get(0x1ff4,-1),'%x'%G.get(0x1740,-1),'%x'%G.get(0x8e4,-1),'%x'%G.get(0x1d60,-1),'%x'%G.get(0x183c,-1),'%x'%G.get(0x1830,-1),'%x'%G.get(0xa68,-1),'%x'%G.get(0xa6c,-1),'%x'%G.get(0x304,-1),'prim %x'%v,'cur %x'%cur if pl else '-')]+=1
    print(name); [print('  ',n,k) for k,n in sorted(T.items(),key=str)]
    done=set()
    for (st,c),n in B.items():
        b=struct.unpack('>128I',F.rd(c-16,512))
        if st in (8,9) and sums(b)==(0x29d28c37,0xb81285c6) and c not in done:
            done.add(c); print('block %x:'%c,' '.join('%08x'%x for x in b[:60])); print('in front:',' '.join('%08x'%x for x in struct.unpack('>8I',F.rd(c-48,32))))
