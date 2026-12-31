import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain')
from surf import *; import ocnt as cnt, pickle
m,L,eye=table('frame3','../sim/stat3.json'); d=[d for d in L if d.step==15 and d.no==487][0]; cnt.SGN=-1
I,k,out,back=cnt.keep(d); U,inv=np.unique(I,return_inverse=True); W=world2(d,U); C=sm.clip(d,W).astype(np.float64); T=inv.reshape(-1,3); w=C[:,3]; X=C[:,0]/w*480+480; Y=-C[:,1]/w*360+360
print('triangles',len(I),'kept',k.sum(),'out',out.sum(),'back',back.sum(),'w',w.min(),w.max(),'x',X.min(),X.max(),'y',Y.min(),Y.max())
r=cnt.classes(d); det=r[1]
A=W.astype(np.float64)[T]; 
dx1,dy1=X[T[:,1]]-X[T[:,0]],Y[T[:,1]]-Y[T[:,0]]; dx2,dy2=X[T[:,2]]-X[T[:,0]],Y[T[:,2]]-Y[T[:,0]]; ar=dx1*dy2-dy1*dx2
z=back&(det<0); print('back but det says front',z.sum(), 'back & small',(back&(abs(ar)<1)).sum())
q=np.nonzero(back&(ar<2)&(ar>0))[0]
print('smallest areas of removed ones',np.sort(ar[back])[:10]); print('out with visible side',(out&(det<0)).sum())
vis=out&(det<0)
XX=X[T]; YY=Y[T]; ins=vis&(XX.max(1)>-2)&(XX.min(1)<962)&(YY.max(1)>-2)&(YY.min(1)<722)&(w[T].min(1)>0); print('near the picture',ins.sum())
for i in np.nonzero(ins)[0][:20]: print(i,XX[i],YY[i],w[T[i]])
print('-----'); vis=out&(det>0); ins=vis&(XX.max(1)>-3)&(XX.min(1)<963)&(YY.max(1)>-3)&(YY.min(1)<723); print('front side, out, near the picture',ins.sum())
for i in np.nonzero(ins)[0][:20]: print(i,XX[i],YY[i],w[T[i]])
a=np.memmap('rsx/d/s15_01260000_960x720_zA.raw','>u4','r').reshape(720,960); b=np.memmap('rsx/d/s15_01260000_960x720_zB.raw','>u4','r').reshape(720,960); y,x=np.nonzero(a!=b); print('pixels x,y',list(zip(x.tolist(),y.tolist())),[hex(int(v)) for v in a[y,x]],[hex(int(v)) for v in b[y,x]])
# which triangles of the draw cover these pixels
for px,py in zip(x,y):
    px=px+.5; py=py+.5
    for i in range(len(I)):
        x_=XX[i]; y_=YY[i]
        if x_.min()-1<=px<=x_.max()+1 and y_.min()-1<=py<=y_.max()+1:
            e=[(x_[(j+1)%3]-x_[j])*(py-y_[j])-(y_[(j+1)%3]-y_[j])*(px-x_[j]) for j in range(3)]
            if min(e)>-3 or max(e)<3: print('pixel',px,py,'triangle',i,'kept',k[i],'out',out[i],'back',back[i],'edges',np.round(e,3),'area',round(float(ar[i]),3),x_,y_)
print('=====')
d0=d; import struct
Z=lambda u: struct.unpack('>f',struct.pack('>I',0))[0]
# depth of every triangle's plane at the first pixel, against the value of the picture
rows=np.asarray(d.C[372:376]).astype('>u4').tobytes(); R4=np.frombuffer(rows,'>f4').reshape(4,4); print('rows',R4)
print('state',{hex(k):hex(v) for k,v in d.G.items() if k in (0x183c,0x1830,0x1834,0xa28,0xa68,0xa6c,0xa70,0xa74,0x1ff0,0x1ff4,0x394,0x398,0x1d60,0x8e4,0x1d84,0xa38)})
same=[e.no for e in L if e.step==15 and e.k=='SKIN' and e.vp==d.vp]; print('vertex program',hex(d.vp),'used by',len(same),'of',len([e for e in L if e.step==15 and e.k=='SKIN']))
print('ranges',d.R, 'index address',hex(d.G[0x181c]),hex(d.G[0x1820]), 'uses',{hex(k):hex(v) for k,v in d.G.items() if 0x1680<=k<0x1780})
z=(C[:,2]/w); zz=z[T]
for px,py in ((927.5,524.5),(928.5,532.5)):
    for i in range(len(I)):
        x_=XX[i]; y_=YY[i]
        if x_.min()-3<=px<=x_.max()+3 and y_.min()-3<=py<=y_.max()+3:
            try: g=np.linalg.solve(np.c_[x_,y_,np.ones(3)],zz[i]); q=g@[px,py,1]
            except Exception: q=0
            e=[((x_[(j+1)%3]-x_[j])*(py-y_[j])-(y_[(j+1)%3]-y_[j])*(px-x_[j]))/np.hypot(x_[(j+1)%3]-x_[j],y_[(j+1)%3]-y_[j]) for j in range(3)]
            print('px',px,py,'tri',i,'kept',k[i],'back',back[i],'out',out[i],'z',hex(int(q*0xffffff)) if 0<q<1 else q,'distance to the edges',np.round(e,2),'area',round(float(ar[i]),2),'corners',I[i])
print('#####')
for i in (407,408,409,410,447):
    print(i,'corners',I[i],'kept',k[i],'back',back[i],'out',out[i],'x',XX[i],'y',YY[i],'w',w[T[i]],'z',zz[i],'area',ar[i])
wt=sm.attr(d,14,U); bn=sm.attr(d,15,U)
for v in (152,157,313,314,323): j=np.nonzero(U==v)[0][0]; print(v,'weights',wt[j],'bones',bn[j],'pos',sm.attr(d,0,np.array([v]))[0])
