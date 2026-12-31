"""t6.py snap parts..: what our parts spend their time with (model), and the dearest instructions"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, cmpsv, numpy as np
snap=sys.argv[1]; m=sv.mk(snap); m.costs('game'); m.option('mode',2); m.option('coldcache'); MS=3192e3; W=collections.defaultdict(collections.Counter); H=collections.defaultdict(collections.Counter)
P=sv.PJ['parts']; R=[(int(q['at'],16),q['size'],n) for n,q in P.items() if q.get('at')]; want=sys.argv[2:]
names=['issue','latency','load','unit','jump','wrong','text','L2','memory','page','LHS','TLB','sync','agen','compare']
for n,r in cmpsv.steps(m,snap):
    if not n.startswith('server frame'): m.clearprofile(); continue
    A=m.profile().A; m.clearprofile()
    for a,s,nn in R:
        if not any(w in nn for w in want): continue
        q=A[(A['a']>=a)&(A['a']<a+s)]
        for k,v in zip(names,q['w'].sum(0)): W[nn][k]+=float(v)/MS
        W[nn]['instr']+=int(q['n'].sum()); W[nn]['total']+=float(q['c'].sum())/MS
        for x in q: H[nn][int(x['a'])]+=float(x['c'])/MS
for n,c in W.items():
    print(n,'%.3f ms %d instr:'%(c['total'],c['instr']),' '.join('%s %.3f'%(k,v) for k,v in c.most_common() if k not in('instr','total') and v>.004))
    a0=int(P[n]['at'],16); S={(int(v,16) if isinstance(v,str) else v):k for k,v in P[n]['sym'].items() if not k.startswith(('.L','L'))}; K=sorted(S); G=collections.Counter()
    for a,v in H[n].items():
        i=[k for k in K if k<=a]; G[S[i[-1]] if i else '?']+=v
    print('    ',' '.join('%s %.3f'%(k,v) for k,v in G.most_common(24)))
    print('    hot',' '.join('%x %.3f'%(a,v) for a,v in H[n].most_common(24)))
