"""curve.py program image size,... : builds traces for several settings and lets the first n KB (best density first) run"""
import re, numpy as np
import sys, subprocess, os, struct, time; from spuopt import *; from lst import image; import check as C
def run(kind, img, n=1):
    P='../r2_waitscene'; a='img=%s,%s'%((img,P+'/spe_nuge_collision.bin') if kind=='phys' else (P+'/spe_nuge_physics.bin',img)); c='cd @BO3_WSL@/build/wf1/spe_phys && timeout 60 ./simrun %s caps=cap/%s n=%d | head -1'%(a,'fire_1_phys.bin' if kind=='phys' else 'fire_0_coll.bin',n)
    return subprocess.run(['wsl','-e','sh','-c',c],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout
if __name__ == '__main__':
    kind='coll'; data=image(kind); te=0x12b30; rom=(0x12b30,0x13170); w=words(data); p=Prog(struct.pack('>%dI'%len(w),*w),text_end=te).analyse(); path=np.fromfile('../path_coll.bin',np.uint16); at=0x22000
    for conf in sys.argv[1:]:
        ml,keep,dens,kb=[float(x) for x in conf.split(',')]; t0=time.time()
        s=sel.choose(p,path,avoid=set(),maxlen=int(ml),keep=keep,dens=dens,budget=60000,rounds=300); T=sorted(s.T,key=lambda t:-t.work/(len(t.pcs)+20)); done=[]
        for t in T:
            r=compile_trace(p,t,rom)
            if r is not None: done.append(r)
        while True:
            W,head=link(p,done,at)
            if 4*len(W)<=kb*1024: break
            done.pop()
        bad=checkall(p,done,W,head,at,rom); q=list(words(data)); q+=[0]*(((at-0x4000)>>2)+len(W)-len(q))
        for pc,a in head.items(): q[(pc-0x4000)>>2]=enc('br',imm=(a-pc)>>2)
        q[(at-0x4000)>>2:((at-0x4000)>>2)+len(W)]=W; open('../cu.bin','wb').write(struct.pack('>%dI'%len(q),*q)); m=re.search(r'SPE time ([\d.]+).*hash (\w+)',run(kind,'cu.bin')); s2=sel.Selector(p,path); s2.T=[r.t for r in done]; s2.renum(); print(conf,len(done),'traces',4*len(W),'bytes, covered %.1f %%'%(100*s2.stat()),m.groups() if m else 'NO RUN','%.0f s'%(time.time()-t0),flush=True)
