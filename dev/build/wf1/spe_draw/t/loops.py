# loops that contain a small read: does the address stay the same from round to round (= a loop that waits for a word)?
import sys, json; sys.path[:0]=['@BO3@/build/wf1/spe_draw','@BO3@/build/wf1/spe_draw/t']; from dead2 import *
M=json.load(open(D+'t/libmap.json')); P4=('r_draw_lit','r_draw_depth','r_draw_lit_bsp','r_draw_lit_static_model')
def lib(p): 
    R={}
    for n in ('get1','get4','get8','getw','getring'): R[M[p][n][-1] if n=='get4' else M[p][n][0]]=n
    return R
for p in P4:
    T,b=load(p); G=lib(p); lo=M[p]['waittag'][0]; back=[]
    for a,t in T.items():
        m=re.match(r'(br\w*)\s+(?:r\d+,)?0x([0-9a-f]+)$',t)
        if m and m[1] not in('brsl','brasl') and int(m[2],16)<=a and a<lo: back.append((int(m[2],16),a))
    seen=set(); print(p,len(back),'loops')
    for h,e in sorted(back,key=lambda q:q[1]-q[0]):
        C=[(a,G[int(re.search(r'0x([0-9a-f]+)$',T[a])[1],16)]) for a in range(h,e+4,4) if T.get(a,'').startswith('brsl') and int(re.search(r'0x([0-9a-f]+)$',T[a])[1],16) in G]
        if not C or e-h>0x90: continue
        oth=[T[a].split(',')[-1] for a in range(h,e+4,4) if T.get(a,'').startswith(('brsl','bisl')) and (a,G.get(int(re.search(r'0x([0-9a-f]+)$',T[a])[1],16) if re.search(r'0x([0-9a-f]+)$',T[a]) else 0)) not in C]
        # address: last instruction that sets r3 in front of the call, and is anything written into the registers it uses inside of the loop?
        for a,n in C:
            k=a; s='?'
            for i in range(40):
                k-=4; u=T.get(k,''); m=re.match(r'(\w+)\s+r3,(.*)',u)
                if m and not u.startswith(('st','br','wrch')): s='%x %s %s'%(k,m[1],m[2]); break
            reg=re.findall(r'r(\d+)',s.split(' ',1)[1] if ' ' in s else ''); w=[r for r in reg if any(re.match(r'\w+\s+r%s,'%r,T.get(x,'')) and not T[x].startswith(('st','br','wrch')) for x in range(h,e+4,4))]
            print('   %x..%x call %x %s  address: %s  changed in the loop: %s%s'%(h,e,a,n,s,w or 'NOTHING',' other calls '+' '.join(oth[:4]) if oth else ''))
