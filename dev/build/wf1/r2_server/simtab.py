import json,collections,random
J=json.load(open('@BO3@/build/wf1/r2_server/keys.json')); M=0xffffffff
def key(x): return (tuple(x[4]),tuple(x[5]),tuple(x[6]),x[7],x[8],x[3])
for s in ('fire','r20c'):
    a={key(x) for x in J[s+'_main']}; b={key(x) for x in J[s+'_server']}; print(s,'kinds main',len(a),'server',len(b),'both',len(a|b),'models <=6',sum(len(k[0])<=6 for k in a|b),'bones<=96',sum(k[5]<=96 for k in a|b),'<=128',sum(k[5]<=128 for k in a|b))
U=set()
for L in J.values(): U|={key(x) for x in L}
print('all',len(U)); print('same models but other rest:',len(U)-len({k[0] for k in U}))
def h0(k):
    h=sum(k[2])&M
    for x in k[0]: h=(((h<<3)|(h>>29))&M)+x&M
    return h
def sim(seq,sets,ways,shift,mult=0x85ebca6b):
    T=[[] for _ in range(sets)]; miss=0
    for k in seq:
        i=((h0(k)*mult)&M)>>shift&(sets-1); t=T[i]
        if k in t: t.remove(k); t.append(k)
        else:
            miss+=1; t.append(k)
            if len(t)>ways: t.pop(0)
    return miss,max(len(t) for t in T)
seq=[key(x) for x in J['fire_server']+J['fire_main']]*10; seq2=[key(x) for x in J['r20c_server']+J['fire_main']+J['fire_server']+J['r20c_server']]*10
for sets,ways in ((64,1),(32,2),(16,4),(8,8),(8,4),(9,4),(4,8),(1,32),(1,40)):
    if sets==9: continue
    print(sets,ways,[ (sh,sim(seq,sets,ways,sh),sim(seq2,sets,ways,sh)) for sh in (16,20,24)], 'lookups',len(seq),len(seq2))
