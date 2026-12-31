"""places.py : which part files (all19 and the parts of tonight) touch the places / memory of rep and post2"""
import json,glob,os,sys,re
W=[0x3e57f0,0x3e57f4,0x3ceb78,0x3ceb7c,0x3d5470]
rng=[(0xd93000,0xd93400,'rep live code'),(0x2c9e580,0x2c9e590,'rep work'),(0xd5e000,0xd5f400,'post2 code'),(0x2c9ea00,0x2c9eb00,'post2 work')]
def walk(o,path=''):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,path+'/'+str(k)); yield (path,k)
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from walk(v,path+'[%d]'%i)
    else: yield (path,o)
def num(x):
    if isinstance(x,int): return x
    if isinstance(x,str) and re.fullmatch(r'(0x)?[0-9a-fA-F]{5,8}',x): return int(x,16)
F=[f for f in glob.glob('build/wf2/**/*.json',recursive=True)+glob.glob('build/live/*.json')+glob.glob('build/wf1/**/part*.json',recursive=True)+glob.glob('build/wf1/**/live*.json',recursive=True)]
n=0
for f in F:
    if os.path.getsize(f)>3000000: continue
    try: J=json.load(open(f,encoding='utf8'))
    except Exception as e: continue
    n+=1; hit=set()
    for p,x in walk(J):
        a=num(x)
        if a is None: continue
        if a in W: hit.add('%x'%a)
        for lo,hi,nm in rng:
            if lo<=a<hi: hit.add('%s %x'%(nm,a))
    if hit: print(f.replace('\\','/'),sorted(hit)[:10])
print(n,'files read')
