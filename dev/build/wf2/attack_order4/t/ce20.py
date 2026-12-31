import sys,struct; import numpy as np; sys.path[:0]=['@BO3@/src','@BO3@/src/layout','@BO3@/src/patch']
from seg import off
f=np.memmap('@BO3@/build/patch/zm_t35s.elf','u1','r'); a=0x10000; b=0xb7f000
w=np.frombuffer(f[off(f,a):off(f,a)+(b-a)//4*4].tobytes(),'>u4')
hit=[]
for i in np.flatnonzero(((w&0xffff)==0xce20)&np.isin(w>>26,[12,13,14,24,32,33,36])):
    r=(int(w[i])>>16)&31
    for j in range(i-1,max(i-12,0),-1):
        if (int(w[j])>>26)==15 and ((int(w[j])>>21)&31)==r: 
            if (int(w[j])&0xffff)==0xe1: hit.append((a+4*i,int(w[i])))
            break
print([(hex(x),hex(y)) for x,y in hit])
