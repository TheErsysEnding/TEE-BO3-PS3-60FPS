"""alrun1.py [n]: brightness levels of the second form: sprite alpha below 2^(8-l), picture alpha up to LIM[l] (interpolated values too): does any program change any background?  Then one step more of the picture (deliberate mistake)"""
import subprocess, pickle, collections, sys
H='@BO3@/build/wf2/attack_sprite/pd/'; ID=pickle.load(open(H+'x/cases.pkl','rb'))
r=subprocess.run(['wsl','-e','sh','-c','cd @BO3_WSL@/build/wf2/attack_sprite/pd && for a in 0 1; do for l in 0 1 2 3 4 5 6 7; do echo "LV $l $a"; LV=$l ADD=$a /tmp/atksprite/alpha1 x/cases.bin; done; done'],stdin=subprocess.DEVNULL,capture_output=True,text=True); assert not r.returncode, r.stderr
W=collections.defaultdict(lambda:[0,0,0.,0.,0]); K=None
for z in r.stdout.split('\n'):
    q=z.split()
    if z.startswith('LV'): K=(int(q[2]),int(q[1])); continue
    if len(q)<8: continue
    for key in ((K,'all',int(q[2])),(K,ID[int(q[0])][0][0],int(q[2]))):
        w=W[key]; w[0]+=int(q[3]); w[1]+=int(q[4]); w[2]=max(w[2],float(q[5])); w[3]=max(w[3],float(q[6])); w[4]+=int(q[7])
for k,w in sorted(W.items(),key=str):
    if k[1]=='all': print('one step more' if k[0][0] else 'limits       ','level',k[0][1],'new' if k[2] else 'old','pixels %d, that change a background %d, largest output alpha %.4g of 1/255, largest change %.3g, NaN %d'%(w[0],w[1],w[2]*255,w[3],w[4]))
print('programs with a change at the limits:',{(k[1],k[0][1],'new' if k[2] else 'old'):w[1] for k,w in W.items() if k[1]!='all' and not k[0][0] and w[1]})
