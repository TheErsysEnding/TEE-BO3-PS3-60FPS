"""mk.py : input of the strict simulator (copy of attack_models_b/sim) for the job r_draw_lit: run/lit_o.img (program of zm_t33s), run/lit_n.img (with my words), run/blob.bin = filt.bin + lit.bin, run/blobw.bin = with the driver without the repair"""
import sys, os; sys.path[:0]=['@BO3@/build/wf2/models/v2/lit','@BO3@/build/wf2/models/v2']; import mklit
H='@BO3@/build/wf2/models/v2/'; D=H+'strict/run/'; F=open(H+'filt/filt.bin','rb').read(); assert len(F)%128==0; EA=0xd98000
for suf,img in (('',H+'hook/lit_bo3zmt33s.bin'),('0',mklit.IMG)):
    open(D+'lit%s_o.img'%suf,'wb').write(open(img,'rb').read()); open(D+'lit%s_n.img'%suf,'wb').write(mklit.image(mklit.build(),EA+len(F),img))
open(D+'blob.bin','wb').write(F+open(H+'lit/lit.bin','rb').read())
if os.path.exists(H+'lit/wrong/lit.bin'): open(D+'blobw.bin','wb').write(F+open(H+'lit/wrong/lit.bin','rb').read())
for s in ('r20c33','fire33'): open(D+s+'.txt','w',newline='\n').write(open('@BO3@/build/wf2/attack_models_b/sim/run/%s.txt'%s).read())
print('ok',len(F))
