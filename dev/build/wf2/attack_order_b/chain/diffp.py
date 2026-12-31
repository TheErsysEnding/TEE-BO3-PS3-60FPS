import sys; ARG=sys.argv[1:]; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain')
from surf import *; import ocnt as cnt, pickle, struct, subprocess, os
rec=ARG[0]; m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); S=[d for d in L if d.step==15 and d.k=='SKIN']; K=pickle.load(open('new_%s.pkl'%rec,'rb'))
print(collections.Counter((d.G.get(0x183c),hex(d.G.get(0x1830,0))) for d in S))
def run(nos):
    f=open('rsx/t.idx','wb')
    for no in nos: t=np.asarray(K[no],'<u4').reshape(-1); f.write(struct.pack('<3I',15,no,len(t))+t.tobytes())
    f.close(); r=subprocess.run(['wsl','-e','sh','@BO3_WSL@/build/wf2/attack_order_b/rsx/run.sh','../../../../logs/snap/%s/frame.cmd'%rec,'-idx','t.idx','-until','15'],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout
    return 'RESULT: all picture memories are the same' not in r
nos=sorted(K); 
while len(nos)>1:
    h=nos[:len(nos)//2]; nos=h if run(h) else nos[len(nos)//2:]
print('draw',nos)
