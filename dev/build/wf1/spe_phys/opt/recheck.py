"""recheck.py prefix: looks at a finished overlay file again with the checker of today (the ways come from the same selection, the code only from the file)"""
import sys; from mkover import *; import check as C, contextlib, io
pre=sys.argv[1]; o=dict(x.split('=') for x in sys.argv[2:]); path=np.fromfile('../path_physr.bin',np.uint16); J=json.load(open(pre+'.json')); O=words(open(pre+'_ovl.bin','rb').read()); ovl=int(J['ovl'],16)
q=dict(maxlen=450,keep=0.4,dens=45,size=32768); q.update(o)
with contextlib.redirect_stdout(io.StringIO()): p,done=make(q,path,'../v/re')
code={ovl+4*k:w for k,w in enumerate(O)}; T=[O[16+4*k:20+4*k] for k in range(200)]; T=T[:[x[0] for x in T].index(0)]; back={target(dec(n),a):a for a,n,old,_ in T if a!=G.STATE}; ways={r.head:r.b for r in done}; n=bad=0
for at,pc in sorted(back.items()):
    b=ways.get(pc)
    if b is None: print('no way known for %x'%pc); bad+=1; continue
    try: n+=C.check(p,b.pcs,b.endpc,code,at,back,(0x15940,0x15cb0))
    except C.Wrong as e: bad+=1; print('WRONG %x: %s'%(pc,str(e)[:300]))
print(pre,len(back),'traces',n,'ways out',bad,'wrong')
