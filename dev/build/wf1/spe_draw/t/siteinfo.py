import pickle, sys, collections, json; sys.path[:0]=['@BO3@/build/wf1/spe_draw','@BO3@/build/wf1/spe_draw/t']; from shape import FN, D
K={p:{int(x,16) for x in v} for p,v in json.load(open(D+'t/pick.json')).items()}; F={p:{int(x) for x in v} for p,v in json.load(open(D+'t/forb.json')).items()}
R={}
for sn in ('fire','r20c'):
    for n,nr,rec,x in pickle.load(open(D+'sim/out/dl_%s.pkl'%sn,'rb')):
        if n not in FN: continue
        for k,sz,ea,pc,lr in rec:
            c=(lr&0xffffff)-4
            if k==0 and pc in FN[n] and c in K[n]:
                q=R.setdefault((n,c),[FN[n][pc],set(),0,collections.Counter()]); q[1].add(ea>>16); q[2]+=1; q[3][sz]+=1
for (n,c),q in sorted(R.items()):
    P=sorted(q[1]); G=[]
    for x in P:
        if G and x-G[-1][1]<=8: G[-1][1]=x
        else: G.append([x,x])
    print('%-24s %6x %s n %5d sizes %s areas %s%s'%(n,c,{0:'block',1:'get1',4:'get4',8:'get8'}[q[0]],q[2],[k for k,_ in q[3].most_common(4)],' '.join('%x0000..%xffff'%(a,b) if a!=b else '%x0000'%a for a,b in G[:12]),'  WORD OF ANOTHER PART' if c in F[n] else ''))
