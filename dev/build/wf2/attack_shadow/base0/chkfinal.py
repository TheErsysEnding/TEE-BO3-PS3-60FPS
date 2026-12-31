"""chkfinal.py [config.json] [hi=d46280]: the newest recipe of version 20 (only read) + the part 'cut', put together with the lead's own tool into cut/run/final/out.elf; checks every changed word and the program, tests the main program side in the
interpreter on two memory copies and writes the image of r_draw_depth and the program for the runner (then: SIMDEF=-DHEAD_EA=... mkrun2.py fin run/final/depth.img prog@27000)"""
import sys, os, json, struct, glob; sys.stdout.reconfigure(encoding='utf8', errors='replace'); A=sys.argv[1:]; H='@BO3@/build/wf2/shadow/cut/'; T=H+'run/final/'; os.environ['BUILD']='bo3zm19s'
sys.path[:0]=['@BO3@/src','@BO3@/src/layout','@BO3@/src/patch','@BO3@/src/ppc']; sys.argv=['x',T+'x']; import partlive as PL; assert PL.O==T,PL.O
cfg=next((x for x in A if x.endswith('.json')),None) or max(glob.glob('@BO3@/build/live/all*.json'),key=os.path.getmtime); C=json.load(open(cfg)); F=json.load(open(H+'part/final/part.json')); C['parts']={k:p for k,p in C['parts'].items() if not any(x[0]=='40f8cc' for x in p['places'])}
print('recipe',cfg,len(C['parts']),'parts; + cut'); C['parts']['cut_cut']=F['parts']['cut']; json.dump(C,open(T+'cfg.json','w',newline='\n'),indent=1); sys.argv=['mk20.py']; import mk20, io, contextlib
o=io.StringIO()
with contextlib.redirect_stdout(o): f,J,n=mk20.make(T+'cfg.json',HI=int(next((x[3:] for x in A if x.startswith('hi=')),'d46280'),16))
print('\n'.join(o.getvalue().strip().split('\n')[-3:])); open(T+'out.elf','wb').write(f); from seg import off; r=lambda a,k=4: f[off(f,a):off(f,a)+k]; q=J['cut_cut']; print(q); sym={k:int(v,16) for k,v in q['sym'].items()}; prog=sym['cut_prog']; head=int(q['work'],16); sw=int(q['switch']['SWITCH'],16)
assert not prog&127 and not head&127 and struct.unpack('>I',r(sw))[0]==1; b=open(H+'part/final/prog.bin','rb').read(); c=r(prog,len(b)); assert c==b[:16]+struct.pack('>4I',head,0,0,0)+b[32:]; print('program at %x, %d bytes, its header %x, switch %x = 1'%(prog,len(b),head,sw))
for a,old,w in F['parts']['cut']['places']:
    x=r(int(a,16)).hex()
    if ' ' in w: t={'cut_pool':sym['cut_pool'],'cut_ref':prog-0x2070}[w.split()[1]]; w='%08x'%(0x48000000|(t-int(a,16))&0x3fffffc|(w[:2]=='bl'))
    assert x==w,(a,x,w)
w=struct.unpack('>I',r(0xbddf90))[0]; assert (w+0xb8be0000)&0xffffffff==prog; print('all',len(F['parts']['cut']['places']),'words right; the job finds the program: %08x + b8be0000 = %x'%(w,prog))
g=bytearray(r(0xbc8280,89856)); open(T+'depth.img','wb').write(g)
for a,old,w in F['parts']['cut']['places'][1:]: struct.pack_into('>I',g,int(a,16)-0xbc8280,int(old,16))
open(T+'ref.img','wb').write(g); open(T+'prog.bin','wb').write(c); open(T+'where.txt','w').write('%x %x'%(prog,head))
import ppcrun
for snap in ('r20','fire'):
    m=ppcrun.Machine(T+'out.elf',snap='@BO3@/logs/snap/'+snap); fd=m.r32(0xe0be58)
    try: m.map(head&~4095,0x1000)
    except Exception as e: pass
    m.write(head,bytes(128)); m.flush(); m.hook(0x417c58,stop=True); H0=None; line=[]
    def picture(used):
        m.write(fd+0xda268,struct.pack('>I',used)); m.flush(); before=m.read(fd+0xda200,256); R=m.start(0x40f8cc,(1,2,3,4,5,6,7),regs={'r8':fd,'r5':0xda268,'r30':0}); t=m.go(R,check=False); g=t.regs; assert t.stop in('hook','addr') and g.r[30]==0 and g.r[1]==R.r[1] and g.r[2]==R.r[2] and g.r[13:32]==R.r[13:32] and g.pc==0x417c58,(t,hex(g.pc))
        after=m.read(fd+0xda200,256); assert after[:0x68]==before[:0x68] and after[0x6c:]==before[0x6c:]; return struct.unpack('>I',after[0x68:0x6c])[0],struct.unpack('>32I',m.read(head,128)),t.n
    a,h,k=picture(0x1fc000); assert a==0x80000 and h[:2]==(1,0x80000) and h[7] and not any(h[2:7]+h[8:]),(hex(a),h); t0=h[7]
    a,h,k=picture(0x2f0000); assert a==0x80000 and h[24]==0
    S=[]
    for i in range(8): a,h,_=picture(0x2f0004 if i==0 else 0x100000); S.append((h[1],h[24],a)); assert h[0]==1
    assert S==[(0,i+1,0x80000 if i<4 else 0) for i in range(8)],S; print(snap,'main program side: pool starts at 80000, header (1, 80000, .., time %x), %d instructions; pool nearly full: no lists from this picture on, memory back after 4 more: %s'%(t0,k,S[:6])); m.close()
