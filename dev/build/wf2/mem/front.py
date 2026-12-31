"""front.py rec [chip]: how long is the reader / front end of the chip busy per step, from the measured price list of cmdbench (500 MHz cycles)?
words 0.86, draw 30, vertex program word +1.1, pixel program change 105, condition 205 (main) or 68 (chip), clear + report 22, jump / call / return 460 each"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=-1; T=4
F=collections.defaultdict(collections.Counter); u=m.u; a=H[0]; ret=[]; n=0; fp=None
while n<4000000:
    n+=1; w=u(a)
    if w is None: break
    c=F[st]
    if w&0xe0000003==0x20000000 or w&3==1:
        t=m.base+(w&0x1ffffffc if w&3==0 else w&0xfffffffc)
        if t==a: break
        c['jump']+=1; a=t; continue
    if w&3==2: c['jump']+=1; ret.append(a+4); a=m.base+(w&0x1ffffffc); continue
    if w==0x20000: c['jump']+=1; a=ret.pop(); continue
    k=w>>18&0x7ff; me=w&0xfffc; c['words']+=1+k
    if not k: a+=4; continue
    if me==0x1800:
        v=u(a+4); q=((v&0xffffff)>>4)-base-slot*96
        if 0<=q<96:
            if q%2==0: st=q//2
        else: c['report']+=1
    elif me==0x1808 and u(a+4)==0: c['draw']+=1
    elif me==0x1e98 and u(a+4)>>24==2: c['condition']+=1
    elif 0xb80<=me<0xc00: c['vpwords']+=k
    elif me==0x8e4: c['fp']+=1
    elif me==0x1efc: c['const words']+=k
    a+=4+4*k
P={'words':.86,'draw':30,'vpwords':1.1,'fp':105,'condition':205,'report':22,'jump':460}; tot=collections.Counter()
print('%4s %8s '%('step','ms')+' '.join('%14s'%k for k in P)+'   (ms at 500 MHz)')
for s in sorted(F):
    c=F[s]; v={k:c[k]*p/5e5 for k,p in P.items()}; t=sum(v.values()); tot.update(v)
    if t>0.02: print('%4d %8.3f '%(s,t)+' '.join('%6d %7.3f'%(c[k],v[k]) for k in P))
print(' sum %8.3f '%sum(tot.values())+' '.join('%14.3f'%tot[k] for k in P))
