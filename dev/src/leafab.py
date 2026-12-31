import sys; sys.path.insert(0,'@BO3@/src')
from abw import *; import leaf, cload, ldfile
f=ftp(); V=[('Original','code 985658 %x; code 985580 %x'%(leaf.B0,leaf.X0))]; leaf.cull(f,'off')
for i,a in enumerate((0,256,512)):
    at=0xdcc000+0x400*i; src=open(leaf.P+'cull.S',encoding='utf8').read().replace('AHEAD',str(a)).replace(' .text\n',' .text\n .globl _start\n_start: nop\n',1); t='@BO3@/build/leaf/cull%d.S'%i; open(t,'w',newline='\n').write(src); b,s=cload.build([t],at,[],'cull%d'%i); assert len(b)<=0x400; ldfile.load(f,[(at,b)])
    V.append(('neu, voraus %d'%a,'code 985658 %x; code 985580 %x'%(leaf.br(0x985658,s['cull_ball']),leaf.br(0x985580,s['cull_box']))))
abw(f,V,28,1500); f.quit()
