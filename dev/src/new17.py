"""the parts of version 17, live in the running game (measuring version 16):  new17.py build | load | on|off parts | ab [rounds] [parts]   parts: scan room poll prio0 (prio0 installs prio.S, words 2c98ae0/2c98ae4 switch it on: 1, 32)"""
import sys,struct; sys.path.insert(0,'@BO3@/src')
from abw import *; import ldfile,roomtest,scantest,cload
E=open('@BO3@/build/patch/zm_all6.elf','rb').read(0xe00000); old=lambda a:struct.unpack_from('>I',E,a-0x10000)[0]; br=lambda a,t:0x48000000|(t-a)&0x3fffffc
def make():
    """-> code blocks to load, {part: [(address, old word, new word)]}"""
    B,H=[],{}
    b,s=roomtest.make(); B.append((roomtest.AT,b)); H['room']=[(0x5f4288,old(0x5f4288),br(0x5f4288,s['snd_room']))]
    b,s=scantest.make(100); B.append((scantest.AT,b)); H['scan']=[(a,old(a),bl(a,s[n])) for a,n in ((0x433828,'tex_scan'),(0x433650,'tex_done'),(0x4336b8,'tex_done'))]
    # the measuring build has its own hook at 58c8f4 (the pad list, plugin): poll.S calls that one instead of the import stub
    L=open('@BO3@/build/bo3zm16l.elf','rb').read(0xe00000); live=lambda a:struct.unpack_from('>I',L,a-0x10000)[0]; w=live(0x58c8f4); tgt=(0x58c8f4+(((w&0x3fffffc)^0x2000000)-0x2000000))&0xffffffff
    t='@BO3@/build/leaf/poll.S'; open(t,'w',newline='\n').write(open('@BO3@/src/patch/poll.S',encoding='utf8').read().replace('aa39c94','a%x'%tgt).replace(' .text\n',' .set POLLW,0x2c98b60\n .set POLLT,7980000\n .text\n .globl _start\n_start:\n',1)); b,s=cload.build([t],0xdcea00,(),'poll'); B.append((0xdcea00,b)); H['poll']=[(0x4ace7c,live(0x4ace7c),bl(0x4ace7c,s['np_status'])),(0x58c8f4,w,bl(0x58c8f4,s['pad_info']))]
    # prio.S: installed once with part prio0, then switched with the word 2c98ae0 (1 = new way)
    t='@BO3@/build/leaf/prio.S'; open(t,'w',newline='\n').write(open('@BO3@/src/patch/prio.S',encoding='utf8').read().replace(' .text\n',' .set PRIOSW,0x2c98ae0\n .set NAPW,0x2c98ae4\n .text\n .globl _start\n_start:\n',1)); b,s=cload.build([t],0xdceb80,(),'prio'); B.append((0xdceb80,b)); assert old(0x18528)==bl(0x18528,0xa3bcd4) and old(0x1875c)==0x40820020
    H['prio0']=[(0x1875c,old(0x1875c),bl(0x1875c,s['prio_b'])&~1),(0x18528,old(0x18528),bl(0x18528,s['prio_a'])),(0x19430,old(0x19430),bl(0x19430,s['nap'])&~1)]; return B,H
def words(H,on): return '; '.join('code %x %08x'%(a,n if g in on else o) for g in H for a,o,n in H[g])
if __name__=='__main__':
    c=sys.argv[1]; B,H=make(); print({g:[(hex(a),hex(o)) for a,o,n in v] for g,v in H.items()},[(hex(a),len(b)) for a,b in B])
    if c=='build': sys.exit(0)
    f=ftp()
    if c=='load': print(send(f,words(H,()),20,2).strip()[-40:]); print(ldfile.load(f,[(scantest.W,bytes(64)),(roomtest.WORK,bytes(128)),(0x2c98b60,bytes(160)),(0x2c98ae0,bytes(8))]+B).strip()[-40:])
    if c in('on','off'): print(send(f,words(H,(sys.argv[2].split(',') if len(sys.argv)>2 else [x for x in H if x!='upd']) if c=='on' else ()),20,2).strip()[-40:])
    if c=='ab':
        P=sys.argv[3].split(',') if len(sys.argv)>3 else ['alle']; n=int(sys.argv[2]) if len(sys.argv)>2 else 16
        abw(f,[('Version 16',words(H,()))]+[(p,words(H,[x for x in H if x!='upd'] if p=='alle' else p.split('+'))) for p in P],n)
    f.quit()
