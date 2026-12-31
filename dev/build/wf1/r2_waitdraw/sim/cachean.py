import pickle, struct, collections, sys
D='@BO3@/build/wf1/r2_waitdraw/'; sn=sys.argv[1]; LOG=pickle.load(open(D+'sim/out/logs_%s.pkl'%sn,'rb')); T={}
for n,l,x in LOG: T.setdefault(n,[]).append((l,x))
def sim(rs,line,lines,ways):
    sets=lines//ways; C=[[] for _ in range(sets)]; hit=miss=0
    for ea,sz in rs:
        for a in range(ea//line,(ea+sz-1)//line+1):
            s=C[a%sets]
            if a in s: s.remove(a); s.append(a); hit+=1
            else:
                miss+=1; s.append(a)
                if len(s)>ways: s.pop(0)
    return miss
print('%-22s %4s %8s %8s %6s %6s %6s %6s | small gets (<=128): distinct lines, misses with 16/32/64/128 lines of 128 bytes, 4 ways; 32/64 lines of 256; est. saved ms with 64x128'%('job','jobs','ms','wait ms','gets','puts','atom','small'))
for n,q in T.items():
    cyc=sum(x[0] for _,x in q)/3.2e6; w=sum(x[2] for _,x in q)/3.2e6; g=sum(x[3] for _,x in q); p=sum(x[4] for _,x in q); a=sum(x[5] for _,x in q); sm=0; M=[0]*6; dl=0; H=collections.Counter()
    for l,x in q:
        R=[struct.unpack_from('<4I',l,i) for i in range(0,len(l),16)]; rs=[(ea,sz) for k,sz,ea,pc in R if k==0 and sz<=128]; sm+=len(rs); dl+=len({a for ea,sz in rs for a in range(ea>>7,(ea+sz-1>>7)+1)})
        for i,(ln,nl) in enumerate(((128,16),(128,32),(128,64),(128,128),(256,32),(256,64))): M[i]+=sim(rs,ln,nl,4)
        for k,sz,ea,pc in R:
            if k==0: H[sz]+=1
    print('%-22s %4d %8.3f %8.3f %6d %6d %6d %6d | %6d  %s | '%(n,len(q),cyc,w,g,p,a,sm,dl,' '.join('%5d'%v for v in M)), 'saved gets %d'%(sm-M[2]), ' sizes', ' '.join('%d:%d'%v for v in H.most_common(8)))
