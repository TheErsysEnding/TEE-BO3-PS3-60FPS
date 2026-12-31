# where does the filter of the own index lists spend its time?  all drawing jobs of one picture, addresses 27000..2b000 (filter) and 24800..25600 (driver in r_draw_lit), only when they come from it
import sys; sys.path.insert(0,'@BO3@/build/wf1/spe_draw/sim'); from prof import *
sys.path.insert(0,'@BO3@/build/wf1/spe_draw'); from dead3 import disasm, mem
V=disasm(mem(T35,0xd3ba80,0x4000),0x27000,'tl_filter'); tot={}
for nm in ('r_draw_lit_static_model','r_draw_lit_bsp','r_draw_lit','r_draw_depth'):
    S=DSim(sys.argv[1] if len(sys.argv)>1 else 'fire'); take(S,[nm]); S.picture(); S.rest(); P=get(S); a=[p for p in P if 0x27000<=p[0]<0x2b000]; b=[p for p in P if p[0]<0x27000 or p[0]>=0x2b000]
    print('%-24s outside the filter %.3f ms, in 27000..2b000 %.3f ms (wait %.3f), instructions %d'%(nm,sum(c+w for _,_,c,w in b)/3.2e6,sum(c+w for _,_,c,w in a)/3.2e6,sum(w for *_,w in a)/3.2e6,sum(k for _,k,_,_ in a)))
    if nm in ('r_draw_lit_static_model','r_draw_lit_bsp'):
        for q,k,c,w in a: z=tot.setdefault(q,[0,0,0]); z[0]+=k; z[1]+=c; z[2]+=w
    S.m.close()
import pickle; pickle.dump(tot,open(D+'sim/out/filtprof.pkl','wb')); G={}
for q,(k,c,w) in tot.items(): z=G.setdefault(q>>7,[0,0,0]); z[0]+=k; z[1]+=c; z[2]+=w
print('static + bsp: blocks of 128 bytes'); print(' '.join('%x:%.0fus'%(q<<7,(z[1]+z[2])/3200) for q,z in sorted(G.items(),key=lambda x:-x[1][1]-x[1][2])[:24]))
