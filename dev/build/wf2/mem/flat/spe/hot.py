"""hot.py [n]: the instructions that take the most cycles (waiting for a value, missed branches), prof.txt of sim, with a count of how often each one runs"""
import re,sys
P={}; 
for l in open('prof.txt'): a,b=l.split()[:2]; P[int(a,16)]=int(b)
T=sum(P.values()); L=[l.rstrip('\n') for l in open('flat.txt',encoding='utf8',errors='replace')]; D={}; ln=''
for l in L:
    m=re.search(r'/flat\.c:(\d+)',l)
    if m and not re.match(r'\s*[0-9a-f]+:',l): ln=m[1]; continue
    m=re.match(r'\s*([0-9a-f]+):\t[0-9a-f ]+\t(.*)',l)
    if m: D[int(m[1],16)]=(ln,m[2])
for a,v in sorted(P.items(),key=lambda z:-z[1])[:int(sys.argv[1]) if len(sys.argv)>1 else 40]: print('%5.1f %% %8d %x  %s  %s'%(100*v/T,v,a,*D.get(a,('?','?'))))
print(T)
