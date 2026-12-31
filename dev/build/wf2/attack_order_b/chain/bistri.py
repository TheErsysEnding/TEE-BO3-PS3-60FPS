import sys; ARG=sys.argv[1:]; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain')
from surf import *; import pickle, struct, subprocess, os
rec,no=ARG[0],int(ARG[1]); m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); d=[d for d in L if d.step==15 and d.no==no][0]; K=pickle.load(open('new_%s.pkl'%rec,'rb')); I=sm.indices(d).reshape(-1,3); got=K[no]
p=0; ok=np.zeros(len(I),bool)
for t in got.tolist():
    while I[p].tolist()!=t: p+=1
    ok[p]=True; p+=1
gone=np.nonzero(~ok)[0].tolist()
def bad(back):
    k=ok.copy(); k[back]=True; t=I[k].astype('<u4').reshape(-1); open('rsx/t.idx','wb').write(struct.pack('<3I',15,no,len(t))+t.tobytes())
    r=subprocess.run(['wsl','-e','sh','@BO3_WSL@/build/wf2/attack_order_b/rsx/run.sh','../../../../logs/snap/%s/frame.cmd'%rec,'-idx','t.idx','-until','15'],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout
    return 'RESULT: all picture memories are the same' not in r
q=gone
while len(q)>1:
    h=q[:len(q)//2]; q=q[len(q)//2:] if bad(h) else h       # still bad with h back: the needed one is in the other half
print('triangle',q,I[q[0]],'alone enough:',not bad(q))
