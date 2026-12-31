# small associative memories with FIFO or LRU replacement; block = all missing lines at once; 'one' = blocks above 128 bytes...
import pickle, sys, collections
sys.path.insert(0,'@BO3@/build/wf1/spe_draw/t'); from shape import FN, D
def run(L,N,ways,lru,mx=256,hsh=lambda l:l):
    R={}; ns=N//ways
    for n,nr,rec,x in L:
        if n not in FN: continue
        q=R.setdefault(n,collections.Counter()); T=[[] for _ in range(ns)]
        for k,sz,ea,pc,lr in rec:
            if k==0:
                f=FN[n].get(pc)
                if f is None or f==9: continue
                q['calls']+=1
                if sz>mx: q['wait']+=1; continue
                m=0
                for l in range(ea>>7,(ea+sz-1>>7)+1):
                    s=T[hsh(l)%ns]
                    if l in s:
                        if lru: s.remove(l); s.append(l)
                    else:
                        m+=1; s.append(l)
                        if len(s)>ways: s.pop(0)
                q['lines']+=m; q['wait']+=m>0
            elif k==1:
                for l in range(ea>>7,(ea+max(sz,1)-1>>7)+1):
                    s=T[hsh(l)%ns]
                    if l in s: s.remove(l)
            elif k in(2,3):
                for s in T: s.clear()
    return R
if __name__=='__main__':
    for sn in ('fire','r20c'):
        L=pickle.load(open(D+'sim/out/dl_%s.pkl'%sn,'rb')); print(sn)
        for N,w,lru in ((16,16,1),(16,16,0),(16,4,1),(16,4,0),(24,4,0),(24,24,0),(32,4,0),(32,4,1),(32,32,0),(48,4,0),(64,4,0)):
            R=run(L,N,w,lru); print('  %3d lines %2d ways %s'%(N,w,'LRU ' if lru else 'FIFO'),'  '.join('%s %d'%(n[7:],q['wait']) for n,q in sorted(R.items())),' sum %d'%sum(q['wait'] for q in R.values()))
        for h,nm in ((lambda l:l^l>>5,'l^l>>5'),(lambda l:l^l>>2,'l^l>>2'),(lambda l:l^l>>3^l>>7,'l^l>>3^l>>7')):
            R=run(L,16,4,0,256,h); print('   16/4 FIFO index',nm,' sum %d'%sum(q['wait'] for q in R.values()),'  '.join('%s %d'%(n[7:],q['wait']) for n,q in sorted(R.items())))
