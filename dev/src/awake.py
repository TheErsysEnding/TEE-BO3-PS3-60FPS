"""How many of the sampled threads want the processor at the same time?  awake.py name ...   (2 hardware threads; more than 2 = somebody waits)"""
import sys,json,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import prof,numpy as np
for N in A:
    J=json.load(open(prof.D+N+'.prj')); TH=J['threads']; nt=len(TH); per=J.get('words',14); R=prof.load(N,nt,per); W=np.stack([R[:,4+per*i]>>31==0 for i in range(nt)],1); n=W.sum(1); ms=J['frame_ms']
    print('%s Bild %.1f ms: wach '%(N,ms)+', '.join('%d: %.0f %%'%(k,100*(n==k).mean()) for k in range(nt+1) if (n==k).any())+' | je Faden ms: '+', '.join('%s %.1f'%(t,W[:,i].mean()*ms) for i,t in enumerate(TH)))
    m=TH.index('main'); C=collections.Counter()
    for row in W: C['+'.join(t for t,w in zip(TH,row) if w and t in('main','server','helper')) or 'keiner']+=1
    print('    '+', '.join('%s %.1f ms'%(a,b/len(W)*ms) for a,b in C.most_common()))
