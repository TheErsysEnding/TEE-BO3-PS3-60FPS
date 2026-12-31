"""Reads pixel programs from the memory of the graphics chip and prints them: fpread.py offset[:words] ..."""
import sys,struct,re; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import fpdis
f=ftp()
for a in A:
    a,n=(a.split(':')+['256'])[:2]; o=int(a,16); n=int(n); b=b''; q=0
    while q<n: k=min(256,n-q); t=send(f,'r32 %x %d'%(0xc0000000+o+4*q,k),20,2); b+=b''.join(struct.pack('>I',int(x,16)) for m in re.finditer(r'^[0-9a-f]{8}: ([0-9a-f ]*)$',t,re.M) for x in m[1].split()); q+=k
    open('@BO3@/build/fp_%x.bin'%o,'wb').write(b); L,K,R=fpdis.dec(b); print('== %x  %d Befehle, %d Konstanten, Register %s'%(o,len(L),K,sorted(R))); print('\n'.join(L))
f.quit()
