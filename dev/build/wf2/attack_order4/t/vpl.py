import sys,numpy as np; sys.path.insert(0,'@BO3@/build/wf2/vp'); import vpx
d=np.fromfile('@BO3@/build/wf2/attack_order4/run/st_ab.bin','<u4').reshape(2,-1)
for s in d[:int(sys.argv[1]) if len(sys.argv)>1 else 1]:
    st=int(s[0x1ea0>>2])&0xffff; bits=int(s[0x1ff8>>2]); print('start',st,'bits',bits); seen=set(); todo=[st]; L=[]
    while todo:
        p=todo.pop()
        if p in seen: continue
        seen.add(p); i=vpx.decode([int(x) for x in s[0x1000+4*p:0x1004+4*p]]); L.append((p,i))
        if i.so=='BRB':
            if (bits>>i.bit&1)==i.bval: todo.append(i.target); continue
        elif i.so in vpx.BRANCH: todo.append(i.target)
        if not i.end: todo.append(p+1)
    for p,i in sorted(L,key=lambda x:x[0])[:40]: print(p,vpx.show(i) if hasattr(vpx,'show') else (i.vo,i.so,i.target,i.bit,i.bval,i.end))
