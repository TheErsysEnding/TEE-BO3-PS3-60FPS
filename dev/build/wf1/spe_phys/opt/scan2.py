import sys, itertools; from mkover import *
path=np.fromfile('../path_physr.bin',np.uint16); n=0
for c in [(300,.3,45),(300,.3,55),(200,.3,50),(200,.5,45),(300,.5,45),(450,.4,45),(150,.4,45),(300,.6,40)]:
    o=dict(maxlen=c[0],keep=c[1],dens=c[2],size=0x8000)
    make(o,path,'../v/s%d'%n); print('   s%d'%n,c,flush=True); n+=1
