"""which local addresses does the game's job r_draw_depth name? every ila / ilhu+iohl / lqr / stqr target from 1a000 on"""
import subprocess,re,os,collections
t=subprocess.run(['wsl','-e','/usr/local/ps3dev/spu/bin/spu-objdump','-D','-b','binary','-m','spu','-EB','--adjust-vma=0x4000','-M','no-aliases','@BO3_WSL@/build/spe/r_draw_depth.bin'],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout
R=collections.defaultdict(list)
for l in t.splitlines():
    m=re.match(r'\s*([0-9a-f]+):\t((?:[0-9a-f]{2} ){4})\t(\S+)\s*(.*)',l)
    if not m: continue
    a=int(m[1],16); 
    if a>=0x19a00: break
    if m[3]=='ila':
        v=int(m[4].split(',')[1].split()[0].split('#')[0]); 
        if 0x19d00<=v<0x40000: R[v].append(('ila',a-0x4000))
    if m[3] in('lqr','stqr','lqa','stqa'):
        q=m[4].split(',')[1]; x=re.search(r'([0-9a-f]{4,})',q); v=int(q.split()[0],16) if q.split()[0].startswith('0x') else (int(x[1],16) if x else 0)
        if 0x19d00<=v<0x40000: R[v].append((m[3],a-0x4000))
for v in sorted(R):
    if v>=0x26000: print('%x'%v,len(R[v]),' '.join('%s@%x'%x for x in R[v][:6]))
print(max(R) and '%x'%max(R))
