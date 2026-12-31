import sys
src=open('@BO3@/build/wf2/fx/lit/t_all.py',encoding='utf8').read().split("b0, n0 = prog(True)")[0]; exec(src)
G={n:{int(p[0],16) for k,v in P.items() if k.startswith(n) for p in v['places']} for n in ('ord','mod','fxl')}
m=Mem()
BL=[(a,b+bytes(-len(b)%16)) for a,b in B if a!=WKF]; W0=BL+[(WKF,bytes(16))]
for tag,use in (('ord',('ord',)),('mod',('mod',)),('none',()),('beide',('ord','mod'))):
    d=bytearray(img0); n=0
    for a,w in ALLV:
        if EXE<=a<EXE+len(d) and any(a in G[u] for u in use): struct.pack_into('>I',d,a-EXE,w); n+=1
    if build('w'+tag,bytes(d)): sys.exit('compile')
    for sn,fd in (('fire',0x1997400),('fire',0x1a8ac80)):
        for kind in (14,2):
            try: a,=multi('w'+tag,bytes(d),[dict(fd=fd,kind=kind,put=W0 if use else [])],m,dump=0x100000); print(tag,n,'words',sn,'%x'%fd,'list',kind,'runs: %.3f ms'%(a.cyc/3.192e6))
            except SystemExit as e: s=str(e); print(tag,n,'words',sn,'%x'%fd,'list',kind,'STOP',s[s.find('\n')+1:][:70].replace('\n',' | '))
            except AssertionError as e: print(tag,'%x'%fd,kind,'assert',e)
