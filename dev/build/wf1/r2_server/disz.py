"""dis.py from to: disassembles zm_t35s.elf (our own code too)"""
import sys, subprocess; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import mk
a,b=int(sys.argv[1],16)&~3,int(sys.argv[2],16); import struct
mk.oldword(0x10200); f=mk._E['f']
for t,fl,o,v,q,fs in mk._E['s']:
    if t==1 and v<=a<v+fs: open(mk.D+'t/dis.bin','wb').write(f[o+a-v:o+b-v]); break
r=subprocess.run([mk.BIN+'objdump.exe','-b','binary','-m','powerpc:common64','-EB','-D','--adjust-vma=%#x'%a,mk.D+'t/dis.bin'],capture_output=True,text=True).stdout
J=mk.PJ; S={}
for n,q in J['parts'].items():
    for k,v in (q.get('sym') or {}).items(): S[int(v,16) if isinstance(v,str) else v]=n+':'+k
for l in r.splitlines()[7:]:
    q=l.split('\t')
    if len(q)<3: continue
    x=int(q[0].strip(' :'),16)
    if x in S: print('      <%s>'%S[x])
    print('%x %s'%(x,' '.join(q[2:])))
