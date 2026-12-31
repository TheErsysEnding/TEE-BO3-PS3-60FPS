"""benchab.py rounds "name=command,command" ...: the four phases of bench.py (standing, shooting, walking, looking around) with switches changed every two seconds in balanced order in the same match.
Tells small differences apart that get lost between two matches (there the average moves by about 1 FPS)."""
import sys,re; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']; sys.stdout.reconfigure(encoding='utf8',errors='replace',line_buffering=True)
from remote import send; from ps3 import *; import phases
R=int(A[0]); V=[(a.split('=',1)[0],a.split('=',1)[1].replace(',','; ')) for a in A[1:]]; k=len(V)
ACT=[('stehen',['wait 2000']*2),('schiessen',['pad 100 0800; wait 700; pad 100 0800; wait 900']*2),('laufen',['pad 500 0 128 0; pad 500 0 128 255; pad 500 0 0 128; pad 500 0 255 128']*2),('umsehen',['pad 2500 0 128 128 190 128','pad 2500 0 128 128 66 128'])]
f=ftp(); D={a:{n:[] for n,_ in V} for a,_ in ACT}
try:
    for r in range(R):
        for a,W in ACT:
            for x in range(1):
                o=(V if r%2==0 else V[::-1]); c=phases.HOME+'; wait 600; '
                for q in range(2):
                    for i,(n,s) in enumerate(o if q==0 else o[::-1]): c+='%s; wait 250; mark v; %s; mark w; '%(s,W[i%2])
                assert len(c)<3900,len(c); t=send(f,c+V[0][1]+'; where',60,1.5,2*k*(2.8 if a=='umsehen' else 2.3)+1); M=[(int(m[1]),int(m[2])) for m in re.finditer(r'mark [vw] n=(\d+) t=(\d+)',t)]; h=re.search(r'health (\S+)',t)
                if len(M)!=4*k or not h or h[1].startswith('0000'): print('unvollstaendig oder tot',a,len(M),t[-160:]); sys.exit(1)
                j=0
                for q in range(2):
                    for n,s in (o if q==0 else o[::-1]): (c0,t0),(c1,t1)=M[j],M[j+1]; j+=2; D[a][n].append((t1-t0)/max(1,c1-c0))
        print('Runde %d'%(r+1),'  '.join('%s '%a+' '.join('%.1f'%(sum(D[a][n][-2:])/2) for n,_ in V) for a,_ in ACT))
finally: send(f,V[0][1],10,1); f.quit()
b=V[0][0]; st=lambda d:(sum(d)/len(d),(sum((x-sum(d)/len(d))**2 for x in d)/max(1,len(d)-1)/len(d))**.5); pair=lambda a,n:[(D[a][n][i]+D[a][n][i+1]-D[a][b][i]-D[a][b][i+1])/2 for i in range(0,len(D[a][n]),2)]
for n,_ in V:
    al=[x for a,_ in ACT for x in pair(a,n)]; m,s=st(al); g=[x for a,_ in ACT for x in D[a][n]]; print('%-10s %.2f ms = %.1f FPS  Unterschied %+.2f +- %.2f ms   '%(n,sum(g)/len(g),1000*len(g)/sum(g),m,s)+'  '.join('%s %+.2f +- %.2f'%((a,)+st(pair(a,n))) for a,_ in ACT))
