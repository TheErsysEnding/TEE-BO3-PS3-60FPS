import sys, pickle; sys.path.insert(0,'@BO3@/build/wf1/spe_draw/sim')
D='@BO3@/build/wf1/spe_draw/'
def sim(R, lines, ways, mx, lru=True, hashed=False):
    sets=lines//ways; C=[[] for _ in range(sets)]; ptr=[0]*sets; wait=0
    for k,sz,ea,pc,lr in R:
        if k in (2,3): C=[[] for _ in range(sets)]; continue
        if k==1:
            for a in range(ea>>7,(ea+sz-1>>7)+1):
                s=C[(a ^ (a>>5) if hashed else a)%sets]
                if a in s: s[s.index(a)]=-1
            continue
        if k!=0: continue
        if sz>mx: wait+=1; continue
        m=0
        for a in range(ea>>7,(ea+sz-1>>7)+1):
            i=(a ^ (a>>5) if hashed else a)%sets; s=C[i]
            if a in s:
                if lru: s.remove(a); s.append(a)
            else:
                m=1
                if lru:
                    if len(s)>=ways: s.pop(0)
                    s.append(a)
                else:
                    if len(s)<ways: s.append(a)
                    else: s[ptr[i]]=a; ptr[i]=(ptr[i]+1)%ways
        wait+=m
    return wait
for sn in ('fire',):
    L=pickle.load(open(D+'sim/out/dl_%s.pkl'%sn,'rb'))
    for n in ('r_draw_depth','r_draw_lit','r_draw_lit_bsp','r_draw_lit_static_model'):
        q=[x[2] for x in L if x[0]==n]; g=sum(1 for R in q for r in R if r[0]==0); print(n,'gets',g)
        for ln,w in ((8,8),(12,12),(16,16),(24,24),(32,32),(64,64),(16,4),(32,4),(64,4),(64,1),(32,1),(16,1)):
            print('   %2d lines %2d ways: '%(ln,w),' '.join('%s max %4d: %5d'%(t,mx,sum(sim(R,ln,w,mx,lru) for R in q)) for lru,t in ((True,'LRU'),(False,'FIFO')) for mx in (128,256,576)))
