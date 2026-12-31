"""words.py: do the 100 words of the part fit every build, does anybody else change them, and which words of the three job programs differ between the builds"""
import json,sys,os,glob; sys.path.insert(0,'@BO3@/build/wf2/attack_models_b'); from ext import Elf,J
B='@BO3@/build/'; P=json.load(open(B+'wf2/attack_models_b/part2/final/part.json')); W=[w for p in P['parts'].values() for w in p['places']]
E={}
for n in ('zm_t33s','zm_t34s','zm_t35s','zm_t34','zm_t35','zm_t34m','zm_t35m'):
    f=B+'patch/%s.elf'%n
    if not os.path.exists(f): f=B+'bo3%s.elf'%n[0:2].replace('zm','zm')+'' if False else f
    if not os.path.exists(f): continue
    E[n]=Elf(f); bad=[w for w in W if E[n].rd(int(w[0],16),4).hex()!=w[1]]; print(n,len(W)-len(bad),'words fit,',len(bad),'do not',bad[:3])
for c in ('all17','all18','all19'):
    f=B+'live/%s.json'%c
    if not os.path.exists(f): continue
    d=json.load(open(f)); T={}
    for k,p in d['parts'].items():
        for w in p['places']: T.setdefault(int(w[0],16),[]).append(k)
    print(c,'parts',len(d['parts']),'places',len(T),'places of mine:',[(w[0],T[int(w[0],16)]) for w in W if int(w[0],16) in T][:5])
r=E['zm_t33s']
for n,e in E.items():
    for j,(a,l) in J.items():
        x,y=r.rd(a,l),e.rd(a,l); D=[a+i for i in range(0,l,4) if x[i:i+4]!=y[i:i+4]]
        if D: print(n,j,len(D),'words differ from zm_t33s:',' '.join('%x'%q for q in D[:12]))
