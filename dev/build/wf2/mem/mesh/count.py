"""all effect pictures of the loaded map that take part in the borders: how much of the box do the cells leave (32 x 32 and 16 x 16)? memory for the tables"""
import sys, os, struct; sys.argv=['x','fire']; os.environ.setdefault('BUILD','bo3zm19s'); sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf2/mem','@BO3@/build/wf2/mem/mesh']
import numpy as np, collections
from elem3 import *
from frame import Mem
from meshcells import *
C=Mem('frame3'); MS={}; PG={}; use=collections.Counter()
for x,k,e,ty,ms in el:
    q=bytes(S.rd(e+0xc0,8)); lc,lr=q[0],q[1]
    if lc+lr>6 or len(ms)>32: continue
    for m in ms:
        if m not in MS:
            P=programs(m); im=[i for h,i in imgs(m) if h==0xa0ab1041]; g=bool(P) and all(p[1].startswith('effect_simple.hlsl#') for p in P) and all(p[2]&0x7ff in(0x165,0x125) and p[2]>>16&0x7ff==p[2]&0x7ff and p[2]&0x1800==0x800 and not p[3]&1 for p in P) and len(im)==1
            if g: w8,wh=S.u32(im[0]+8),S.u32(im[0]+16); w,h=wh>>16,wh&0xffff; g=w8&0xff==0x29 and w8>>8&0xff in(0x86,0x88) and all(v&v-1==0 and 8<=v<=2048 for v in(w,h))
            MS[m]=(im[0],w,h,w8>>8&0xff,S.u32(im[0]+4)) if g else None
        z=MS[m]
        if z is None or z[1]>>lc<8 or z[2]>>lr<8: continue
        PG[z+(lc,lr)]=1; use[z+(lc,lr)]+=1
print('picture x grid:',len(PG))
src=open('@BO3@/build/wf2/mem/mesh/grid.py',encoding='utf8').read(); i=src.index('def alpha('); j=src.index('TEX={}'); m=C; exec(compile(src[i:j],'a','exec'))
rows=[]
for (im,w,h,f,off,lc,lr) in PG:
    A=alpha(off,1,f,w,h)
    if A is None: print('no chip memory',hex(off)); continue
    nc,nr=1<<lc,1<<lr; fw,fh=w//nc,h//nr; S1=np.zeros((h+1,w+1),np.int64); S1[1:,1:]=(A>0).cumsum(0).cumsum(1); b32=b16=bx=0.; cells=0
    def occ(G,mar=1):
        O=np.zeros((nr,nc,G,G),bool); cl=lambda v,n:np.clip(v,0,n).astype(int)
        for a in range(nr):
            for b in range(nc):
                xa,xb,ya,yb=cl(np.floor(b*fw+np.arange(G)*fw/G-mar),w),cl(np.ceil(b*fw+(np.arange(G)+1)*fw/G+mar),w),cl(np.floor(a*fh+np.arange(G)*fh/G-mar),h),cl(np.ceil(a*fh+(np.arange(G)+1)*fh/G+mar),h); O[a,b]=(S1[np.ix_(yb,xb)]-S1[np.ix_(ya,xb)]-S1[np.ix_(yb,xa)]+S1[np.ix_(ya,xa)])>0
        return O
    o32=occ(32); o16=occ(16); box=np.zeros(o32.shape[:2])
    for a in range(nr):
        for b in range(nc):
            y,x=np.nonzero(o32[a,b]); box[a,b]=(y.max()+1-y.min())*(x.max()+1-x.min())/1024 if len(x) else 0
    rows.append((o32.mean()/max(box.mean(),1e-9),box.mean(),o32.mean(),o16.mean(),nc*nr,'%x'%off,w,h,'%x'%f,nc,nr,use[im,w,h,f,off,lc,lr]))
rows.sort(); print('left of the box | box, 32, 16 (part of the picture) | frames, texture, size, format, grid, elements')
for r in rows[:48]: print('%.3f | %.3f %.3f %.3f | %3d %s %dx%d %s %dx%d  %d'%r)
for lim in (.5,.6,.7,.8): q=[r for r in rows if r[0]<lim]; print('left below %.1f: %d pictures, %d frames, %d KB with 128 bytes a frame; distinct textures %d'%(lim,len(q),sum(r[4] for r in q),sum(r[4] for r in q)*128>>10,len({r[5] for r in q})))
