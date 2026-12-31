"""lag.py rec: can the lists be flattened IN PLACE without any new memory?  A called block goes into the stream only when the words saved so far in this list (left out commands, empty words) are enough;
else the call stays.  Prints per list: words read (own / blocks), calls, calls that stay, words written, largest lack"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
import flat
from frame import *
for rec in sys.argv[1:]:
    m=Mem(rec); O=flat.Out(); cur=None; T=collections.Counter(); L=[]; blk=None
    def close():
        if cur is not None and cur>=0: L.append(dict(li=cur,own=own,blw=blw,calls=calls,kept=kept,out=out,first=first))
    for li,a,w,V,inc in flat.lists(m):
        if li!=cur:
            close(); cur=li; O.fresh(); own=blw=calls=kept=out=0; lag=0; first=[]
        if li<0: continue
        if isinstance(w,str):
            if w=='nop':
                if inc: bw+=1
                else: own+=1; lag+=1
            elif w=='call': calls+=1; own+=1; lag+=1; bw=0; bo=0
            elif w=='ret':
                blw+=bw
                if bo+8<=lag: lag-=bo; out+=bo
                else: kept+=1; lag-=1; out+=1; first.append((calls,bo,lag))
            elif w=='jump' and not inc: own+=1
            continue
        k=1+len(V); r=O.cmd(w,V); l=sum(1+len(x) for _,x in r)
        if w&0xfffc==0xa20: l=k
        if inc: bw+=k; bo+=l
        else: own+=k; out+=l; lag+=k-l
    close(); print(rec)
    for d in L[:18]: print('  list %2d own words %6d, words of blocks %6d, calls %3d, calls that stay %2d, written %6d   %s'%(d['li'],d['own'],d['blw'],d['calls'],d['kept'],d['out'],d['first'][:6]))
    print('  sum calls %d stay %d'%(sum(d['calls'] for d in L[:18]),sum(d['kept'] for d in L[:18])))
