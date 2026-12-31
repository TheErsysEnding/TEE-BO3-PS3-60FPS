"""stackp.py: deepest stack incl. the modules that are loaded at run time (called by bisl in the function that contains 'ila $3,<module zone>' ..)"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/spe_fx'); import stack
for p,f,mod in (('fx_update_portalled',0x1aed8,13136+192*3),('fx_update_remaining',0x1a7a0,13136+192*3)):
    L=stack.load(p); F=stack.graph(L); fr,c,i,d,n=F[f]; F[0x99999]=(mod,set(),set(),set(),0); F[f]=(fr,c|{(0x99999,0)},i,d,n)
    M={}; r=stack.depth(F,0x4000,(),M); print(p,r[0],'%x'%(0x3fc00-r[0]),' '.join('%x:%d'%(x,F[x][0]) if x in F else str(x) for x in r[1]))
    # deepest path to f only
    def up(g,path=()):
        best=(0,())
        for h,q in F.items():
            for c,a in q[1]:
                if c==g and h!=g and h not in path:
                    b=up(h,path+(g,)); v=(b[0]+(q[0] if a>=0 else 0),b[1]+(h,))
                    if (h==0x4000 or b[1]) and v[0]>best[0]: best=v
        return best
    u=up(f); print('   way to the module call',u[0],' '.join('%x:%d'%(x,F[x][0]) for x in u[1]))
