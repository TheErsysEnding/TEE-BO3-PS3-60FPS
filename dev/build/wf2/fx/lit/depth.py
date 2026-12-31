"""depth.py: deepest possible stack of r_draw_lit out of the code: frames (stqd/ai $1, a $1 with il/ila constant) along the calls; indirect calls go to every function whose address stands in a table"""
import re,sys,collections
I={}
for l in open('@BO3@/build/spe/r_draw_lit.txt',encoding='utf8',errors='replace'):
    m=re.match(r'\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} ){4})\s*(\S+)\s*(.*?)\s*(?:#.*)?$',l)
    if m and int(m[1],16)<0x1fccc: I[int(m[1],16)]=(int(m[2].replace(' ',''),16),m[3],m[4].replace('\t',' '))
T=sorted({int(o.split(',')[1],16) for w,n,o in I.values() if n=='brsl'}|{0x1d348-0x4000,0x1eb70-0x4000,0x1d790-0x4000,0x1aa78-0x4000,0x1e118-0x4000,0x1b038-0x4000,0x1c1b8-0x4000,0x1b850-0x4000,0x1a298-0x4000,0x1cb90-0x4000}|{0x1258,0x1c468,0})
import bisect
def fn(a): return T[bisect.bisect_right(T,a)-1]
F={}; C=collections.defaultdict(set); IND=collections.defaultdict(int)
for f in T:
    k={}; e=T[T.index(f)+1] if f!=T[-1] else 0x1fccc; fr=0
    for a in range(f,e,4):
        if a not in I: continue
        w,n,o=I[a]; r=o.split(',')
        if n in ('il','ila') and '(' not in o: k[r[0]]=int(r[1],0)
        if n=='ai' and r[0]=='$1' and r[1]=='$1' and int(r[2])<0: fr=max(fr,-int(r[2]))
        if n=='a' and r[0]=='$1' and '$1' in r[1:]:
            q=[x for x in r[1:] if x!='$1'][0]
            if k.get(q,0)<0: fr=max(fr,-k[q])
        if n=='brsl': C[f].add(int(r[1],16))
        if n=='br' and int(r[0],16) in T: C[f].add(int(r[0],16))
        if n=='bisl': IND[f]+=1
    F[f]=fr
tab=[t for t in T if t in {x-0x4000 for x in (0x1d348,0x1eb70,0x1d790,0x1aa78,0x1e118,0x1b038,0x1c1b8,0x1b850,0x1a298,0x1cb90)}]
memo={}; LOOP=set()
def deep(f,seen=()):
    if f in seen: LOOP.add((seen[-1],f)); return 0,()
    if f in memo: return memo[f]
    b=(0,())
    for c in C[f]:
        d=deep(c,seen+(f,)); b=max(b,d,key=lambda q:q[0])
    if f in DISP and f!=0:
        for c in tab: b=max(b,deep(c,seen+(f,)),key=lambda q:q[0])
    memo[f]=(F[f]+b[0],(f,)+b[1]); return memo[f]
DISP=[f for f in T if any(I[a][1]=='lqr' and I[a][2].split(',')[1] in ('0x200c0',) for a in range(f,(T[T.index(f)+1] if f!=T[-1] else 0x1fccc),4) if a in I) or any(I[a][1]=='ila' and I[a][2].endswith(',147648') for a in range(f,(T[T.index(f)+1] if f!=T[-1] else 0x1fccc),4) if a in I)]
print('functions',len(T),'dispatcher',[hex(x) for x in DISP],'indirect calls in',{hex(k):v for k,v in IND.items()})
d=deep(0); print('from the start: %d bytes -> deepest %x'%(d[0],0x3ffd0-d[0]),[hex(x) for x in d[1]])
print('calls back into a running function (depth counted once):',[(hex(a),hex(b)) for a,b in LOOP])
for f in (0x17038,0x17850,0x16298): d=deep(f); print(hex(f),'frame',F[f],'with calls',d[0],[hex(x) for x in d[1]])
