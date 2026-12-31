"""pairs.py rec stat.json: pairs the lit draws of rigid scene models (step 15) with their own depth draws (step 12): what would the count of the own depth draw save, what the exact knowledge at the end"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from hid import *
rec,js=sys.argv[1:3]; m,L,eye=table(rec,js); W=lambda d: d.t['vp24']*d.t['vpinst']/4e6 if d.t else 0
Dp=collections.defaultdict(list)
for d in L:
    if d.step==12 and d.k=='MODEL': Dp[(d.obj,d.G.get(0x181c),tuple(d.R))].append(d)
print('depth draws of models',sum(len(v) for v in Dp.values()),'keys',len(Dp))
tot=own=fin=0; no=0; n=collections.Counter(); miss=[]
for d in L:
    if d.step==15 and d.k=='MODEL' and d.t:
        q=Dp.get((d.obj,d.G.get(0x181c),tuple(d.R))); w=W(d); tot+=w; n['all']+=1
        if d.t['visible']==0: fin+=w; n['final']+=1
        if not q: no+=1; miss.append(d); continue
        if max(x.t['visible'] for x in q)==0: own+=w; n['own']+=1; n['own but visible']+=d.t['visible']>0
print('lit model draws',n,'without a depth draw',no,'| work %.3f ms, own count 0: %.3f ms, nothing visible in the lit step: %.3f ms'%(tot,own,fin))
for d in miss[:10]: print('  no pair: lit',d.no,d.obj,hex(d.G.get(0x181c)),d.R[:2],d.t['vp24'],d.t['visible'])
