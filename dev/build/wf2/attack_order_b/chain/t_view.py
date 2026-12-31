"""t_view.py: runs cull_view (part/view.S, built by partlive into part/live/view.bin) in the interpreter of the main processor on both memory copies: what is written, which commands are started, off = nothing.
Then the real function 419910..419990 with the changed word: the caller gets the same result and the same registers."""
import sys, struct, os; sys.path.insert(0,'@BO3@/src/ppc'); import ppcrun
ELF='@BO3@/build/bo3zmt26s.elf'; AT=0xd66000; SW=0x2c9e000; code=open('@BO3@/build/wf2/attack_order_b/part/live/view.bin','rb').read(); BASE=AT; CMD=0xd66110; LIMV=0x379b00
if os.environ.get('FINAL'):                       # the code of the complete test build (part/patchtest.py): switch = constant in front of it, limit 36fb00
    import json; T='@BO3@/build/wf2/attack_order_b/patchtest/'; q=json.load(open(T+'out.parts.json'))['figlists_figlists']; BASE=SW=int(q['at'],16); AT=int(q['sym']['cull_view'],16); CMD=int(q['sym']['command'],16); LIMV=0x36fb00; f=open(T+'out.elf','rb').read(); ph,=struct.unpack_from('>Q',f,32)
    code=[f[o+BASE-v:o+BASE-v+q['size']] for t,_,o,v,_,fs,_,_ in (struct.unpack_from('>2I6Q',f,ph+56*i) for i in range(struct.unpack_from('>H',f,56)[0])) if t==1 and v<=BASE<v+fs][0]; assert struct.unpack_from('>I',code)[0]==2
for name in ('r20','fire'):
    m=ppcrun.Machine(ELF,snap='@BO3@/logs/snap/'+name)
    m.write(BASE,code+bytes(-len(code)%4)); assert m.r32(0x1b7e508)==0x379b00; m.write(0x1b7e508,struct.pack('>I',LIMV)); m.write(0x419978,struct.pack('>I',0x48000001|(AT-0x419978)&0x3fffffc)); m.flush()
    fd=m.r32(0xe0be58); rec=fd+0x85000; pool=m.r32(fd+0xca508); pic=m.r32(fd+0xca60c); h=pool+0x36fb00; J=[]
    def start(q):
        r=q.regs.r; J.append((r[3]&0xffffffff,r[4]&0xffffffff,r[5]&0xffffffff,q.read(r[4]&0xffffffff,0xe0),q.r32(h+4))); return None
    m.hook(0x61e378,py=start,args=3,name='startjob')
    print(name,'fd %x record %x pool %x picture %d'%(fd,rec,pool,pic))
    for n in (0,1,2,3,4,5,0xffffffff):
        J.clear(); m.write(SW,struct.pack('>I',n)); m.write(h,struct.pack('>64I',*[7]*64)); m.flush(); m.regs.r[30]=rec
        # small caller: r30 = record, as inside of 419910
        r=m.call(AT,0,0,0) if False else None
        c=0x40010000
        try: m.map(c,0x1000)
        except Exception: pass
        m.write(c,struct.pack('>12I',0x7c0802a6,0xf8010010,0xf821ff81,0xfbc10070,0x7c7e1b78,0x3d800000|AT>>16,0x618c0000|AT&0xffff,0x7d8903a6,0x4e800421,0xebc10070,0x38210080,0xe8010010)+struct.pack('>2I',0x7c0803a6,0x4e800020)); m.flush()
        r=m.call(c,rec); H=struct.unpack('>64I',m.read(h,256)); cam=m.read(rec+0x80,64)+m.read(rec+0x100,16)
        ok=(H[0]==7 and H[2:32]==(7,)*30 and (H[1]==pic and struct.pack('>20I',*H[32:52])==cam and H[52:]==(7,)*12 if 1<=n<=4 else H==(7,)*64)) and len(J)==(n if 1<=n<=4 else 0) and all(j[0]==0xe0ce20 and j[2]==0 and j[4]==pic for j in J)
        print('  switch %x: %s, %d instructions, result %s, jobs %d, all right: %s'%(n,r.stop,r.n,(r.r3&0xffffffff)==rec,len(J),ok)); assert ok and r.stop=='ret'
        if J: assert struct.unpack('>14I',J[0][3][:56])==(CMD,CMD)+(0,)*9+(1,0x100001,0x0c0a11ed) and not any(J[0][3][56:])
    J.clear(); m.write(SW,struct.pack('>I',2)); m.write(h,struct.pack('>64I',*[7]*64)); q=m.r32(0x1b7e508); m.write(0x1b7e508,struct.pack('>I',q-128)); m.flush(); r=m.call(c,rec); assert not J and struct.unpack('>64I',m.read(h,256))==(7,)*64 and (r.r3&0xffffffff)==rec; m.write(0x1b7e508,struct.pack('>I',q)); m.flush(); print('  unknown figure program (limit %x lowered): nothing happens'%q)
    # another camera of the picture (split screen): nothing
    J.clear(); m.write(SW,struct.pack('>I',2)); m.write(h,struct.pack('>64I',*[7]*64)); m.flush(); r=m.call(c,rec+336); assert not J and struct.unpack('>64I',m.read(h,256))==(7,)*64 and (r.r3&0xffffffff)==rec+336; print('  second camera: nothing happens')
    # whole function with the changed word against the original one
    src=0x40020000; m.map(src,0x4000); m.write(src,m.read(rec,336)+bytes(0x1000)); m.write(SW,struct.pack('>I',2)); m.flush(); out=[]
    for w in (0x63c30000,0x48000001|(AT-0x419978)&0x3fffffc):
        J.clear(); m.reset(); m.write(0x419978,struct.pack('>I',w)); m.write(fd+0xda26c,struct.pack('>I',0)); m.write(fd+0x85000+328,struct.pack('>I',0)); m.flush(); m.hook(0x3e6d18,ret=0x1234,args=1,name='x')
        r=m.call(0x419910,src); ch=[(a,n) for a,n in [(x[0],len(x[1])) if isinstance(x,tuple) else (x,0) for x in m.changed()]] if True else None; out.append((r.stop,r.r3&0xffffffff,r.n,m.read(rec,336),len(J)))
    print('  whole function: ',[(o[0],hex(o[1]),o[2],o[4]) for o in out],'record the same:',out[0][3]==out[1][3]); m.close()
