"""profsplit.py name logfile: splits the profiles of hitprof2.py by the side of the street (the two views cost differently): logs/zm6/<name>_<mode>_s<side>.prf/.prj, frame time = mean over the blocks of that side"""
import sys,re,json,collections; D='@BO3@/logs/zm6/'; name,log=sys.argv[1:3]
B=collections.OrderedDict()
for m in re.finditer(r'^\d+ (\S+)\s+Seite (\d) ([\d.]+) ms = [\d.]+ FPS, (\d+) Proben, Schaden (-?\d+)',open(log,encoding='utf8').read(),re.M): B.setdefault(m[1],[]).append((int(m[2]),float(m[3]),int(m[4]),int(m[5])))
for mode,L in B.items():
    d=open(D+name+'_'+mode+'.prf','rb').read(); J=json.load(open(D+name+'_'+mode+'.prj')); r=4*(4+J['words']*len(J['threads'])); assert len(d)==r*sum(x[2] for x in L),(len(d)/r,sum(x[2] for x in L)); o=0; S={}
    for s,ms,n,h in L: S.setdefault(s,[b'',[],0,0]); q=S[s]; q[0]+=d[o:o+n*r]; q[1].append(ms); q[2]+=h/120; q[3]+=n*4e-4; o+=n*r
    for s,q in S.items():
        J2=dict(J,frame_ms=sum(q[1])/len(q[1])); open(D+'%s_%s_s%d.prf'%(name,mode,s),'wb').write(q[0]); json.dump(J2,open(D+'%s_%s_s%d.prj'%(name,mode,s),'w')); print('%-8s Seite %d: %d Bloecke, %.2f ms, %d Proben, Treffer je s etwa %.1f'%(mode,s,len(q[1]),J2['frame_ms'],len(q[0])//r,q[2]/max(1,len(q[1])*2.4)))
