"""dbl.py rec: commands that write exactly the same values as a command shortly before (within 4 commands) in the same list = candidates for writing twice on purpose; counts by register and by the distance"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
import flat
from frame import *
for r in sys.argv[1:]:
    m=Mem(r); C=collections.Counter(); last=collections.deque(maxlen=4); cur=None; tot=collections.Counter()
    for li,a,w,V,inc in flat.lists(m):
        if li!=cur: last.clear(); cur=li
        if isinstance(w,str) or li<0: continue
        me=w&0xfffc; tot[me]+=1
        for d,(w2,V2) in enumerate(reversed(last),1):
            if w2==w and tuple(V2)==tuple(V): C[me,len(V),d,inc]+=1; break
        last.append((w,tuple(V)))
    print(r); [print('   %04x words %d distance %d %s: %d of %d'%(k[0],k[1],k[2],'in a block' if k[3] else 'in the list',v,tot[k[0]])) for k,v in C.most_common(60)]
