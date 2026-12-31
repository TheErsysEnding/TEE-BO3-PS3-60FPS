"""mklive.py folder: copies the newest build into <folder>/ and writes its live.json"""
import json, sys; V=sys.argv[1]; O='@BO3@/build/wf1/spe_fx/'
J=json.load(open(O+'ov/out/live.json')); open(O+V+'/fx1.bin','wb').write(open(O+'ov/out/live.bin','rb').read())
C={"note":"; ".join('%s: new w32 %x %x, old w32 %x %x'%(n,q['record'],q['stub'],q['record'],q['img']) for n,q in J['prog'].items()),"at":"%x"%J['ea'],"work":"2c9b900","parts":{"fx1":{"files":["build/wf1/spe_fx/%s/fx1.S"%V],"places":[]}},"variants":{"0":[],"1":["fx1"]}}
json.dump(C,open(O+V+'/live.json','w',newline='\n'),indent=1); print(C['note'], J['size'])

open(O+V+'/fx1.S','w',newline='\n').write('# spe_fx: stubs and blocks of the changed effect programs (ov/ov.c, ov/mk.py): %s\n.text\n.balign 128\nfx_block: .incbin "%s%s/fx1.bin"\n.balign 128\n'%(', '.join(J['prog']),O,V))
