# which call places are worth it?  16 lines, 4 sets of 4, newest in, oldest out; greedy: throw places out whose loss is small
import pickle, sys, collections, json; sys.path.insert(0,'@BO3@/build/wf1/spe_draw/t'); from shape import FN, D
P4=('r_draw_lit','r_draw_depth','r_draw_lit_bsp','r_draw_lit_static_model')
LG={sn:[x for x in pickle.load(open(D+'sim/out/dl_%s.pkl'%sn,'rb')) if x[0] in FN] for sn in ('fire','r20c')}
def run(prog,use,ns=4,ways=4,mx=256,per=None):
    """-> waits left (all small reads of the program), per place: calls, waits today, waits left"""
    tot=0
    for sn,L in LG.items():
        for n,nr,rec,x in L:
            if n!=prog: continue
            T=[[] for _ in range(ns)]
            for k,sz,ea,pc,lr in rec:
                if k==0:
                    f=FN[n].get(pc)
                    if f is None or f==9: continue
                    c=(lr&0xffffff)-4
                    if use is not None and c not in use or sz>mx:
                        tot+=1
                        if per is not None: q=per.setdefault(c,[0,0,0]); q[0]+=1; q[1]+=1
                        continue
                    m=0
                    for l in range(ea>>7,(ea+sz-1>>7)+1):
                        s=T[l%ns]
                        if l not in s: m+=1; s.append(l); len(s)>ways and s.pop(0)
                    tot+=m>0
                    if per is not None: q=per.setdefault(c,[0,0,0]); q[0]+=1; q[1]+=m>0; q[2]+=sz
                elif k in(2,3):
                    for s in T: s.clear()
    return tot
if __name__=='__main__':
    # words that the next picture changes (second.py, both snapshots, with and without a moving camera) are read by these places: never through the lines
    NO={'r_draw_depth':{0x10c20,0x13aa4,0x79d8,0x13b0c,0x4494,0x7a3c,0x17c80,0xea28},'r_draw_lit':{0x164a8,0x18dd8,0x474c,0x4968,0x4b58,0x4c2c,0x516c,0x222c0,0xe930,0x13cf8},'r_draw_lit_bsp':{0xebe8,0x4964,0x4768,0x144b0,0xcb40},'r_draw_lit_static_model':{0xfff0,0x4b98,0x4998,0x15678,0xe138}}
    OUT={}
    for p in P4:
        per={}; base=run(p,set(),per=per); allc=set(per); full=run(p,None); use=allc-NO[p]; now=run(p,use); print('%s: today %d, all places %d, without the forbidden ones %d (%d places)'%(p,base,full,now,len(use)))
        ch=True
        while ch:                                                # out with everything that brings less than 12 waits in both snapshots together
            ch=False
            for c in sorted(use,key=lambda c:per[c][0]):
                t=run(p,use-{c})
                if t-now<12: use=use-{c}; now=t; ch=True
            if not ch: break
        q={}; run(p,use,per=q); print('   kept %d places, waits left %d'%(len(use),now)); print('   '+' '.join('%x:%d>%d'%(c,q[c][0],q[c][1]) for c in sorted(use))); OUT[p]=sorted(use)
        print('   left outside, many calls:',' '.join('%x:%d'%(c,q[c][0]) for c in sorted(allc-use,key=lambda c:-q[c][0])[:14]))
    json.dump({p:['%x'%c for c in v] for p,v in OUT.items()},open(D+'t/pick.json','w'))
