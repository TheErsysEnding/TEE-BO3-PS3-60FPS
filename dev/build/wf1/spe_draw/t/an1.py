import pickle, collections, struct, hashlib
D='@BO3@/build/wf1/spe_draw/sim/out/fp_%s.pkl'
X={}
for sn in ('fire','r20c'):
    t,R=pickle.load(open(D%sn,'rb')); w=lambda b,o: struct.unpack_from('>I',b,o)[0]
    n=0; used=[]; jobs=collections.Counter()
    for j,v,p in R:
        jobs[j]+=1; key=w(v,0x18); nq=len(p)>>4; i=(key>>7^key>>17)&511; k=t[i]
        if nq<30 or nq>400: c='size'
        elif k==2: c='not worth'
        else: c='do'; used.append((key,p,v[0x71]&0xc1,v[0x50:0x54]))
        n+=1
    C=collections.Counter()
    for j,v,p in R:
        key=w(v,0x18); nq=len(p)>>4; k=t[(key>>7^key>>17)&511]; C['size' if nq<30 or nq>400 else 'notworth' if k==2 else 'do']+=1
    print(sn,len(R),'programs',dict(C),'templates',len({w(v,0x18) for j,v,p in R}),'distinct do',len(set(used)),'distinct templates do',len({u[0] for u in used}),'avg size do',sum(len(u[1]) for u in used)/max(1,len(used))/16,'all sizes',sum(len(p) for j,v,p in R)/16/len(R)); X[sn]=(set(used),{(w(v,0x18),p) for j,v,p in R})
a,b=X['fire'],X['r20c']; print('same shortened inputs in both pictures',len(a[0]&b[0]),'of',len(a[0]),len(b[0]),'| all programs same',len(a[1]&b[1]),'of',len(a[1]),len(b[1]))
ka={u[0] for u in a[0]}; kb={u[0] for u in b[0]}; print('templates in both',len(ka&kb)); same=[u for u in a[0] if u[0] in kb]; print('programs of shared templates',len(same),'of them equal',len(a[0]&b[0]))
