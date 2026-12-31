"""spuprof.py [folder] [blob] [n]: basic blocks of the SPE code with the most cycles in the rebuild (after all.sh)"""
import subprocess,os,re,sys
D=sys.argv[1] if len(sys.argv)>1 else 'spe2'; b=sys.argv[2] if len(sys.argv)>2 else 'fx.blob'; N=int(sys.argv[3]) if len(sys.argv)>3 else 26
P={int(a,16):(int(c),int(h)) for a,c,h in (l.split() for l in open('@BO3@/build/%s/prof_%s.txt'%(D,b)))}
o=subprocess.run(['wsl','-e','/usr/local/ps3dev/spu/bin/spu-objdump','-d','@BO3_WSL@/build/%s/fpo.elf'%D],capture_output=True,text=True,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout
A={}; T=set()
for l in o.splitlines():
    m=re.match(r'\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t(\S+)\s*(.*)',l)
    if m:
        a=int(m[1],16); A[a]=(m[2],m[3]); 
        if m[2].startswith('br') or m[2].startswith('b') and m[2][:2] in('bi',):
            T.add(a+4); q=re.search(r'\b([0-9a-f]{5})\b <',m[3]); 
            if q: T.add(int(q[1],16))
S=sum(c for c,h in P.values()); B=[]; cur=None
for a in sorted(A):
    if a in T or cur is None: cur=[a,0,0,0,0]; B.append(cur)
    c,h=P.get(a,(0,0)); cur[1]+=c; cur[2]=max(cur[2],h); cur[3]+=1; cur[4]=a
print('gesamt %d Takte, %d Befehle'%(S,sum(h for c,h in P.values())))
for a,c,h,n,e in sorted(B,key=lambda b:-b[1])[:N]:
    if h: print('%x-%x %5.1f %%  %6d mal  %3d Befehle  %6.1f Takte  %s %s'%(a,e,100*c/S,h,n,c/h,*A[e]))
