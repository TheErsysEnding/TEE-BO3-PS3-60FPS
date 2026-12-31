"""bisect_.py: which trace makes the collision program go wrong (all traces are compiled once, then halves of them are linked and played)"""
import sys, subprocess; sys.path.insert(0,'..')
from spuopt import *; from lst import image
p=Prog(image('coll'),text_end=0x12b30).analyse(); path=np.fromfile('../path_coll.bin',np.uint16); rom=(0x12b30,0x13230); GOOD='86fe1fc83f444dc9'
s=sel.choose(p,path,maxlen=400,keep=0.35,dens=20); res=[r for r in (compile_trace(p,t,rom) for t in s.T) if r]
def run(sets):
    n=[]
    for k,q in enumerate(sets): W,head=link(p,q,0x22000); open('../b%d.bin'%k,'wb').write(patch(p,W,head,0x22000)); n.append('b%d.bin'%k)
    c='cd @BO3_WSL@/build/wf1/spe_phys && for i in %s; do timeout 20 ./simrun img=../r2_waitscene/spe_nuge_physics.bin,$i caps=cap/fire_0_coll.bin n=1 q=1 | head -1 | cut -c1-120; done'%' '.join(n)
    r=subprocess.run(['wsl','-e','sh','-c',c],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(__import__('os').environ,MSYS_NO_PATHCONV='1')).stdout.splitlines(); return [x.startswith(GOOD) for x in r]
bad=res; base=[]
while len(bad)>1:
    k=max(1,(len(bad)+7)//8); parts=[bad[i:i+k] for i in range(0,len(bad),k)]; r=run([base+x for x in parts]); print(len(bad),r,flush=True)
    w=[x for x,o in zip(parts,r) if not o]
    if not w: print('only together:',['%x'%x.head for x in bad]); break
    bad=w[0]
print(['%x'%x.head for x in bad])
