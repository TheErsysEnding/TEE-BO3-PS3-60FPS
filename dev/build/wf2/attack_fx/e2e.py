"""e2e.py finished.elf [r20c|fire|r20]: runs my part out of a FINISHED patched executable (all parts of version 20 in it) in the PPE interpreter:
the branch in 24a86c is followed, every byte that the patch changes in the executable is laid over the snapshot; same checks as t_fxp.py (first half)"""
import sys,struct,json
elf=sys.argv[1]; sn=sys.argv[2] if len(sys.argv)>2 else 'r20c'
s=open('t_fxp.py',encoding='utf8').read().split("x=next(x for x in L if '#84eaf22a' in x['name']); m,w=case(")[0]
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
rep("A=sys.argv[1:]","A=[%r]"%sn)
i=s.index("b,sym=pl.build("); j=s.index("\n",i); s=s[:i]+'''
def segs(p):
    d=np.memmap(p,np.uint8,'r'); ph=int.from_bytes(bytes(d[32:40]),'big'); n=int.from_bytes(bytes(d[56:58]),'big'); O={}
    for i in range(n):
        t,fl,o,va,pa,fs,ms,al=struct.unpack('>IIQQQQQQ',bytes(d[ph+56*i:ph+56*i+56]))
        if t==1 and fs: O[va]=d[o:o+fs]
    return O
E=segs(ELF); B=segs(ppcrun.BASE); PJ=json.load(open(ELF.replace('.elf','.parts.json')))['parts']['fxp_fxp']; AT=int(PJ['at'],16); WK=int(PJ['work'],16)
def eread(a,n):
    for va,d in E.items():
        if va<=a<va+len(d): return bytes(d[a-va:a-va+n])
b=eread(AT,PJ['size']); w=int.from_bytes(eread(0x24a86c,4),'big'); assert w>>26==18 and w&3==1; tgt=0x24a86c+((w&0x3fffffc^0x2000000)-0x2000000); assert tgt==int(PJ['sym']['.fxp_end'],16); sym={'.fxp_end':tgt}
print('24a868 %s 24a86c %08x -> %x, code %x + %d, work %x'%(eread(0x24a868,4).hex(),w,tgt,AT,len(b),WK)); CH=[]
for va,d in E.items():
    o=next((x for v,x in B.items() if v==va),None)
    if o is None: CH.append((va,bytes(d))); continue
    n=min(len(o),len(d)); q=np.flatnonzero(np.asarray(o[:n])!=np.asarray(d[:n])); 
    if len(q):
        c=np.flatnonzero(np.diff(q)>64); st=np.r_[q[0],q[c+1]]; en=np.r_[q[c],q[-1]]+1
        CH+=[(va+int(x),bytes(d[int(x):int(y)])) for x,y in zip(st,en)]
    if len(d)>n: CH.append((va+n,bytes(d[n:])))
print(len(CH),'changed ranges,',sum(len(x[1]) for x in CH),'bytes')
'''.replace('ELF',repr(elf))+s[j:]
rep("m.write(AT,b); m.write(WK,bytes(NW))","[m.write(a,x) for a,x in CH]; m.write(WK,bytes(NW))")
rep("    if short: m.write(STUB,S2.rd(STUB,0x90)); m.write(0xdc8400,S2.rd(0xdc8400,32))","    pass #")
open('x/e2e_run.py','w',encoding='utf8',newline='\n').write("import json\n"+s)
sys.argv=['x']; exec(compile(open('x/e2e_run.py',encoding='utf8').read(),'x/e2e_run.py','exec'))
