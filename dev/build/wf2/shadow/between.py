"""between.py rec step: what is set between two neighbouring draws (kinds of changes), how many draws could join the one before, words per draw"""
import sys, collections; sys.path.insert(0,'@BO3@/src'); AR=sys.argv[1:]; sys.argv=['x']
from cmdseq import *
def seq(name, step):
    m=Mem(name); H=frame_start(m); base,slot,ng=m.h[14],m.h[15],len(NAMES); best=max(H,key=lambda s:sum(c['words'] for c in scan(m,s)[0].values())); st=[]; cur=[]; O=[]; w=0
    for a,me,V in walk(m,best):
        if isinstance(me,str): break
        if me>=0x20000:
            if st and st[-1]==step: cur.append(('LIST' if me==0x20000 else 'CALL',V[0]))
            continue
        ni=me>>16; me&=0xffff
        if me==0x1800:
            k=(V[0]>>4&0xfffff)-base-slot*2*ng
            if 0<=k<2*ng:
                if k&1:
                    if st and st[-1]==k>>1: st.pop()
                    if k==3: break
                else: st.append(k>>1)
                continue
        if not st or st[-1]!=step: continue
        w+=len(V)+1
        if me==0x1efc: cur.append((0x1efc,(V[0],tuple(V[1:]))))
        else:
            for i,v in enumerate(V): cur.append((me if ni else me+4*i,v))
        if me==0x1808 and V[-1]==0: O.append((a,cur,w)); cur=[]; w=0
    return O
if __name__=='__main__':
    O=seq(AR[0],int(AR[1])); K=collections.Counter(); N=collections.Counter(); W=collections.Counter(); G={}; same=0
    for a,c,w in O:
        ch=set(); n=0
        for x,v in c:
            if x in ('LIST','CALL'): ch.add(x); continue
            if x==0x1efc: key=(x,v[0]); val=v[1]
            else: key=x; val=v
            if x in (0x1824,0x1814): n+=(v>>24)+1; continue
            if x in (0x1808,0x1714,0x100): continue
            if G.get(key)!=val: ch.add(nm(x) if x!=0x1efc else 'VC%x'%v[0]); G[key]=val
        k=' '.join(sorted(ch)); K[k]+=1; N[k]+=n; W[k]+=w
    print(len(O),'Aufrufe')
    for k,n in K.most_common(30): print('%5d Aufrufe %7d Indizes %6d Woerter  | %s'%(n,N[k],W[k],k[:200]))
