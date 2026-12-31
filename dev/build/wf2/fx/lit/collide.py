"""collide.py: do my changed words (lit/pc/part) stand in any other part file of the agents, or does another part change words of the two drawing functions 17038..181b8 of r_draw_lit?"""
import json,glob,collections
MY={}
for f in ('part','part_marks'):
    J=json.load(open('@BO3@/build/wf2/fx/lit/pc/part/%s.json'%f))
    for v in J['parts'].values():
        for p in v['places']: MY[int(p[0],16)]=p
print(len(MY),'words, from %x to %x'%(min(a for a in MY if a>0xb00000),max(MY)))
hit=collections.defaultdict(list); n=0
for f in sorted(glob.glob('@BO3@/build/wf2/**/*.json',recursive=True)+glob.glob('@BO3@/build/wf1/**/*.json',recursive=True)+glob.glob('@BO3@/src/layout/*.json')):
    f=f.replace('\\','/')
    if '/fx/lit/' in f: continue
    try: J=json.load(open(f,encoding='utf8'))
    except Exception: continue
    if not isinstance(J,dict) or not isinstance(J.get('parts'),dict): continue
    n+=1
    for k,v in J['parts'].items():
        PL=v.get('places') if isinstance(v,dict) else None
        if not isinstance(PL,list): continue
        for p in PL:
            try: a=int(p[0],16); m=max(1,len(p[1])//8)
            except Exception: continue
            for x in MY:
                if a<=x<a+4*m: hit[f].append((k,'%x'%x,p[2][:20]))
            if 0xb98eb8<=a<0xb9a038 and a not in MY: hit[f].append((k,'near %x'%a,p[2][:20]))
print(n,'part files with places'); [print(f,h[:6],len(h)) for f,h in hit.items()]
