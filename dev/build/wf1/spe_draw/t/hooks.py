# every live place with an atomic or a write command: function, value of the command, registers 70..79 used in the function, who calls the function
import sys, json; sys.path[:0]=['@BO3@/build/wf1/spe_draw','@BO3@/build/wf1/spe_draw/t']; from dead2 import *
P4=('r_draw_lit','r_draw_depth','r_draw_lit_bsp','r_draw_lit_static_model')
def sites(p):
    T,b=load(p); dead,_,_=dead2(p); call={}
    for a,t in T.items():
        m=re.match(r'(brsl|brasl|br|bra)\s+(?:r\d+,)?0x([0-9a-f]+)$',t)
        if m: call.setdefault(int(m[2],16),[]).append((a,m[1]))
    st=sorted(a for a,c in call.items() if any(k in('brsl','brasl') for _,k in c)); R=[]
    for a,t in sorted(T.items()):
        m=re.match(r'wrch\s+(?:rch|\$ch|ch)?21,(r\d+)',t)
        if not m or any(x<=a<y for x,y in dead): continue
        f=max([x for x in st if x<=a],default=0); e=a
        while not T.get(e,'bi ').startswith('bi ') : e+=4
        k=a; cmd=None
        for i in range(140):
            k-=4; u=T.get(k,''); q=re.match(r'(il|ila|ori|lqd|shlqbyi|ai)\s+%s,(.*)'%m[1],u)
            if q: cmd=(q[1]+' '+q[2]); break
        used=set()
        for x in range(f,e+4,4): used|={int(r) for r in re.findall(r'\br(\d+)\b',T.get(x,''))}
        R.append((a,m[1],cmd,f,e,sorted(used),[c for c,_ in call.get(f,[])]))
    return R,T
if __name__=='__main__':
    for p in P4:
        R,T=sites(p); print(p)
        for a,r,cmd,f,e,u,c in R:
            if cmd and re.match(r'il (64|180)$',cmd): continue
            hi=[x for x in u if 70<=x<80]; print('  %x %s=%s in %x..%x regs 70..79: %s non-volatile: %s called by %d %s'%(a,r,cmd,f,e,hi,[x for x in u if x>=80][:4],len(c),['%x'%x for x in c][:3]))
