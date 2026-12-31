"""refs.py job : all absolute/relative local store addresses in the text (ila, lqa, stqa, lqr, stqr) behind the program image, sorted"""
import re,sys,collections
for j,end in (('depth',0x4000+89856),('sm',0x4000+79856),('bsp',0x4000+75056)):
    R=collections.defaultdict(list)
    for l in open('img/t33_%s.txt'%j):
        p=l.split(None,2); a=int(p[0],16)
        if len(p)<3: continue
        mn=p[1]; ops=p[2].split('#')[0].strip()
        if mn in('ila','lqa','stqa','lqr','stqr'):
            m=re.match(r'\$(\d+),(0x[0-9a-f]+|\d+)$',ops)
            if m:
                v=int(m[2],0)
                if v>=end-0x40 and v<0x40000: R[v].append((a,mn))
    print('==',j,'image end %x'%end)
    print(' '.join('%x:%s'%(v,','.join('%x%s'%(a,{'ila':'i','lqa':'l','stqa':'s','lqr':'l','stqr':'s'}[mn]) for a,mn in L[:3])+('+%d'%(len(L)-3) if len(L)>3 else '')) for v,L in sorted(R.items())))
