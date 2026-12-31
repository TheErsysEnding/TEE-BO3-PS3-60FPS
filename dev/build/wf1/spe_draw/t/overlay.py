# code that the drawing programs load themselves (our own parts): where does it come from, which functions of the image does it use?
import pickle, sys, collections, re, struct, subprocess; sys.path[:0]=['@BO3@/build/wf1/spe_draw/sim','@BO3@/build/wf1/spe_draw']
from draw import *
P4=('r_draw_lit','r_draw_depth','r_draw_lit_bsp','r_draw_lit_static_model'); SEEN=collections.OrderedDict()
S=DSim('fire'); m=S.m
for n,nr,rec,x in pickle.load(open(D+'sim/out/dl_fire.pkl','rb')):
    if n in P4:
        for k,sz,ea,pc,lr in rec:
            if k==0 and (0xb00000<=ea<0xe00000 or 0x2c90000<=ea<0x2ca0000) : SEEN.setdefault((n,ea,sz),[0,pc,set()]); q=SEEN[(n,ea,sz)]; q[0]+=1; q[2].add(nr)
for (n,ea,sz),q in SEEN.items(): print('%-24s get %x size %x at %x, %d times, jobs %s'%(n,ea,sz,q[1],q[0],sorted(q[2])[:8]))
