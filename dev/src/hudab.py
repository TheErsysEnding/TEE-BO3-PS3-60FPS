"""hudab.py rounds fire(0/1) set,set,...   the shorter display code switched on and off in the single-zombie scene (quietab.py); set = names joined with + out of push pop draw lay opac mat, or alle"""
import sys; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import hudlab,ldfile; from ps3 import *; from remote import send
code,on,off=hudlab.make(int(A[3]) if len(A)>3 else 6); f=ftp(); a=send(f,'; '.join('r32 %x 1'%x for x in(0x796580,0x796c68,0x796f58,0x795ca8,0x795df8,0x7c2c30)),10,1); assert all(x in a for x in('f821fe81','f821ff81','807b00b0','f8810018','f821ff51')),a
ldfile.load(f,[(hudlab.WORK,bytes(5248)),(hudlab.AT,code)]); f.quit(); O='; '.join(off.values()).replace('; ',',')
V=['normal='+O]+['%s=%s'%(s,(O+'; '+'; '.join(on[k] for k in (on if s=='alle' else s.split('+')))).replace('; ',',')) for s in A[2].split(',')]
sys.argv=['quietab.py',A[0],A[1]]+V; exec(compile(open('@BO3@/src/quietab.py',encoding='utf8').read(),'quietab.py','exec'))
