"""w14.py rec: the weapon (step 14): matrices, state and triangles against the figures of step 15"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); ARG=sys.argv[1:]
from surf import *; import ocnt as cnt
from tric import fifo
rec=ARG[0]; m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); cnt.SGN=-1
S15=[d for d in L if d.step==15 and d.k=='SKIN']; print('step 15: vp',np.round(f32(S15[0].C[372:376]),4).tolist(),'c379',f32(S15[0].C[379]),'eye',f32(S15[0].C[411]),'depth',[hex(S15[0].G.get(x,0)) for x in (0x394,0x398,0xa28,0xa38,0x1830,0x183c)])
R=match(m,L)
for st in (11,12,13,14):
    S=[d for d in L if d.step==st]
    if not S: continue
    print('step',st,'draws',len(S),collections.Counter(d.k for d in S))
    for d in S:
        if st!=14 and d.k!='SKIN': continue
        nt=sum(c for f,c in d.R)//3; I=sm.indices(d); same=(d.C[372:376]==S15[0].C[372:376]).all()
        b=int(sm.attr(d,15,np.unique(I)).max())+1 if d.k=='SKIN' else 0
        print(d.no,d.k,'tri',nt,'fifo',fifo(I),'corners',len(np.unique(I)),'bones',b,'same matrix',same,'c376..379',np.round(f32(d.C[376:380]),3).tolist() if d.no<2 else '','c379 same',(d.C[379]==S15[0].C[379]).all(),'cull',hex(d.G.get(0x183c,0)),hex(d.G.get(0x1830,0)),'depth range',f32(np.array([d.G.get(0x394,0),d.G.get(0x398,0)],np.uint32)).tolist(),'viewport',[hex(d.G.get(x,0)) for x in (0xa28,0xa38)],'record',hex(int(R[drawkey(d)][0])) if drawkey(d) in R else None,'flags',hex(int(R[drawkey(d)][1][5])) if drawkey(d) in R else None)
    print('  matrix',np.round(f32(S[0].C[372:376]),4).tolist())
