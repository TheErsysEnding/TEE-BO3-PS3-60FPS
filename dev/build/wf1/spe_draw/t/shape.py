# waits that stay with a direct mapped memory of N lines; a block fetches all its missing lines at once (one wait); flush at atomics, puts drop their lines
import pickle, sys, collections
D='@BO3@/build/wf1/spe_draw/'
FN={'r_draw_lit':{0x20e78:1,0x21048:4,0x210e0:8,0x21920:0,0x21750:9},'r_draw_depth':{0x168d8:1,0x16aa8:4,0x16b40:8,0x17380:0,0x171b0:9},'r_draw_lit_bsp':{0x13108:1,0x132d8:4,0x13370:8,0x13bb0:0,0x139e0:9},'r_draw_lit_static_model':{0x142d0:1,0x144a0:4,0x14538:8,0x14d78:0,0x14ba8:9}}
def run(L,N,mx,flush=True,ways=1):
    R={}
    for n,nr,rec,x in L:
        if n not in FN: continue
        q=R.setdefault(n,collections.Counter()); T={}
        def look(l):
            s=T.setdefault(l&(N//ways-1),[]); 
            if l in s: s.remove(l); s.append(l); return True
            s.append(l); 
            if len(s)>ways: s.pop(0)
            return False
        for k,sz,ea,pc,lr in rec:
            if k==0:
                f=FN[n].get(pc)
                if f is None or f==9: q['other']+=1; continue
                q['calls']+=1
                if sz>mx: q['big']+=1; q['wait']+=1; continue
                m=sum(not look(l) for l in range(ea>>7,(ea+sz-1>>7)+1)); q['lines']+=m; q['wait']+=m>0; q['multi']+=m>1
            elif k==1:
                for l in range(ea>>7,(ea+max(sz,1)-1>>7)+1):
                    s=T.get(l&(N//ways-1),[])
                    if l in s: s.remove(l); q['drop']+=1
            elif k in(2,3) and flush: q['flush']+=1; T.clear()
    return R
if __name__=='__main__':
    for sn in ('fire','r20c'):
        L=pickle.load(open(D+'sim/out/dl_%s.pkl'%sn,'rb')); print(sn)
        for N,mx,w in ((16,256,1),(32,256,1),(64,256,1),(64,528,1),(128,528,1),(16,256,16),(32,256,2),(64,256,2),(64,256,4)):
            R=run(L,N,mx,True,w); print('  %3d lines %2d ways max %d: '%(N,w,mx),'  '.join('%s %d->%d (lines %d, big %d, multi %d)'%(n[7:],q['calls'],q['wait'],q['lines'],q['big'],q['multi']) for n,q in sorted(R.items())),' sum %d'%sum(q['wait'] for q in R.values()))
        R=run(L,64,528,False); print('   without flush 64/528:','  '.join('%s %d->%d'%(n[7:],q['calls'],q['wait']) for n,q in sorted(R.items())))
        print('   flushes', {n[7:]:q['flush'] for n,q in run(L,64,528).items()},'drops',{n[7:]:q['drop'] for n,q in run(L,64,528).items()})
