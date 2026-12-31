"""mkpart.py live [at=da0000] [work=2c9e900]  -> part/live/part.json  (partlive.py; switch = word work + 128: 1 on, 0 off; variants: 0 nothing, 2 = installed: main program side + stub in the job, 1 = everything)
mkpart.py final                              -> part/final/part.json (addparts.py / rec20gfx.sh: one part, may lie anywhere behind bddf90)
Both take the cut.bin, the changed words and the sources as they are now; build them first with all.sh new rigid lamps"""
import sys, os, json, struct, shutil
A=sys.argv[1:]; sys.argv=['x']; H='@BO3@/build/wf2/shadow/cut/'; sys.path.insert(0,H); import mkimg
def places():
    d,L,size=mkimg.words(None,True,True); old=open('@BO3@/build/spe/r_draw_depth.bin','rb').read(); g=lambda b,a: '%08x'%struct.unpack_from('>I',b,a)[0]
    stub=[['%x'%(0xbc8280+a),g(old,a),g(d,a)] for a in range(0x15d10,0x15d80,4)]; stub[0][2]='b cut_ref'; ways=[['%x'%a,'%08x'%o,'%08x'%n] for a,o,n in L if not 0xbddf90<=a<0xbde000]; assert len(ways)==4 and len(stub)==28 and size==(os.path.getsize(H+'cut.bin')+127&~127)<=0x3300,(len(ways),len(stub),size)
    assert open(H+'cut.bin','rb').read()[16:32]==struct.pack('>4I',0x2c9e900,0,0,0); return stub,ways
def make(kind,at,work):
    P=H+'part/%s/'%kind; shutil.copy(H+'cut.bin',P+'prog.bin'); open(P+'cut.S','w',newline='\n').write(open(H+'part/cut.S',encoding='utf8').read().replace('PROG','"%sprog.bin"'%P)); stub,ways=places(); pool=['40f8cc','7fc8292e','bl cut_pool']; S='build/wf2/shadow/cut/part/%s/cut.S'%kind
    if kind=='live':
        J={'note':'shortened index lists for things that stand still (shadow maps). words 2 = installed but without effect (do it ONCE, before words 1), words 1 = everything; then only the switch: w32 %x 1 / 0. After 24 pictures the memory is free, after 1 to 2 seconds more all lists are made. Counters: r32 %x 25 (word 2 = 3: ready, 9: given up; 8 lists made; 9, 10 triangles before / after; 13, 17, 21 short lists used in the last job of the far, near, lamp maps; 24 = 0). Way back: switch 0, words 2, then words 0'%(work+128,work),
           'at':'%x'%at,'work':'%x'%work,'parts':{'cut':{'files':[S],'defs':{'HEAD':'work+0','SWITCH':'work+128'},'zero':144,'places':[pool]+stub},'ways':{'files':['build/wf2/shadow/cut/part/words.S'],'places':ways}},'variants':{'0':[],'1':['cut','ways'],'2':['cut']}}
    else: J={'note':'shortened index lists for things that stand still (shadow maps), form for the patch: one part, may lie anywhere behind bddf90','at':'%x'%at,'work':'%x'%work,'final':True,'parts':{'cut':{'files':[S],'defs':{'HEAD':'work+0','SWITCH':'work+0'},'zero':128,'final':{'SWITCH':1},'places':[pool]+stub+ways}},'variants':{'0':[],'1':['cut']}}
    json.dump(J,open(P+'part.json','w',newline='\n'),indent=1); print(P+'part.json',len(stub)+len(ways)+1,'places')
o=dict(x.split('=') for x in A if '=' in x); make(A[0],int(o.get('at','da0000'),16),int(o.get('work','2c9e900'),16))
