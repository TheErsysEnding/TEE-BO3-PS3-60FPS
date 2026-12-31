"""hid.py rec stat.json step: groups the draws of a lit step by object (matrix or bones) and shows how much vertex work belongs to objects / draws without a visible pixel"""
import sys, json, hashlib, numpy as np, collections
sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from seq12 import *
def key(d,k):
    if k=='SKIN': return hashlib.md5(d.C[:3].tobytes()).hexdigest()[:8]
    return hashlib.md5(d.C[376:380].tobytes()).hexdigest()[:8]
def table(rec,js):
    m,O=load(rec); J=json.load(open(js)); C=J['cols']; T={(d[1],d[2]):dict(zip(C,d)) for d in J['draws']}; L=[d for d in O if isinstance(d,D)]; e=[d for d in L if d.step==12][0]; eye=-f32(e.C[379])[:3]
    for d in L: d.t=T.get((d.step,d.no)); d.k=kind(d,eye); d.obj=key(d,d.k)
    return m,L,eye
if __name__=='__main__':
    m,L,eye=table(sys.argv[1],sys.argv[2]); W=lambda d: (d.t['vprun'] if 'vprun' in d.t else d.t['vp24']*d.t['vpinst'])
    for st in [int(x) for x in sys.argv[3].split(',')]:
        S=[d for d in L if d.step==st and d.t and not d.t['skipped']]; tot=sum(W(d) for d in S); print('step',st,'draws',len(S),'vertex work',tot,'= %.3f ms (instructions / 8 / 500 MHz)'%(tot/8/5e5))
        for k in sorted(set(d.k for d in S)):
            Q=[d for d in S if d.k==k]; G=collections.defaultdict(list); [G[d.obj].append(d) for d in Q]
            w=sum(W(d) for d in Q); h=sum(W(d) for d in Q if d.t['visible']==0); r=sum(W(d) for d in Q if d.t['raster']==0); go=[g for g in G.values() if sum(d.t['visible'] for d in g)==0]; ho=sum(W(d) for g in go for d in g)
            print('  %-6s draws %4d objects %3d work %.3f ms | draws without a visible pixel %4d = %.3f ms (without any pixel %d = %.3f ms) | objects without a visible pixel %d = %.3f ms (%d draws)'%(k,len(Q),len(G),w/4e6,sum(d.t['visible']==0 for d in Q),h/4e6,sum(d.t['raster']==0 for d in Q),r/4e6,len(go),ho/4e6,sum(len(g) for g in go)))
