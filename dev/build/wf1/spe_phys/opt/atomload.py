"""which job programs have the library function "atomic or" and who calls it with 0 (= an atomic read that writes the line back)"""
import sys, glob, struct, os; sys.path[:0]=['@BO3@/build/wf1/spe_phys','@BO3@/build/wf1/spe_phys/opt']
from spuisa import *
for f in sorted((glob.glob('@BO3@/build/spe/*.bin')+glob.glob('@BO3@/build/wf1/r2_waitdraw/spe/*.bin')+glob.glob('@BO3@/build/wf1/r2_waitscene/spe_*.bin'))):
    W=words(open(f,'rb').read()); n=len(W); I=[dec(w) for w in W]; at=lambda k:0x4000+4*k; L=[]
    for k in range(n-30):
        if I[k].op=='rdch' and I[k].imm==27 or (I[k].op=='rdch' and getattr(I[k],'ra',None)==27):
            q=[x.op for x in I[k:k+20]]
            if q[1]=='dsync' and 'or' in q[2:8] and q[2]=='lqd': L.append(k)
    if not L: continue
    out=[]
    for k in L:
        # start of the function: go back to the instruction behind the last 'bi r0'
        b=k
        while b>0 and not(I[b-1].op=='bi'): b-=1
        while I[b].op in('nop','lnop'): b+=1
        ent=at(b); c=[(at(j),I[j]) for j in range(n) if I[j].op in('br','brsl') and target(I[j],at(j))==ent]; zero=0; other=[]
        for a,i in c:
            j=(a-0x4000)//4; z=None
            for t in range(j-1,max(j-40,0),-1):
                if I[t].dst==5: z=(I[t].op=='il' and I[t].imm==0) or (I[t].op=='fsmbi' and I[t].imm==0); break
                if I[t].op in('bi',): break
            if z: zero+=1
            else: other.append('%x'%a)
        out.append('%x: %d callers with 0%s'%(ent,zero,', others '+' '.join(other) if other else ''))
    print(os.path.basename(f),'|',' | '.join(out))
