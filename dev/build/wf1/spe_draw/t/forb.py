# all places of the other parts that lie in my five images: build/live/all19.json, every part.json / live.json under build/wf2 and build/live
import json, os, re, collections
IM={'r_shaderpatch_ps3':(0xbe8680,32672),'r_draw_depth':(0xbc8280,89856),'r_draw_lit':(0xb81e80,132704),'r_draw_lit_bsp':(0xba2500,75056),'r_draw_lit_static_model':(0xbb4a80,79856)}
R=collections.defaultdict(dict)
def walk(o,f):
    if isinstance(o,dict):
        for k,v in o.items(): walk(v,f)
    elif isinstance(o,list):
        if len(o)>=3 and all(isinstance(x,str) for x in o[:3]) and re.fullmatch(r'(0x)?[0-9a-f]{5,7}',o[0]):
            a=int(o[0],16)
            for n,(b,s) in IM.items():
                if b<=a<b+s: R[n].setdefault(a-b+0x4000,set()).add(f)
        for v in o: walk(v,f)
N=0
for root in ('build/live','build/wf2','build/wf1'):
    for d,_,fs in os.walk(root):
        if 'spe_draw' in d: continue
        for f in fs:
            if f.endswith('.json') and os.path.getsize(os.path.join(d,f))<3000000:
                try: walk(json.load(open(os.path.join(d,f),encoding='utf8')),os.path.join(d,f).replace(os.sep,'/')); N+=1
                except Exception as e: pass
print(N,'files'); out={}
for n,q in R.items():
    F=collections.Counter(f for v in q.values() for f in v); print(n,len(q),'words, LS %x..%x'%(min(q),max(q))); [print('    ',k,v) for k,v in F.most_common(14)]
    out[n]=sorted(q)
json.dump(out,open('build/wf1/spe_draw/t/forb.json','w'))
