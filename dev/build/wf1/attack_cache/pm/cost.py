"""cost.py form ..: one SPE, one job at a time, nobody else: number of waited transfers (bus round trips) of an idle round, from the finding of the job to its start, and of its end"""
import pmtest, pmsim as p, sys, random, struct
for f in sys.argv[1:]:
    im,ext=pmtest.image(f.split(',')); out=[]
    for q in (0xe46810,0xe46850):
        for same in (0,1):
            S=pmtest.Sys(5,im,ext,nspe=1,njobs=6,adders=1,takers=0,leave=0,queues=(q,q)); S.nt=1 if same else 3; sp=S.spe[0]; sp.work=0; g=S.T[0]; add=S.T[1]; log=[]; orig=sp.mfc
            def mfc():
                c=sp.ch[21]&255; log.append(('g%d'%sp.ch[19] if c==0x40 else 'p%d'%sp.ch[19] if c==0x20 else {0xd0:'LL',0xb4:'SC'}[c])+(':%x'%(sp.ch[18]>>7<<7) if c in(0xd0,0xb4) else '')); return orig()
            sp.mfc=mfc
            for i in range(400): next(g)
            r0=sp.cnt['rounds']; log.clear()
            for i in range(300): next(g)
            idle=len(log)/max(1,sp.cnt['rounds']-r0)
            for _ in add: pass                                # all jobs in the queue
            n=len(sp.jobs); res=[]
            while len(sp.jobs)<5:
                log.clear(); m=len(sp.jobs)
                for x in g:
                    if len(sp.jobs)>m: break
                res.append((len(log),len([x for x in log if x[0]=='g' and int(x[1:])>=1024]),list(log)))
            print(f,'queue %x'%q,'same program' if same else 'programs change','| idle round %.1f'%idle,'| from job to job (end of one, start of the next):',[x[:2] for x in res[1:]],res[2][2] if q==0xe46810 and same else '')
