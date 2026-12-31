"""places.py: which part files of the project use the code place, the work memory or the changed word of the lamp part"""
import json, os, glob
ROOT='@BO3@/build/'; R=[]; n=0; at,wk,ze=0xdbe000,0x2c9c000,3968; L=6856
def places(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='places' and isinstance(v,list):
                for p in v:
                    if isinstance(p,list) and p and isinstance(p[0],str):
                        try: yield int(p[0],16)
                        except ValueError: pass
            else: yield from places(v)
    elif isinstance(o,list):
        for v in o: yield from places(v)
def h(x):
    try: return int(str(x),16)
    except ValueError: return 0
for f in glob.glob(ROOT+'**/*.json',recursive=True):
    if os.path.getsize(f)>3000000: continue
    try: J=json.load(open(f,encoding='utf8'))
    except Exception: continue
    n+=1; pl=[p for p in places(J) if 0x3dc0dc<=p<0x3dc1c4]; a=h(J.get('at',0)) if isinstance(J,dict) else 0; w=h(J.get('work',0)) if isinstance(J,dict) else 0; z=0
    if isinstance(J,dict) and isinstance(J.get('parts'),dict): z=sum(q.get('zero',0)+127&~127 for q in J['parts'].values() if isinstance(q,dict) and isinstance(q.get('zero',0),int))
    s=f.replace(os.sep,'/')[len(ROOT):]
    if pl or 0xdbc000<=a<at+L or (w and w<wk+ze and w+max(z,4)>wk): R.append('%-60s at %6x work %7x..%7x words in the lamp function: %s'%(s,a,w,w+z,' '.join('%x'%p for p in pl)))
print(n,'files'); print('\n'.join(sorted(R)))
