"""jobq.py snap: main thread, two pictures with REAL job queues (taken out at every wait with the game's own 965820, PPE jobs are not run): how many jobs, of which kind, added from where, how many directly one after the other"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); sys.path.insert(0,'@BO3@/build/wf1/leaf_sys'); import sv, collections, struct, repair
M=0xffffffff; Q0=(0xe467d0,0xe46790,0xe46750,0xe46810,0xe46850,0xe46890,0xe468d0,0x212b6a0,0x38f79e50); ADD=(0xd20100,0xd20110,0xd20120,0xd20128)
def drain(m,log,BUF=0xe8000000):
    n=0
    for q in m.QV:
        while 1:
            t=m.call(0x965820,q+8,BUF,limit=10**6)
            if not t.regs.r[3]&M: break
            b=m.read(BUF,128); w=struct.unpack('>12I',b[:48]); log.append((q,w,b)); n+=1
    return n
def prep(m,log):
    m.unhook(0x9653f4); m.map(0xe8000000,0x1000); m.QV=[q for q in Q0 if m.r32(q+40) and m.r32(q+8)]
    for a in (0x192ec,0x61e640,0x61e10c): m.hook(a,py=lambda mm:(drain(mm,log),0)[1],args=0)
    m.QV,tx=repair.queues(m); m.keep(); return tx
if __name__=='__main__':
    snap=sys.argv[1]; m=sv.mk(snap,who='main'); log=[]; print(prep(m,log)); C=[]
    def ent(k):
        def h(mm): r=mm.regs.r; C.append((k,r[3]&M,[x&M for x in r[4:8]],mm.regs.lr&M,mm.regs.pc)); return 'original'
        return h
    for a in ADD: m.hook(a,py=ent(a),args=0,log=False)
    for i in range(2):
        C.clear(); log.clear(); r=m.call(0x1e4de4,limit=10**8,check=False); drain(m,log); print('picture',i,m.where(r)[:70] if not r.ok else 'ok',r.n,len(C),'adds',len(log),'taken out'); x=m.r32(0xe04b90)+0x2f4c; m.w32(x,m.r32(x)+20)
    K=collections.Counter(); run=[]; 
    for k,d,a,lr,pc in C: K[(d,lr)]+=1
    def fnm(a): return m.name(a)
    for (d,lr),n in K.most_common(60):
        w=m.r32(d,8); t=m.r32(w[0],8); print('%4d  def %x size %d queue %x type %x [%s] from %s'%(n,d,w[1],w[5],w[0],' '.join('%x'%x for x in t[:7]),fnm(lr)))
    # runs of the same kind from the same place
    runs=[]; 
    for c in C:
        if runs and runs[-1][0]==(c[1],c[3]): runs[-1][1]+=1
        else: runs.append([(c[1],c[3]),1])
    print('runs:',collections.Counter(x[1] for x in runs).most_common(20)); print('queues',collections.Counter('%x'%x[0] for x in log))
