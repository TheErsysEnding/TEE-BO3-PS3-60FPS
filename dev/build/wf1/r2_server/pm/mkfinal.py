"""mkfinal.py: the new kernel of the job queue as build parts: changed words in the old image + new code of 1.8 / 1.9 KB at any address (fetched by a loader of 19 instructions in 112 unused bytes of the image)
-> final/<n>_ext.bin, final/<n>.S, part_take.json (parts pm_take and pm_kn: only one of them; both need the word of pm_read and replace pm_k1 / pm_k2)"""
import mkimg, json, struct
D='@BO3@/build/wf1/r2_server/pm/'; C={'note':'r2_server: way of an SPE to its next job. ONE of the two parts, on top of pm_read, instead of pm_k1 / pm_k2','at':'dbb000','work':'2c9e200','variants':{'0':[],'1':['pm_take'],'2':['pm_kn']},'parts':{}}
for n,k in (('take',0),('kn',1)):
    im,ext,W,s=mkimg.inplace(k,0x12345680); open(D+'final/%s_ext.bin'%n,'wb').write(ext); open(D+'final/%s.S'%n,'w',newline='\n').write(' .text\n .balign 128\n .globl pm_%s_ext\npm_%s_ext: .incbin "%sfinal/%s_ext.bin"\n .balign 128\n'%(n,n,D,n)); P=[]
    for a,o,w in W:
        if a==0xb0bbdc: assert w==0x32000600; continue
        x='%08x'%w
        if a==0xb0be10: assert w==0x41000005|0x1234<<7; x='spuhi:41000005 pm_%s_ext'%n
        if a==0xb0be14: assert w==0x60800005|0x5680<<7; x='spulo:60800005 pm_%s_ext'%n
        P.append(['%x'%a,'%08x'%o,x])
    C['parts']['pm_'+n]={'files':['build/wf1/r2_server/pm/final/%s.S'%n],'places':P}
    # the same way as the build tool does it: words put into the old image for an address, compared with what the simulator has tested
    im2,ext2,W2,_=mkimg.inplace(k,0xd44000); I=bytearray(mkimg.IMG); struct.pack_into('>I',I,0xb0bbdc-0xb0a100,0x32000600)
    for a,o,x in P:
        a=int(a,16); w=int(x,16) if len(x)==8 else int(x[6:14],16)|((0xd44000>>16) if x[3:5]=='hi' else 0xd44000&0xffff)<<7; assert struct.unpack_from('>I',I,a-0xb0a100)[0]==int(o,16); struct.pack_into('>I',I,a-0xb0a100,w)
    assert bytes(I)==im2 and ext2==ext; print(n,len(ext),'bytes,',len(P),'words')
del C['variants']; json.dump(C,open(D+'part_take.json','w',newline='\n'),indent=1)
for n in ('take','kn'): json.dump(dict(C,parts={'pm_'+n:C['parts']['pm_'+n]},variants={'0':[],'1':['pm_'+n]}),open(D+'o/chk_%s.json'%n,'w',newline='\n'))
