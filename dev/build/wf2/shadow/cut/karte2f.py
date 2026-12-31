"""karte2f.py: runs karte2.py's way for the console against stand-ins (no network): 'snap' answers with the four made up copies of karte2t.py, meshes out of frame2"""
import sys, types, struct, re, numpy as np
sys.path.insert(0,'@BO3@/build/wf2/shadow/cut'); R=np.memmap('@BO3@/logs/snap/frame2/frame.cmd',np.uint8,'r'); T_='@BO3@/build/wf2/shadow/cut/run/karte/'; st={'n':0,'dump':b''}; log=[]
def rd(a,n): o=64+8; return bytes(R[o+a-0x30000000:o+a-0x30000000+n])
import os; CASE=os.environ.get('CASE','t33'); MEM={}; os.environ['KARTE']='@BO3@/build/wf2/shadow/cut/run/rehearsal/karte/'; os.makedirs(os.environ['KARTE'],exist_ok=True)      # never into logs/snap/karte: that is the place of the real copies
def put(a,*w):
    for i,v in enumerate(w): MEM[a+4*i]=v
if CASE in ('t33','junk'): put(0x40f8cc,0x4892b635); put(0xd3af00,0x3d2002ca,0x3929b580,0x3c6000d4,0x8063ae80); put(0x2c9b580,1,0x80000,3); put(0xd3ae80,1 if CASE=='t33' else 0x40800083)
if CASE=='t34': put(0x40f8cc,0x4892ba35); put(0xd3b300,0x3d2002ca,0x3929b580,0x3c6000d4,0x8063b280); put(0x2c9b580,1,0x80000,3); put(0xd3b280,1)
if CASE=='live': put(0x40f8cc,0x48000001|0xda0000-0x40f8cc); put(0xda0000,0x3d2002ca,0x3929e900,0x3c6002ca,0x8063e980); put(0x2c9e900,1,0x80000,3); put(0x2c9e980,1)
if CASE=='none': put(0x40f8cc,0x7fc8292e)
if CASE=='other': put(0x40f8cc,0x4892b635); put(0xd3af00,0x7c0802a6,0xf8010010,0xf821ff91,0x7c7f1b78)
def send(f,c,*a):
    log.append(c); assert len(c)<256
    m=re.match(r'r32 (\w+) (\w+)$',c)
    if m: a,n=int(m[1],16),int(m[2],16); return '%08x: '%a+' '.join('%08x'%MEM.get(a+4*i,0xdeadbeef) for i in range(n))+'\ndone 1\n'
    m=re.search(r'snap (.*)',c)
    if m:
        w=[int(x,16) for x in m[1].split()]
        if w[0]==0xc17b0000: st['dump']=open(T_+'copy%d.bin'%st['n'],'rb').read(); st['n']+=1
        else: st['dump']=bytes(R[:64])+b''.join(struct.pack('>2I',w[i],w[i+1])+rd(w[i],w[i+1]) for i in range(0,len(w),2))
        return 'snap ok'
    return 'ok'
class FT:
    def quit(s): log.append('quit')
sys.modules['remote']=types.SimpleNamespace(send=send); sys.modules['ps3']=types.SimpleNamespace(ftp=FT,get=lambda f,p: st['dump'],T='/')
sys.argv=['karte2.py','4']+sys.argv[1:]; import runpy
try: runpy.run_path('@BO3@/build/wf2/shadow/cut/karte2.py',run_name='__main__')
except SystemExit as e: print('exit',e.code)
print('\n'.join(log))
