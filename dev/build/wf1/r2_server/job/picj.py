"""picj.py snap form ..: whole pictures of the main thread with REAL job queues: zm_t35s.elf as it is against zm_t35s.elf + the new job adder (form = name of a source file here); every job that comes out of the queues
(queue, order, all words, arguments) and all memory behind it must be the same, except the unused rest of the nodes. The machines run one after the other (memory of the PC)"""
import sys; sys.path[:0]=['@BO3@/build/wf1/r2_server','@BO3@/build/wf1/leaf_sys']; import sv, mk, jobq, struct, re, time
D='@BO3@/build/wf1/r2_server/job/'; AT=0xd42000; SNAP=sys.argv[1]; FORMS=sys.argv[2:]
def bld(f,at=AT,**defs):
    p=D+f+'.S'; o=D+'ppcout/'+f; s=open(p,encoding='utf8').read(); T={'a'+k:int(k,16) for k in re.findall(r'\ba([0-9a-f]{5,7})\b',s)}; B=mk.BIN
    mk.run(B+'gcc.exe','-c','-x','assembler','-mcpu=cell','-maltivec',*['-Wa,--defsym,%s=%d'%(k,v) for k,v in defs.items()],'-o',o+'.o',p)
    mk.run(B+'ld.exe','-m','elf64_lv2','-nostdlib','-e','_start','-Ttext',hex(at),*[x for k,v in T.items() for x in ('--defsym','%s=%#x'%(k,v))],'-o',o+'.elf',o+'.o'); mk.run(B+'objcopy.exe','-O','binary',o+'.elf',o+'.bin')
    b=open(o+'.bin','rb').read(); return b,{l.split()[2]:int(l.split()[0],16) for l in mk.run(B+'nm.exe',o+'.elf').splitlines() if len(l.split())==3}
def go(extra):
    m=sv.mk(SNAP,who='main',clean=1,extra=extra); log=[]; jobq.prep(m,log); out=[]
    for i in range(2):
        del log[:]; r=m.call(0x1e4de4,limit=10**8,check=False); jobq.drain(m,log); x=m.r32(0xe04b90)+0x2f4c; m.w32(x,m.r32(x)+20)
        L=[]
        for q,w,b in log:
            n=m.r32(w[7]+4) if w[7] else 0; L.append((q,w if n<=72 else w[:1]+w[2:],b[48:48+n] if n<=72 else m.read(w[1],n),b[120:]))
        out.append((r.stop,r.n,L))
    N=set(); n=[m.r32(q+24) for q in m.QV]; x=m.r32(0xe464a0)
    while x and len(n)<20000: n.append(x); x=m.r32(x)
    for z in n: N.update(range(z+16,z+144))
    c={a+i:b[i] for a,o,b in m.changed() for i in range(len(b)) if not (AT<=a+i<AT+0x4000 or 0xe8000000<=a+i<0xe8001000 or a+i in (0xd20128,0xd20129,0xd2012a,0xd2012b))}
    m.close(); return out,c,N,len(n)
t=time.time(); A=go(()); print(SNAP,'old',[(x[0],x[1],len(x[2])) for x in A[0]],'nodes',A[3],'%.0f s'%(time.time()-t),flush=True)
for f in FORMS:
    b,y=bld(f); e=y.get('ja_3a0') or y['jt_'+f[-1]]; B=go([(AT,b),(0xd20128,struct.pack('>I',0x48000000|(e-0xd20128)&0x3fffffc))])
    ok=[p[2]==q[2] for p,q in zip(A[0],B[0])]; ca,cb=A[1],B[1]; d=sorted(x for x in set(ca)|set(cb) if ca.get(x,-1)!=cb.get(x,-1)); e=[x for x in d if x not in A[2] and x not in B[2]]
    print(SNAP,f,[(x[0],x[1],len(x[2])) for x in B[0]],'jobs the same',ok,'different bytes: %d in the unused rest of nodes, %d elsewhere'%(len(d)-len(e),len(e)),['%x:%s/%s'%(x,ca.get(x),cb.get(x)) for x in e[:12]],'nodes',B[3],flush=True)
