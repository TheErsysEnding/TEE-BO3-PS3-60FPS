"""t_wake2.py: lost calls. The worker (real code 1807c: takes the lock, says that it sleeps, sleeps) is stopped in front of every instruction, there the main thread puts a job only this worker
may do into its queue and does the real 19158 (after a job) and then the real 192ec (wait for the job, with its loop). When is the worker woken? Compared: the game itself, version 19 (p5), the
part of r2_main, the corrected part, and versions with a mistake put in on purpose"""
import sys, itertools, collections, re, os; sys.stdout.reconfigure(encoding='utf8', errors='replace'); import tst; from tst import *
D='@BO3@/build/wf1/attack_r2_main/'; US=79.8
def cfg(name, src, places=None):
    J={"at":"db8800","work":"2c9d980","parts":{name:{"files":[src],"defs":{"WK":"work+0"},"zero":128,"places":places or [["180ec","48a23b89","bl wk_slp"],["1917c","48daaa09","bl wk_add"],["19338","48daa84d","bl wk_wait"],["1942c","60000000","bl wk_loop"]]}},"variants":{"0":[],"1":[name]}}
    p=D+'bld/'+name+'.json'; json.dump(J,open(p,'w')); return build(p)
src=open(D+'parts/wake.S',encoding='utf8').read()
def mutant(name,*rep,places=None):
    s=src
    for a,b in rep: assert s.count(a)==1,(name,a,s.count(a)); s=s.replace(a,b)
    p=D+'bld/'+name+'.S'; open(p,'w',encoding='utf8',newline='\n').write(s); return cfg(name,p,places)
P3=[["180ec","48a23b89","bl wk_slp"],["1917c","48daaa09","bl wk_add"],["19338","48daa84d","bl wk_wait"]]
O=[(0x1917c,0x48a22cd9),(0x19338,0x48a22b1d)]
V={}
V['game']=([],O); V['p5']=([],[])
B,W=build('@BO3@/build/wf1/r2_main/live.json'); V['r2_main']=(B,W['1'])
B,W=cfg('w_new',D+'parts/wake.S'); V['corrected']=(B,W['1'])
B,W=cfg('w_noloop',D+'parts/wake.S',P3); V['M: no loop']=(B,W['1'])
P4=None
B,W=mutant('w_latenl',(' li 9,8\n stw 0,0(12)\n mtctr 9\n sync\n',' li 9,8\n mtctr 9\n sync\n'),('5: std 12,0x70(1)\n','5: std 12,0x70(1)\n li 0,1\n stw 0,0(12)\n'),places=P3); V['M: late, no loop']=(B,W['1'])
B,W=mutant('w_50nl',(' beq 0,5f\n li 4,50\n',' beq 0,5f\n'),places=P3); V['M: 100 ms, no loop']=(B,W['1'])
B,W=mutant('w_late',(' li 9,8\n stw 0,0(12)\n mtctr 9\n sync\n',' li 9,8\n mtctr 9\n sync\n'),('5: std 12,0x70(1)\n','5: std 12,0x70(1)\n li 0,1\n stw 0,0(12)\n')); V['M: word behind the look']=(B,W['1'])
B,W=mutant('w_nozero',(' li 0,0\n stw 0,0(12)\n b 7f',' b 7f')); V['M: word stays 1']=(B,W['1'])
B,W=mutant('w_50',(' beq 0,5f\n li 4,50\n',' beq 0,5f\n')); V['M: always 100 ms']=(B,W['1'])
def run(name, who, kinds=('own',)):
    B,W=V[name]; m=mach('fire','main',B,W); m.unhook(0x192ec); rec=m.r32(0xded9f8); R=rec+(160 if who=='helper' else 1280); own=R+96
    for nr in (43,47,48,141): m.syscall(nr,ret=0,log=False)
    m.hook(0xa3bbf4,ret=0,log=False); m.hook(0xa3bc14,ret=0,log=False); m.hook(0xa3bc74,stop=True); sig=[]; m.hook(0xa3be54,py=lambda m: sig.append(1) or 0,args=0,log=False)
    SC=0xdc820c; m.hook(SC,stop=True); m.option('tbstep',0); TLS=0x40000000; m.map(TLS-0x10000,0x20000); CNT=0x40008000; ST=0x40007000
    m.w32(TLS-28668,R); m.w32(CNT,0,1); m.keep()
    other=1 if who=='helper' else 0; res=[]
    n0=None
    for osl in (0,1):                              # does the other worker sleep?
        k=0
        while 1:
            hit=False
            for d,g in itertools.product((0,20,400),(3,300)):
                m.reset(); T0=1<<33; ev=[]; sig.clear()
                if osl: m.w32(0xe46710,1); 
                else: m.w32(0xe46710,0)
                if B and name!='p5' and osl: 
                    a=[x for x,b in B if x>0x2000000][0]; m.poke(a+4*other,struct.pack('>I',1))
                m.option('tb',T0)
                w=m.start(0x1807c,(),regs={'r1':ST,'r13':TLS,'r23':R}); slept=None
                if k: r=m.go(w,limit=k,check=False,log=False); w=r.regs; assert r.stop in('limit','stop','addr'),(r.stop,r.msg)
                if k and r.stop!='limit': hit=True; break     # worker is already in the kernel
                # main: job, 19158
                def adv(us): m.option('tb',int(T0+us*US))
                m.poke(own,struct.pack('>I',m.r32(own)+1)); sig.clear(); q=m.call(0x19158,2,check=False); assert q.stop=='ret',(q.stop,q.msg)
                t=0; wt=None; woke=None; pc=None; mr=None; wake_at=None
                def worker_go(t):
                    adv(t); r=m.go(w,check=False,log=False); assert r.stop!='ret' ,'did not sleep'
                    assert r.regs.pc==0xa3bc74,(r.stop,hex(r.regs.pc)); return t,r.regs.r[4]&0xffffffff
                if d==0: sl=worker_go(0)
                else: sl=None
                # wait loop
                t=g; first=True
                while woke is None:
                    if sl is None and t>=d: sl=worker_go(d)
                    if sl and sl[0]+sl[1]<=t: woke=sl[0]+sl[1]; break
                    adv(t); sig.clear()
                    if first: mr=m.start(0x192ec,(CNT,0,1)); first=False
                    else: mr.r[3]=0; mr.pc=SC+4
                    r=m.go(mr,check=False,log=False); mr=r.regs; assert mr.pc==SC,(r.stop,r.msg,hex(mr.pc))
                    if sig and sl: woke=t
                    t+=50
                    if t>2500: woke=99999+max(0,d); break
                res.append((woke-max(0,d),k,d,g,osl))
            if hit: break
            k+=1
    lat=sorted(res,reverse=True); C=collections.Counter(min(9999999,(x[0]//100)*100) for x in res)
    print('%-26s %-7s %4d cases, waits longer than 400 us: %4d, longest %6d us (99999 = nobody calls within 2.5 ms, up to 100 ms) %s'%(name,who,len(res),sum(x[0]>400 for x in res),lat[0][0],['worker stopped at %d, for %d us, wait begins %d us after the job, other asleep %d'%x[1:] for x in lat[:2]]),flush=True); m.close(); return res
if __name__=='__main__':
    for who in sys.argv[1].split(','):
        for n in (sys.argv[2].split(';') if len(sys.argv)>2 else V): run(n,who)
