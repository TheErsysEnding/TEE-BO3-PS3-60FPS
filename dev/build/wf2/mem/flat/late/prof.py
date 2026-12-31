"""prof.py [n]: cycles per source line of late.c (prof.txt of lsim, late.txt of the compiler), and per way (label)"""
import re,sys,collections
P={int(a,16):int(b) for a,b in (l.split() for l in open('prof.txt'))}; C=collections.Counter(); N=collections.Counter(); ln=None
for l in open('late.txt',encoding='utf8',errors='replace'):
    m=re.search(r'(?:^|/)([\w.]+\.[cs]):(\d+)',l)
    if m and not re.match(r'\s*[0-9a-f]+:',l): ln=(m[1],int(m[2])); continue
    m=re.match(r'\s*([0-9a-f]+):\t',l)
    if m:
        a=int(m[1],16)
        if a in P: C[ln]+=P[a]; N[ln]+=1
T=sum(P.values()); src={f:open(f,encoding='utf8').read().split('\n') for f in {k[0] for k in C if k} if f.endswith('.c')}
print('cycles',T)
for k,v in C.most_common(int(sys.argv[1]) if len(sys.argv)>1 else 30): print('%5.1f %% %9d  %s:%d  %s'%(100*v/T,v,k[0],k[1],src.get(k[0],['']*9999)[k[1]-1].strip()[:150]))
