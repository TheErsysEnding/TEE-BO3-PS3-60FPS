"""chkfinal.py [config.json] [hi=..]: the newest recipe of version 20 (only read) with the part 'cut' of attack_shadow in place of the author's, put together with the lead's own tool into work/final/out.elf; checks every changed word and the program,
tests the main program side (cut_pool) in the interpreter on two memory copies: normal pictures, a pool nearly full, the memory given back, the way back after 900 calm pictures, state 9; writes the image of r_draw_depth and the program for the tester"""
import sys, os, json, struct, glob, time; sys.stdout.reconfigure(encoding='utf8', errors='replace'); A=sys.argv[1:]; H='@BO3@/build/wf2/attack_shadow/'; T=H+'work/final/'; os.environ['BUILD']='bo3zm19s'
sys.path[:0]=['@BO3@/src','@BO3@/src/layout','@BO3@/src/patch','@BO3@/src/ppc']; sys.argv=['x',T+'x']; import partlive as PL; assert PL.O==T,PL.O
cfg=next((x for x in A if x.endswith('.json')),None) or max((p for p in glob.glob('@BO3@/build/live/all*.json')),key=os.path.getmtime); C=json.load(open(cfg)); F=json.load(open(H+'part/final/part.json')); out=[k for k,p in C['parts'].items() if any(x[0]=='40f8cc' for x in p['places'])]; C['parts']={k:p for k,p in C['parts'].items() if k not in out}
print('recipe',cfg,len(C['parts']),'parts; without',out,'; + cut of attack_shadow'); C['parts']['cut_cut']=F['parts']['cut']; json.dump(C,open(T+'cfg.json','w',newline='\n'),indent=1); sys.argv=['mk20.py']; import mk20, io, contextlib
o=io.StringIO()
with contextlib.redirect_stdout(o): f,J,n=mk20.make(T+'cfg.json',HI=int(next((x[3:] for x in A if x.startswith('hi=')),'d46280'),16))
print('\n'.join(o.getvalue().strip().split('\n')[-3:])); open(T+'out.elf','wb').write(f); from seg import off; r=lambda a,k=4: f[off(f,a):off(f,a)+k]; q=J['cut_cut']; print(q); sym={k:int(v,16) for k,v in q['sym'].items()}; prog=sym['cut_prog']; head=int(q['work'],16); sw=int(q['switch']['SWITCH'],16)
assert not prog&127 and not head&127 and struct.unpack('>I',r(sw))[0]==1; b=open(H+'part/final/prog.bin','rb').read(); c=r(prog,len(b)); assert c==b[:16]+struct.pack('>4I',head,0,0,0)+b[32:]; print('program at %x, %d bytes, its header %x, switch %x = 1'%(prog,len(b),head,sw))
for a,old,w in F['parts']['cut']['places']:
    x=r(int(a,16)).hex()
    if ' ' in w: t={'cut_pool':sym['cut_pool'],'cut_ref':prog-0x2070}[w.split()[1]]; w='%08x'%(0x48000000|(t-int(a,16))&0x3fffffc|(w[:2]=='bl'))
    assert x==w,(a,x,w)
