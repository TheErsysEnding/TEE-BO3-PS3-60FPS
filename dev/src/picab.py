"""picab.py name scene,scene n "name=command,command" "name=command,command": picture comparison of two states of the running game (for example "alt=words 0" "neu=words 1") in scenes frozen with the pause menu (scenes as in pausab.py).
Takes n pictures in turns alt neu alt neu ... in ONE pause and prints for every pair the largest difference and the number of pixels with a difference above 2 and above 8 (of 255), so that a difference old/new can be told from
what moves in the picture by itself (alt/alt, neu/neu). The pulsing menu fields are left out. Pictures: logs/shots/name_scene_NN_state*.png"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']; sys.stdout.reconfigure(encoding='utf8',errors='replace',line_buffering=True)
import itertools; from zpic import *
SC=[(857,-5331,0),(857,-5331,90),(1400,-5335,180),(857,-5331,180),(1400,-5335,0),(1400,-5335,90),(857,-5331,45),(1400,-5335,270)]
V=[(a.split('=',1)[0],a.split('=',1)[1].replace(',','; ')) for a in ARG[3:]]; n=int(ARG[2]); f=ftp()
for s in map(int,ARG[1].split(',')):
    x,y,yaw=SC[s]; P=[]; on=[i%2 for i in range(n)]
    try:
        send(f,'tp %d %d 128 0 %d; wait 1500; pad 150 0008; wait 2500'%(x,y,yaw),30,3)
        for i,k in enumerate(on): send(f,V[k][1]+'; wait 900',20,1.5); P.append(shot(f,'%s_%d_%02d%s'%(ARG[0],s,i,V[k][0])))
    finally: print(send(f,V[1][1]+'; wait 300; pad 150 0008; wait 800; where',20,2).strip()[-90:])
    menu=[]; rep=[]; R={}                                                     # pictures taken before and after the menu was drawn differ in most pixels: groups; a real difference old/new would give groups with only one state
    for p in P:
        g=next((j for j,q in enumerate(rep) if int((np.abs(p-q).max(2)>8).sum())<100000),None)
        if g is None: g=len(rep); rep.append(p)
        menu.append(g)
    for a,b in itertools.combinations(range(n),2):
        if menu[a]!=menu[b]: continue
        d=np.abs(P[a]-P[b]).max(2)
        d[:250,:300]=0; d[:140]=0; d[670:]=0
        R.setdefault('%s/%s'%tuple(sorted((V[on[a]][0],V[on[b]][0]))),[]).append((int(d.max()),int((d>2).sum()),int((d>8).sum()),(a,b),[(int(i),int(j),int(d[j,i])) for j,i in zip(*np.where(d>8))][:4]))
    print('Szene %d, Gruppen (mit/ohne Menue) %s%s'%(s,menu,'' if all(len({on[i] for i in range(n) if menu[i]==g})==2 or menu.count(g)==1 for g in set(menu)) else '   ACHTUNG: Gruppe nur mit einem Zustand'))
    for k,L in R.items(): print('   %-12s '%k+' | '.join('max %d, >2: %d, >8: %d'%q[:3] for q in L)); w=max(L,key=lambda q:q[2]); print('        groesster Unterschied im Paar',w[3],w[4])
f.quit()
