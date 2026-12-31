"""es.py secs [names]: edge smoothing and colour correction in fpopt's model: start programs (post/res/seeds.pkl) and what the model finds"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post/dz/cl']; AR=sys.argv[1:]; sys.argv=['x']
from exq import *; import fx, pickle
S=pickle.load(open('@BO3@/build/wf2/post/res/seeds.pkl','rb')); print([(n,len(p),'%x'%c,h.hex()) for n,p,c,h in S])
D={}
for n,p,c,h in S: D[n.replace(' ','_')[:60]]=(h,1,[(i,8 if 'edge' in n.lower() or 'FX' in n else 4,q) for i,q in enumerate(p)])
r=model(D,'es.bin'); print(r[-6000:])