w=struct.unpack('>I',r(0xbddf90))[0]; assert (w+0xb8be0000)&0xffffffff==prog; print('all',len(F['parts']['cut']['places']),'words right; the job finds the program: %08x + b8be0000 = %x'%(w,prog))
open(T+'depth.img','wb').write(r(0xbc8280,89856)); open(T+'prog.bin','wb').write(c); open(T+'where.txt','w').write('%x %x'%(prog,head))
lim=struct.unpack('>I',r(0x1b7e508))[0] if off(f,0x1b7e508) is not None else None
import ppcrun
def test(snap,END):
    m=ppcrun.Machine(T+'out.elf',snap='@BO3@/logs/snap/'+snap); FD=(0x1997400,0x1a8ac80); assert m.r32(0xe0be58) in FD
    try: m.map(head&~4095,0x1000)
    except Exception: pass
    m.write(head,bytes(128)); print(snap,'end of the pool in this copy %x, set to %x'%(m.r32(0x1b7e508),END)); m.write(0x1b7e508,struct.pack('>I',END)); m.flush(); m.hook(0x417c58,stop=True); n=[0,0]
    def picture(used,want=None):
        fd=FD[n[0]&1]; n[0]+=1; m.write(fd+0xda268,struct.pack('>I',used)); m.flush(); before=m.read(fd+0xda200,256); other=m.read(FD[n[0]&1]+0xda268,4)
        R=m.start(0x40f8cc,(1,2,3,4,5,6,7),regs={'r8':fd,'r5':0xda268,'r30':0}); t=m.go(R,check=False); g=t.regs; assert t.stop in('hook','addr') and g.r[30]==0 and g.r[1]==R.r[1] and g.r[2]==R.r[2] and g.r[13:32]==R.r[13:32] and g.pc==0x417c58 and g.r[8]==fd and g.r[5]==0xda268,(t,hex(g.pc)); n[1]=max(n[1],t.n)
        after=m.read(fd+0xda200,256); assert after[:0x68]==before[:0x68] and after[0x6c:]==before[0x6c:] and m.read(FD[n[0]&1]+0xda268,4)==other; return struct.unpack('>I',after[0x68:0x6c])[0],struct.unpack('>32I',m.read(head,128))
    NEAR=0x40000; G=END-NEAR                                                       # more than this: the pool was too full
    a,h=picture(0x1fc000); assert a==0x80000 and h[:2]==(1,0x80000) and h[7] and not any(h[2:7]+h[8:24]) and h[24]==0 and h[25]==1 and not h[26] and not h[27] and h[28]==max(0x1fc000,h[28]),(hex(a),[hex(x) for x in h])
    a,h=picture(0x1fc000); assert a==0x80000 and h[25]==2
    a,h=picture(G); assert a==0x80000 and h[24]==0 and h[28]==G,(hex(a),h)
    m.write(head+8,struct.pack('>I',3)); m.write(head+16,struct.pack('>I',0x12345)); m.flush()
    a,h=picture(0x1fc000); assert h[2]==3 and h[4]==0x12345 and h[24]==0 and a==0x80000
    S=[]
    for i in range(6): a,h=picture(G+4 if i==0 else 0x100000); S.append((h[1],h[24],a)); assert h[0]==1 and h[28]==G+4
    assert S[:3]==[(0,1,0x80000),(0,2,0x80000),(0,3,0)],[(x,y,hex(z)) for x,y,z in S]
    # the other pool still holds the big number for one more picture, so the counter of calm pictures starts from the beginning there
    print('   after a full pool (START word, word 24, begin of the pool):',[(x,y,hex(z)) for x,y,z in S]); k=0
    calm=G-0x80000-0x30000
    while h[24]: a,h=picture(calm if k%2 else 0x100000); k+=1; assert (a==0 and h[1]==0) or not h[24],(hex(a),h); assert k<4000
    assert a==0x80000 and h[1]==0x80000 and h[2]==0; print('   calm pictures until the lists come back:',k)
    m.write(head+8,struct.pack('>I',3)); m.flush(); a,h=picture(G+0x1000)
    for i in range(5): a,h=picture(calm+4)
    assert h[24]==3 and a==0,h                                          # never calm enough: stays with the game
    for i in range(40): a,h=picture(calm+4); assert h[24]==3 and a==0 and h[1]==0
    for i in range(20): a,h=picture(calm)
    assert 3<h[24]<=3+20 and a==0,h
    m.write(head+96,struct.pack('>I',0)); m.write(head+8,struct.pack('>I',9)); m.flush(); L=[]                             # somebody wrote into the front part
    for i in range(60): a,h=picture(0x100000); L.append((h[1],h[24],a))
    assert L[0][:2]==(0,1) and L[1][:2]==(0,2) and all(x==(0,3,0) for x in L[2:]),L[:6]; print('   state 9: START word, word 24, begin of the pool',[(x,y,hex(z)) for x,y,z in L[:4]],'and so for good')
    m.write(head+96,struct.pack('>I',0)); m.write(head+8,bytes(4)); m.write(head,bytes(4)); m.write(sw,bytes(4)); m.flush(); a,h=picture(0x100000); a,h=picture(0x100000); assert h[0]==0 and h[1]==0x80000 and a==0x80000; m.write(sw,struct.pack('>I',1)); m.flush(); a,h=picture(0x100000); assert h[0]==1
    print('   at most %d instructions per picture'%n[1]); m.close()
for s,e in (('r20',0x379b00),('fire',0x36fa80)): test(s,e)
print('main program side: all right')
