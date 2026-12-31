"""glow_forms.py : other ways to hand the glow to the colour correction, with the filter of the real chip for 8 bit pictures"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_rep/filter'); import glow_chip as C; G,np,f32=C.G,C.np,C.f32
W=np.floor
for n,S,g in C.scenes():
    sc=G.ch(S,True); T0,T2=G.H_(G.flat(g)),G.H_(G.flat(sc)); so=G.H_(G.solid); a=G.colour(G.game,lambda u,c:{0:T0,1:so,2:T2}[u](c),960,720,0); run=lambda f:G.colour(G.game,lambda u,c:{0:f,1:so,2:T2}[u](c),960,720,0)
    for r in (1.,4.):
        q=(W(np.sqrt(np.clip(g/r,0,1)).astype(np.float64)*255+.5)/255).astype(f32); F=C.chip8(q); C.show('%s ONE 8 bit picture with the square root, glow up to %g'%(n,r),a,run(G.H_(lambda c:F(c)**2*f32(r))))
    q=(W(np.clip(g/4,0,1).astype(np.float64)*65535+.5)/65535).astype(np.float64)
    C.show('%s 16 bit numbers, filter exact'%n,a,run(G.H_(lambda c:G.flat(q)(c)*4)))
    def bits(b):
        k=2.**b
        def r(c):
            h,w=90,160; px=np.floor((c[0].astype(np.float64)*w-.5)*256-.25).astype(np.int64); py=np.floor((c[1].astype(np.float64)*h-.5)*256-.25).astype(np.int64); x,y=px>>8,py>>8; fx,fy=(px&255)[:,None]/256.,(py&255)[:,None]/256.; X=lambda i:np.clip(i,0,w-1); Y=lambda i:np.clip(i,0,h-1); R=lambda v:W(v*k+.5)/k
            s=R(q[Y(y),X(x)]*(1-fx)+q[Y(y),X(x+1)]*fx); t=R(q[Y(y+1),X(x)]*(1-fx)+q[Y(y+1),X(x+1)]*fx); return R(s*(1-fy)+t*fy).T.astype(f32)
        return r
    for b in (16,12): C.show('%s 16 bit numbers, both steps rounded to %d bits'%(n,b),a,run(G.H_(lambda c:bits(b)(c)*4)))
