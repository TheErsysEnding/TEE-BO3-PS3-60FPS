"""stackh.py: how deep can the stack of a drawing job be when the function that sends a piece (the place of the hook) is called? Direct calls from the machine code, indirect calls through every function whose address stands in the data of the program or is loaded with ila."""
import sys,struct; import stack as S
sys.setrecursionlimit(100000)
for j,e,hook,FL in (('t33_depth',0x19300,0x14d80,'depth'),('t33_sm',0x17700,0x12918,'sm'),('t33_bsp',0x16400,0x11510,'bsp')):
    I,info,deep,ptr=S.analyse(j,e); d=open('img/%s.bin'%j,'rb').read(); T={}
    for i in range(e-0x4000,len(d)-3,4):
        v,=struct.unpack_from('>I',d,i)
        if 0x4010<=v<e and v%8==0 and v in I and (I[v-4][0] in('bi','nop','lnop','stop','br') or v in info): T.setdefault(v,[]).append(0x4000+i)
    G=sorted(set(T)|set(ptr))
    # functions of the tables that stack.py has not looked at
    import types
    def body(f): return info.get(f)
    miss=[g for g in G if g not in info]
    if miss:
        # analyse again with them as functions
        src=open('stack.py').read().replace("ptr=collections.defaultdict(list)","ptr=collections.defaultdict(list); fn|=set(EXTRA)",1); m=types.ModuleType('s2'); m.EXTRA=miss; exec(compile(src.split("if __name__")[0],'s2','exec'),m.__dict__); I,info,deep,ptr=m.analyse(j,e)
        for g in miss:
            if g not in info: print('not analysed %x'%g)
    # D(f): deepest way from the start of f to the call of the hook, direct calls only
    memo={}
    def D(f,path=()):
        if f==hook: return (0,())
        if f in memo: return memo[f]
        if f in path or f not in info: return None
        b=None
        for a,t,sp in info[f][1]+info[f][3]:
            x=D(t,path+(f,))
            if x and (b is None or -sp+x[0]>b[0]): b=(-sp+x[0],((a,t),)+x[1])
        memo[f]=b; return b
    R=[(D(g)[0],g) for g in G if g in info and D(g)]; R.sort(reverse=True)
    print('==',j,'functions in tables',len(T),'by ila',len(ptr),'; those that reach the hook directly:',' '.join('%x:%d'%(g,x) for x,g in R[:14]))
    ent=D(0x4010); print('   from the start of the job, direct calls only:',ent and ent[0])
    # indirect call sites: depth of the site inside of its function, and how deep that function itself can lie
    U={}
    def up(f,dep,path):         # depth at the entry of f, over direct callers
        if U.get(f,-1)>=dep or len(path)>40: return
        U[f]=dep
        for a,t,sp in info[f][1]+info[f][3]:
            if t in info and t not in path: up(t,dep-sp,path+(t,))
    up(0x4010,0,(0x4010,)); gen=0; big=R[0][0] if R else 0
    for gen in range(1,5):
        sites=[(U[f]-sp,a,f) for f in U for a,o,sp in info[f][2]]; m=max(sites); print('   round %d: deepest indirect call at depth %d (%x in %x); then the longest way to the hook: %d -> lowest stack at the hook %x'%(gen,m[0],m[1],m[2],m[0]+big,0x3fdc0-m[0]-big))
        old=dict(U)
        for g in G:
            if g in info: up(g,m[0],(g,))
        if U==old: break
