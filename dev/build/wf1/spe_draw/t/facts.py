import sys, pickle, collections, re; sys.path[:0]=['@BO3@/build/wf1/spe_draw','@BO3@/build/wf1/spe_draw/t']; from dead2 import *; from shape import FN
P4=('r_draw_lit','r_draw_depth','r_draw_lit_bsp','r_draw_lit_static_model')
# 1. address ranges of all puts by place, and whether a line of them is read through the small functions in the same job (before / after)
for sn in ('fire','r20c'):
    L=pickle.load(open(D+'sim/out/dl_%s.pkl'%sn,'rb')); print(sn); A={}; H=collections.Counter(); sizes=collections.Counter(); single=collections.Counter()
    for n,nr,rec,x in L:
        if n not in FN: continue
        rd={}; 
        for t,(k,sz,ea,pc,lr) in enumerate(rec):
            if k==0 and pc in FN[n] and FN[n][pc]!=9 and sz<=256:
                for l in range(ea>>7,(ea+sz-1>>7)+1): rd.setdefault(l,[]).append((t,(lr&0xffffff)-4))
                if FN[n][pc]==0: sizes[(n[7:],sz)]+=1; single[(n[7:],(ea&127)+sz<=128)]+=1
        for t,(k,sz,ea,pc,lr) in enumerate(rec):
            if k==1:
                q=A.setdefault((n[7:],'%x'%pc,lr>>24),[ea,ea+sz,0,0]); q[0]=min(q[0],ea); q[1]=max(q[1],ea+sz); q[2]+=1; q[3]=max(q[3],sz)
                for l in range(ea>>7,(ea+sz-1>>7)+1):
                    if l in rd:
                        b=[c for u,c in rd[l] if u<t]; a=[c for u,c in rd[l] if u>t]; H[(n[7:],'put %x at %x tag %d size %d'%(ea if ea<0x2000000 else ea>>16<<16,pc,lr>>24,sz),'read before by '+','.join(sorted({'%x'%c for c in b})),'after by '+','.join(sorted({'%x'%c for c in a})))]+=1
    for k,q in sorted(A.items()): print('  puts',k,'%x..%x'%(q[0],q[1]),'n',q[2],'max',q[3])
    for k,c in H.most_common(20): print('  SAME LINE',c,k)
    print('  block sizes',{k:v for k,v in sizes.most_common(24)}); print('  one line only',dict(single))
