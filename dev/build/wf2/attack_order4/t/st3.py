import sys,re,collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *
sc=Scene('r20',0); m=sc.m
for f,a,n,o in sc.regs:
    if f=='-': continue
    try: d=np.memmap(f,'u1','r',offset=o,shape=(n,))
    except Exception as e: print(f,hex(a),e); continue
    k=n//4; w=d[:4*k].view('>u4'); 
    for pat in ((0x18128812,0xc),(0x18008800,0xc),(0x18128812,0xd),(0x18129012,0xd)):
        h=np.flatnonzero((w[:-1]==pat[0])&(w[1:]==pat[1])); 
        if len(h): print('%x..%x'%(a,a+n),'%x %x'%pat,len(h),['%x'%(a+4*int(i)) for i in h[:6]])
