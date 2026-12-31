"""zpicn.py name yaw [n]: like zpic.py, but n pictures old/new in turns in ONE pause; prints for every pair of the same kind the number of differing pixels, so that a difference old/new can be told from movement in the picture (old/old, new/new)"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
import itertools; from zpic import *
f=ftp(); n=int(ARG[2]) if len(ARG)>2 else 8; yaw=int(ARG[1]); P=[]; on=[i%2 for i in range(n)]
try:
    send(f,'tp 857 -5331 128 0 %d; wait 1500; pad 150 0008; wait 2500'%yaw,30,3)
    for i,k in enumerate(on): apply(f,k,ALL); P.append(shot(f,'%s_%d_%02d%s'%(ARG[0],yaw,i,'neu' if k else 'alt')))
finally: apply(f,1,ALL); print(send(f,'pad 150 0008; wait 800; where',20,2).strip()[-90:]); f.quit()
menu=[bool(np.abs(p[20:60,60:180]).max(2).mean()>60) for p in P]; print('Menue:',[int(m) for m in menu])
for a,b in itertools.combinations(range(n),2):
    if menu[a]!=menu[b]: continue
    d=np.abs(P[a]-P[b]).max(2)
    if menu[a]: d[:250,:300]=0; d[:140]=0; d[670:]=0
    y,x=np.where(d>2); print('%d%s/%d%s %s max %d, >2: %d, >8: %d %s'%(a,'neu' if on[a] else 'alt',b,'neu' if on[b] else 'alt','Menue' if menu[a] else 'ohne ',d.max(),len(y),(d>8).sum(),[(int(i),int(j),int(d[j,i])) for j,i in zip(y,x) if d[j,i]>8][:4]))
