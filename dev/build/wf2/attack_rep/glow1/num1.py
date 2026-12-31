"""num1.py : the two programs of glow1 on frame2, frame3 and made-up scenes, with the filter of the real chip for 8 bit pictures (attack_rep/filter)"""
import sys; sys.path[:0]=['@BO3@/build/wf2/attack_rep/filter','@BO3@/build/wf2/attack_rep/glow1']
import glow_chip as C, glow1p, ir, numtest; from fx import asm,words; G,np,f32=C.G,C.np,C.f32; CC=asm(glow1p.CC1); SQ=ir.load(asm(glow1p.SQ))
def one(tag,S,g,trunc=0):
    sc=G.ch(S,True); T0,T2=G.H_(G.flat(g)),G.H_(G.flat(sc)); so=G.H_(G.solid); a=G.colour(G.game,lambda u,c:{0:T0,1:so,2:T2}[u](c),960,720,trunc); h,w=g.shape[:2]; c=G.grid(w,h); inp={G.AT:np.concatenate([c[:,:2]*0,np.stack([c[:,0]*w-.5,c[:,1]*h+.5],1)],1).astype(f32)}
    def near(u,x): return g[np.clip(np.floor(x[1]).astype(int),0,h-1),np.clip(np.floor(x[0]).astype(int),0,w-1)].T          # coordinates in texels, as the last blur pass hands them over
    q=numtest.run(SQ,inp,near,w*h,trunc); q=(np.floor(np.clip(q,0,1).astype(np.float64)*255+.5)/255).T.reshape(h,w,4).astype(f32); T1=G.H_(C.chip8(q)); b=G.colour(CC,lambda u,c:{0:T1,1:so,2:T2}[u](c),960,720,trunc); C.show(tag,a,b); return a,b
if __name__=='__main__':
    for n,S,g in C.scenes(): one(n+', rounding to nearest',S,g); one(n+', rounding towards zero',S,g,1); Z=S*0; one(n+', the same glow over a black scene',Z,g)
    R=np.random.default_rng(3)
    for k,(s,amp) in enumerate(((.2,.5),(.2,2.),(1,4.),(.02,.05),(.5,8.))):
        t=(R.random((720,960,3))**2*s*255).astype(np.uint32); sc=t[...,0]<<16|t[...,1]<<8|t[...,2]; y,x=np.mgrid[0:90,0:160]; g=np.zeros((90,160,4),f32); g[...,3]=1
        for c in range(3): g[...,c]=(amp*np.abs(np.sin(x/(7+3*c)+k)*np.cos(y/(5+2*c)))).astype(np.float16)
        one('made-up scene %d, glow to %g'%(k,amp),sc,g)
