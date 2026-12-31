"""largest stack depth of every function (frames of the callees added), recursion is reported"""
from prog import *; sys.path.insert(0,'..'); from lst import image
def depth(k,te,start,skip=()):
    p=Prog(image(k),text_end=te); F=set([start])
    for j,i in enumerate(p.I):
        a=p.base+4*j
        if i.op in('brsl','brasl'): F.add(target(i,a))
        if i.op=='ila' and p.base<=i.imm<te and not i.imm&7: F.add(i.imm)
    for w in p.W[(te-p.base)>>2:]:
        if p.base<=w<te and not w&3: F.add(w)
    F=sorted(f for f in F if f is not None and p.base<=f<te); E=dict(zip(F,F[1:]+[te])); memo={}; rec=[]; ind=[]
    def d(f,st):
        if f in memo: return memo[f]
        if f in st: rec.append([hex(x) for x in st[st.index(f):]]); return (0,())
        if f not in E: return (0,())
        # walk the function (flow inside [f,end) and tail jumps)
        seen=set(); work=[(f,0)]; best=(0,()); fr=0
        while work:
            a,cur=work.pop()
            while a not in seen and p.base<=a<te:
                seen.add(a); i=p.ins(a); o=i.op; t=target(i,a) if o in BR else None
                if o=='ai' and i.rt==1 and i.ra==1: cur-=i.imm
                elif o=='a' and i.rt==1 and 1 in(i.ra,i.rb):
                    r=i.rb if i.ra==1 else i.ra; q=[p.ins(x).imm for x in range(a-4,max(f,a-400),-4) if p.ins(x).op=='il' and p.ins(x).rt==r][:1]
                    if q and q[0]<0: cur-=q[0]
                    elif not q: print('  unknown frame at %x'%a)
                elif i.dst==1 and o not in('lqd','ai','a'): print('  r1 written at %x %s'%(a,text(i,a)))
                fr=max(fr,cur)
                if o in('brsl','brasl'):
                    if t in skip: a+=4; continue
                    x=d(t,st+(f,)); 
                    if cur+x[0]>best[0]: best=(cur+x[0],(t,)+x[1])
                elif o in('bisl','bisled'): ind.append(hex(a))
                elif o in('br','bra'):
                    if t in E and t!=f and not f<=t<E[f]:
                        x=d(t,st+(f,))
                        if cur+x[0]>best[0]: best=(cur+x[0],(t,)+x[1])
                        break
                    a=t; continue
                elif o in('brz','brnz','brhz','brhnz'): work.append((t,cur))
                elif o in('bi','iret','stop'): break
                a+=4
        r=max((fr,()),best); memo[f]=r; return r
    r=d(start,()); return r,memo,rec,ind,E
if __name__=='__main__':
    sys.setrecursionlimit(10000)
    r,memo,rec,ind,E=depth('phys',0x15940,0x4010,skip=(0xdf38,)); print('phys without df38: %x'%r[0],[hex(x) for x in r[1]],'recursion',rec[:5],'indirect',ind)
    r,memo,rec,ind,E=depth('phys',0x15940,0xdf38); print('phys df38: %x'%r[0],[hex(x) for x in r[1]],'recursion',rec[:8],'indirect',ind)
    r,memo,rec,ind,E=depth('coll',0x12b30,0x4010); print('coll all: %x'%r[0],[hex(x) for x in r[1]],'recursion',rec[:8],'indirect',ind)
