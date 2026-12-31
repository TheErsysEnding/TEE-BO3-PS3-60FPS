"""ext.py: takes SPE code out of the original file and disassembles it: name address bytes ls"""
import subprocess, re, sys
sys.path.insert(0,'@BO3@/src/ppc'); import ppcrun
f=open(ppcrun.ORIG,'rb').read(); OD='@SDK@/cell/host-win32/spu/bin/spu-lv2-objdump.exe'; D='@BO3@/build/wf1/spe_fx/spe/'
def ext(name,addr,n,ls):
    b=f[addr-0x10000:addr-0x10000+n]; open(D+name+'.bin','wb').write(b)
    r=subprocess.run([OD,'-D','-b','binary','-m','spu','--adjust-vma=%#x'%ls,D+name+'.bin'],capture_output=True,text=True).stdout; o=[]
    for l in r.splitlines():
        m=re.match(r'\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} ){4})\s*(.*)$',l)
        if m: o.append('%s: %s'%(m[1],re.sub(r'\s+',' ',m[3].strip())))
    open(D+name+'.s','w',newline='\n').write('\n'.join(o)+'\n'); print(name,len(b),len(o),b[:16].hex())
ext('mod_a',0xc8aa00,16384,0x1dc00); ext('mod_b',0xc69200,29456,0x1dc00); ext('mod_c',0xc70580,57792,0x1dc00); ext('fx_add_mark',0xd15580,106960,0x4000)
