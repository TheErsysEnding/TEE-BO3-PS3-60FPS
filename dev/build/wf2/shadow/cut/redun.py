"""redun.py rec [steps]: commands of a drawing step: words by method, and how many of them write what is already there (constants and registers)"""
import os,sys,collections; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path[:0]=['@BO3@/build/wf2/shadow']; rec=sys.argv[1]; ST=[int(x) for x in sys.argv[2:]] or [8,9]; from sm import *
m=M(rec); H=frame_start(m); base,slot,ng=m.h[14],m.h[15],len(NAMES); st=[]; G={}; C={}; W=collections.defaultdict(lambda: collections.defaultdict(lambda: [0,0,0,0])); N=collections.Counter(); seq=collections.defaultdict(collections.Counter); cur=[]
TRIG={0x1808,0x1824,0x1714,0x1710,0x1800,0x17c8,0x1d94,0x100,0x110,0x1fd8}
for a,me,V in walk(m,H[0]):
    if isinstance(me,str): break
    s=st[-1] if st else -1
    if me==0x20001:
        if s in ST: W[s]['call'][0]+=1; W[s]['call'][1]+=2; cur.append('call')
        continue
    ni=me>>16; r0=me&0xffff
    if r0==0x1800:
        k=(V[0]>>4&0xfffff)-base-slot*2*ng
        if 0<=k<2*ng:
            if k&1:
                if st and st[-1]==k>>1: st.pop()
            else: st.append(k>>1)
            continue
    if r0==0x1efc:
        p=4*V[0]; same=all(C.get(p+i)==v for i,v in enumerate(V[1:])); q=[C.get(p+i)==v for i,v in enumerate(V[1:])]; n4=sum(all(q[4*j:4*j+4]) for j in range(len(q)//4))
        for i,v in enumerate(V[1:]): C[p+i]=v
        if s in ST: w=W[s]['const c%d x%d'%(V[0],(len(V)-1)//4)]; w[0]+=1; w[1]+=1+len(V); w[2]+=same; w[3]+=n4
        cur.append('c%d'%V[0]); continue
    same=True
    for i,v in enumerate(V):
        r=r0 if ni else r0+4*i
        if r in TRIG: same=False
        elif G.get(r)!=v: same=False; G[r]=v
    if s in ST:
        w=W[s]['%04x%s x%d'%(r0,'n' if ni else '',len(V)) if r0!=0x1824 else '1824']; w[0]+=1; w[1]+=1+len(V); w[2]+=same
        if r0==0x1808 and V[0]: N[s]+=1; seq[s][' '.join(cur)]+=1; cur=[]
        elif r0 not in (0x1824,0x1808): cur.append('%x'%r0)
for s in ST:
    T=sum(w[1] for w in W[s].values()); print(rec,'step',s,'%d draws, %d words = %.1f per draw'%(N[s],T,T/max(1,N[s])))
    for k,w in sorted(W[s].items(),key=lambda x:-x[1][1])[:16]: print('   %-16s %6d times %7d words, unchanged %6d%s'%(k,w[0],w[1],w[2],' (vectors unchanged %d)'%w[3] if k[:5]=='const' else ''))
    print('   order of the commands in front of a draw:'); [print('     %5d x %s'%(n,q[:150])) for q,n in seq[s].most_common(7)]
