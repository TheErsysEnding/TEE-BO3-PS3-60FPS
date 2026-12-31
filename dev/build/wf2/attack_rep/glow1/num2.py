"""num2.py [quick] : the programs of glowup.py on frame2, frame3 and made-up scenes, with the filter of the real chip for 8 bit pictures"""
import sys; A=sys.argv[1:]; sys.path[:0]=['@BO3@/build/wf2/attack_rep/filter','@BO3@/build/wf2/attack_rep/glow1']
import glow_chip as C, glowup as U, ir, numtest; from fx import asm,words; G,np,f32=C.G,C.np,C.f32; P=dict(CCU=asm(U.CCU),CCH=asm(U.CCH)); SQ=ir.load(asm(U.SQU)); which=[a for a in A if a in P] or ['CCU']
def small(g,trunc=0,up=(-.5,.5)):
    h,w=g.shape[:2]; c=G.grid(w,h); inp={G.AT:np.concatenate([c[:,:2]*0,np.stack([c[:,0]*w+up[0],c[:,1]*h+up[1]],1)],1).astype(f32)}
    def near(u,x): return g[np.clip(np.floor(x[1]).astype(int),0,h-1),np.clip(np.floor(x[0]).astype(int),0,w-1)].T          # texels, as the last blur pass hands them over
    q=numtest.run(SQ,inp,near,w*h,trunc); return (np.floor(np.clip(q,0,1).astype(np.float64)*255+.5)/255).T.reshape(h,w,4).astype(f32)
def one(tag,S,g,trunc=0):
    sc=G.ch(S,True); T0,T2=G.H_(G.flat(g)),G.H_(G.flat(sc)); so=G.H_(G.solid); a=G.colour(G.game,lambda u,c:{0:T0,1:so,2:T2}[u](c),960,720,trunc); T1=G.H_(C.chip8(small(g,trunc)))
    for k in which: C.show(tag+' '+k,a,G.colour(P[k],lambda u,c:{0:T1,1:so,2:T2}[u](c),960,720,trunc))
if __name__=='__main__':
    for n,S,g in C.scenes():
        one(n+', to nearest',S,g)
        if 'quick' in A: continue
        one(n+', towards zero',S,g,1); one(n+', the same glow over a black scene',S*0,g); one(n+', glow times 6',S,g*f32(6)*np.array([1,1,1,1/6],f32))
