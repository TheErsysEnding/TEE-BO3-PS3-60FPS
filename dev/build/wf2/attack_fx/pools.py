"""pools.py: all asset pools: type, address, size of an item, room, used, first name"""
from lib import *; S=snap(); u=S.u32
for t in range(0,110):
    a=0x14f2780+24*t; p,s,n=u(a),u(a+4),u(a+8)
    if not 0x10000<=p<0x40000000 or s>0x100000: print(t,'?',hex(p),hex(s),n); continue
    fr=set(); q=u(a+20)
    while p<=q<p+s*n and q not in fr: fr.add(q); q=u(q)
    use=[p+s*i for i in range(n) if p+s*i not in fr]; nm=''
    for x in use[:3]:
        try: nm+=S.cs(u(x),40)+' | '
        except Exception: pass
    print(t,hex(p),'size',hex(s),'room',n,'used',len(use),nm)
