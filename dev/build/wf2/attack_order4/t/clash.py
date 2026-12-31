import json,glob,os,sys
W='@BO3@/build/wf2/'; M=json.load(open(W+'attack_order4/final/part.json'))
def words(d):
    R={}
    for n,p in (d.get('parts') or {}).items() if isinstance(d.get('parts'),dict) else []:
        for x in p.get('places',[]):
            try: R[int(str(x[0]),16)]=(n,x[1:3])
            except Exception: pass
        for k in ('words','data'):
            v=p.get(k); 
            if isinstance(v,dict):
                for a,y in v.items():
                    try: R[int(a,16)]=(n,y)
                    except Exception: pass
    return R
A=words(M); print('mine',len(A)); S=set(A); n=0; F=set()
for pat in ('*/part.json','*/*/part.json','*/*/*/part.json','*/*/*/*/part.json','*/part*.json','*/*/part*.json','*/live*.json','*/*/live*.json'): F|={f.replace('\\','/') for f in glob.glob(W+pat)}
F|={f.replace('\\','/') for f in glob.glob('@BO3@/build/wf1/*/part*.json')+glob.glob('@BO3@/build/wf1/*/*/part*.json')}
for f in sorted(F):
    if '/order/' in f or '/attack_order' in f: continue
    try: d=json.load(open(f,encoding='utf8'))
    except Exception as e: continue
    if not isinstance(d,dict): continue
    n+=1; B=words(d); C=S&set(B)
    lim=[a for a in B if a in (0x1b7e508,0x2552460)]; inj=[a for a in B if 0xb81e80<=a<0xba24e0]; sk=[a for a in B if 0xbde180<=a<0xbe12c0]
    if C or inj or sk: print(f[len('@BO3@/build/'):],'words',len(B),'SHARED' if C else 'no word shared',['%x'%x for x in sorted(C)][:6],'in r_draw_lit',len(inj),['%x'%(a-0xb81e80) for a in sorted(inj)][:4],'in r_model_skin',len(sk))
print('files',n)
