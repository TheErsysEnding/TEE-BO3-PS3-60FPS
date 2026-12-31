"""dis.py from to [file]: prints a part of a disassembly text (hex addresses inside the program, it runs at 0x4000)"""
import sys,re
F={'lit':'@BO3@/build/wf2/order/part/out/r_draw_lit.txt','lit19':'@BO3@/build/spe/new/r_draw_lit.txt','lit0':'@BO3@/build/spe/r_draw_lit.txt','skin':'@BO3@/build/wf2/order/part/out/r_model_skin.txt','cull':'@BO3@/build/wf2/order/cull/cull.txt'}
a,b=int(sys.argv[1],16),int(sys.argv[2],16); f=F.get(sys.argv[3] if len(sys.argv)>3 else 'lit',sys.argv[3] if len(sys.argv)>3 else '')
for l in open(f,encoding='utf8',errors='replace'):
    m=re.match(r'\s*([0-9a-f]+):\t([0-9a-f ]+)\t(.*)',l)
    if m and a<=int(m[1],16)<b: print('%5s %s %s'%(m[1],m[2].replace(' ',''),re.sub(r'\s+',' ',m[3])))
