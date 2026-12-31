"""mutate.py [n] [seed]: damages one bit of the new code and lets the checker look; everything it does not find is listed"""
import random, sys; from mkover import *; import check as C, contextlib, io
n=int(sys.argv[1]); random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 1); path=np.fromfile('../path_physr.bin',np.uint16)
with contextlib.redirect_stdout(io.StringIO()): p,done=make(dict(maxlen=450,keep=0.4,dens=45,size=0x8000),path,'../v/mut')
h=64+16*(len(done)+2); at=0x37000+h; W,head=link(p,done,at); code={at+4*k:w for k,w in enumerate(W)}; back={a:pc for pc,a in head.items()}; rom=(0x15940,0x15cb0)
own=[]                                                                                  # words of every trace (main way and its stubs)
for r in done:
    q=[(r.addr,r.nwords)]+[(x[0],x[3]) for x in r.stubaddr.values() if x]; own.append([a+4*k for a,m in q for k in range(m)])
found=same=0; miss=[]
for t in range(n):
    j=random.randrange(len(done)); r=done[j]; a=random.choice(own[j]); b=random.randrange(32); w=code[a]; i=dec(w)
    if i.op in('nop','lnop','hbrr','hbr','hbra'): same+=1; continue
    c=dict(code); c[a]=w^1<<b
    try: C.check(p,r.b.pcs,r.b.endpc,c,r.addr,back,rom); miss.append((a,b,text(i,a),text(dec(c[a]),a)))
    except C.Wrong as e: found+=1
    except Exception as e: found+=1; print('   exception %s at %x %s -> %s'%(type(e).__name__,a,text(i,a),text(dec(c[a]),a)))
print('%d found, %d in hints/nops, not found %d'%(found,same,len(miss)))
for a,b,x,y in miss: print('  %x bit %d: %s -> %s'%(a,b,x,y))
