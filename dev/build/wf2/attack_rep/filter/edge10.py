"""edge10.py : which precision of the filtered reads makes errors as large as the ones of the real chip? The same table (error against the exact calculation by contrast) for the chip and for calculated chips"""
import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.argv=['x',rec]; sys.path.insert(0,'.')
import edge8 as K, numpy as np; Q,G=K.Q,K.G; x,y,want=K.x,K.y,K.want; S=G.S
nb=np.stack([S[y+j,x+i][:,:3] for j in (-2,-1,0,1,2) for i in (-2,-1,0,1,2)]); rng=nb.max(0)-nb.min(0); ex=dict(K.P0,wb=None,mode='exact',avg='exact',fin=0.); v=K.sm(ex)
def table(nm,o):
    e=np.abs(o-v); print('%-44s'%nm,' | '.join('%.2f %.2f %.2f'%tuple(np.percentile(e[(rng>=a)&(rng<b)],(75,90,97))) for a,b in ((0,8),(8,16),(16,32),(32,64),(64,128))),' equal to the chip %.4f'%(o==want).mean(),flush=True)
print('%-44s'%'range 0..8 | 8..16 | 16..32 | 32..64 | 64..128: 75 / 90 / 97 percent'); table('THE CHIP',want)
r=lambda **k:np.floor(K.sm(dict(K.P0,**k)))
table('all exact, only the end rounded',np.floor(v+.5)); table('16 bit registers cut, weights 8 bit',r())
for rc,rt in (('exact','8'),('8','exact'),('8','8'),('8cut','8cut'),('9','9'),('9cut','9cut'),('10','10')): table('corners %s, offset reads %s'%(rc,rt),r(rc=rc,rt=rt))
for wb in (7,6,5,4,3): table('weights %d bits, results exact'%wb,r(wb=wb,wt=0))
for wb in (6,5,4): table('weights %d bits, results 8 bits'%wb,r(wb=wb,wt=0,rc='8',rt='8'))
