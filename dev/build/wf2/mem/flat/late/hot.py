"""hot.py: instructions with the most lost cycles (late.txt + prof.txt) and the sum of cycles behind jumps"""
import re,sys
P={int(a,16):int(b) for a,b in (l.split() for l in open('prof.txt'))}; I=[]
for l in open('late.txt',encoding='utf8',errors='replace'):
    m=re.match(r'\s*([0-9a-f]+):\t([0-9a-f ]+)\t(.*)',l)
    if m: I.append((int(m[1],16),m[3].strip()))
R=sorted(((P.get(a,0),a,t) for a,t in I),reverse=True); T=sum(P.values()); print('cycles',T)
for c,a,t in R[:int(sys.argv[1]) if len(sys.argv)>1 else 30]: print('%6d %4.1f %% %05x %s'%(c,100*c/T,a,t[:70]))
