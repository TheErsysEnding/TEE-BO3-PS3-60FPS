"""How fast do the textures of a new place arrive, with and without the pause after failed loads?  texcheck.py [rounds]
Jumps between two places and counts the texture parts in memory (bits from 1c94300) some seconds long; also what the first and the last state have in common."""
import sys,re; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import backoff,ldfile,scantest
P=('tp 857 -5331 128 0 0','tp 857 -5331 128 0 180'); T=(300,300,400,1000,2000)
def bits(t): return [[int(x,16) for x in m.split()] for m in re.findall(r'^[0-9a-f]{8}: ([0-9a-f ]*)$',t,re.M)]
def run(f,w):
    c='%s; %s; wait 6000; %s; '%(w,P[0],P[1])+''.join('wait %d; r32 1c94300 240; r32 1c946c0 240; '%t for t in T); a=send(f,c,60,12); L=bits(a); n=len(L)//len(T); return [sum(L[i*n:(i+1)*n],[]) for i in range(len(T))]
if __name__=='__main__':
    f=ftp(); b,s=scantest.make(100); ldfile.load(f,[(scantest.W,bytes(64)),(scantest.AT,b)]); E={}
    for r in range(int(A[0]) if A else 2):
        for n,w in (('ohne',backoff.OFF),('Pause',backoff.on(s))) if r%2==0 else (('Pause',backoff.on(s)),('ohne',backoff.OFF)):
            X=run(f,w); E.setdefault(n,[]).append(X[-1]); print('%-6s Teile im Speicher nach 0,3/0,6/1/2/4 s:'%n,[sum(bin(x).count('1') for x in v) for v in X],' neu gegen den Anfang:',[sum(bin(x&~y).count('1') for x,y in zip(v,X[0])) for v in X])
    a,b=E['ohne'][-1],E['Pause'][-1]; print('am Ende verschieden: nur ohne %d, nur mit Pause %d'%(sum(bin(x&~y).count('1') for x,y in zip(a,b)),sum(bin(y&~x).count('1') for x,y in zip(a,b)))); send(f,backoff.OFF,20,2); f.quit()
