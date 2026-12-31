"""cost.py record: price of the sprites in 2x2 groups: today (borders of the second form = box of the kept cells), meshes with 8, 16, 32, 64 cells per side, with and without filled holes, best choice"""
import sys; sys.argv=[sys.argv[0],sys.argv[1],'1','1']; import io,contextlib
src=open('@BO3@/build/wf2/mem/mesh/grid.py',encoding='utf8').read(); cut=src.index('S=collections.defaultdict(lambda')
exec(compile(src[:cut],'grid','exec')); sys.path.insert(0,'@BO3@/build/wf2/mem/mesh'); from meshcells import *
TOT=collections.Counter(); per=collections.defaultdict(collections.Counter)
for d,n,key,A,w_,h_,two,para,U,c,ca in out:
    cols=max(1,round(1/C[key][0])); rows=max(1,round(1/C[key][1])); a_=int(ca[0][6:8],16)/255; W=key[2]>>16; H_=key[2]&0xffff; mag=np.sqrt(n/max(w_*h_*W*H_,1)); u=np.clip(U[0],0,.999999)*cols; v=np.clip(U[1],0,.999999)*rows; ci,cj=int(np.median(u)),int(np.median(v)); frac=n/max(w_*cols*h_*rows,1e-9); S_=math.sqrt(frac)         # side of the whole picture in pixels when it were square
    lev=[l for l in (0,2,7,20) if l<=.499/max(a_,1/255)][-1]; full=n
    res={}
    for G in (8,16,32,64):
        O=occ(key,A,cols,rows,G,lev,1 if mag>1 else 1/mag+1)[cj,ci]
        if two: O=O|occ(key,A,cols,rows,G,lev,1 if mag>1 else 1/mag+1)[int(np.median(np.clip(U[3],0,.999999)*rows)),int(np.median(np.clip(U[2],0,.999999)*cols))]
        c_=S_/G; an=.5; ax,ay=c_*math.cos(an),c_*math.sin(an); bx,by=-c_*math.sin(an),c_*math.cos(an)
        for nm,K in (('',O),('f',fill(O)),('g',fill(O,2))):
            if not K.any(): res['%d%s'%(G,nm)]=(0,0); continue
            T_=tris(rects(K)); res['%d%s'%(G,nm)]=(quads(T_,ax,ay,bx,by),len(T_))
        if G==32:
            ys,xs=np.nonzero(O); res['box']=(quads([((xs.min(),ys.min()),(xs.max()+1,ys.min()),(xs.min(),ys.max()+1)),((xs.max()+1,ys.min()),(xs.max()+1,ys.max()+1),(xs.min(),ys.max()+1))],ax,ay,bx,by),2) if len(xs) else (0,0)
    f=n/ (S_*S_)                                                     # part of the picture that is visible (screen, depth)
    for k,(q,t) in res.items(): TOT[k]+=q*f; TOT[k+' tri']+=t; per[key[0]][k]+=q*f
    B=min(res,key=lambda k:q_(res[k]) if False else res[k][0]*f*13*.8*4/24+res[k][1]*5*0+max(0,res[k][1]*5-res[k][0]*f*13*.8*4/24)); TOT['best']+=res[B][0]*f; TOT['best tri']+=res[B][1]; per[key[0]]['best']+=res[B][0]*f; TOT['n:'+B]+=1; TOT['pixels']+=n; per[key[0]]['pixels']+=n
q0=TOT['pixels']/4
print('groups of 2x2 pixels against the plain pixel number:'); print('  '.join('%s %.3f (%d tri)'%(k,TOT[k]/q0,TOT[k+' tri']) for k in ['box']+[g+f for g in ('8','16','32','64') for f in ('','f','g')]+['best'])); print({k[2:]:v for k,v in TOT.items() if k[:2]=='n:'})
for k,v in sorted(per.items(),key=lambda q:-q[1]['pixels'])[:8]: print('%8x pixels %8d '%(k,v['pixels'])+' '.join('%s %.3f'%(g,v[g]/(v['pixels']/4)) for g in ('box','8','16','32','32f','64','best')))
