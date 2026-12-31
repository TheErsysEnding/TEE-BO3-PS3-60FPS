# tag numbers used by the async read / write functions: constants at the call sites (geta: r7, puta: r6) and what the callers of waittag pass
import sys, json; sys.path.insert(0,'@BO3@/build/wf1/spe_draw'); from dead2 import *
import collections
M=json.load(open(D+'t/libmap.json'))
for p in ('r_draw_lit','r_draw_depth','r_draw_lit_bsp','r_draw_lit_static_model'):
    T,b=load(p); O=collections.defaultdict(list)
    for n,reg in (('geta','r7'),('puta','r6'),('waittag','r3'),('g20908','r7'),('v205a0','r6')):
        fa=set(M[p][n][:1])
        if n=='puta': fa={M[p]['geta'][0]+0x1b8}
        for a,t in T.items():
            m=re.match(r'(brsl|brasl|br)\s+(?:r\d+,)?0x([0-9a-f]+)',t)
            if m and int(m[2],16) in fa:
                x=a; c='?'
                for k in range(60):
                    x-=4; u=T.get(x,'')
                    q=re.match(r'(\w+)\s+%s(,.*)'%reg,u)
                    if q and not u.startswith(('st','br')): c=q[1]+q[2]; break
                    if u.startswith(('brsl','bisl')): c='call before (%s)'%u[:22]; break
                O[n].append((a,c,m[1]))
    print(p); 
    for n,L in O.items(): C=collections.Counter(c for a,c,_ in L); print('   ',n,len(L),dict(C.most_common(8)))
