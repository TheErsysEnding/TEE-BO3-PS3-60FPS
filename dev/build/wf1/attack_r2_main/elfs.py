"""elfs.py: the words of my parts in the newest builds; address of the pad list in sys (pst) against the one in pad_info"""
import struct, json, sys
class E:
    def __init__(s,p):
        s.d=open(p,'rb').read(); d=s.d; ph=struct.unpack('>Q',d[32:40])[0]; n=struct.unpack('>H',d[56:58])[0]; s.S=[]
        for i in range(n):
            t,f,o,v,pp,fs,ms,al=struct.unpack('>IIQQQQQQ',d[ph+56*i:ph+56*i+56])
            if t==1 and fs: s.S.append((v,o,fs))
    def w(s,a):
        for v,o,fs in s.S:
            if v<=a<v+fs: return struct.unpack('>I',s.d[o+a-v:o+a-v+4])[0]
        return 0
def tgt(a,w):
    x=w&0x3fffffc; x-=(x&0x2000000)<<1; return (x if w&2 else a+x)&0xffffffff
sx=lambda v: v-0x10000 if v&0x8000 else v
O=E('@BO3@/build/patch/zm_t35s.elf')
PL={'sys':['40f5d8','58ef8c','4c6390','61e53c','5d63a0','58c08c','58c10c','58c9d0','58bff8','4ca23c','4c9f54'],'spin':['282acc','633c88'],'lob':['5102a4'],'occ':['3ee718'],'early':['43eb24','3e94b0','41e8cc','41e9b4','41e9dc','41e9f0'],'wake':['180ec','1917c','19338','1942c'],'map':['59a8a8'],'pbox':['966828'],'np2':['dc8244'],'pdat':['58cb00']}
for n in sys.argv[1:] or ['zm_t36s','zm_talls','zm_tall']:
    B=E('@BO3@/build/patch/%s.elf'%n); J=json.load(open('@BO3@/build/patch/%s.parts.json'%n)); print('==',n,[('%x'%v,'%x'%f) for v,o,f in B.S]); names=J['parts']
    def who(a):
        for k,v in names.items():
            at=int(v['at'],16)
            if at<=a<at+v['size']:
                y=[(int(q,16),s) for s,q in v['sym'].items() if int(q,16)<=a]; m=max(y) if y else (at,'?'); return '%s/%s+%x'%(k,m[1],a-m[0])
        return '%x'%a
    for k,L in PL.items():
        print('  %-5s'%k,'  '.join('%s %s'%(a,'old' if B.w(int(a,16))==O.w(int(a,16)) else who(tgt(int(a,16),B.w(int(a,16)))) if B.w(int(a,16))>>26==18 else '%08x'%B.w(int(a,16))) for a in L))
    p=tgt(0x58c8f4,B.w(0x58c8f4)); r=0
    for a in range(p,p+64,4):
        w=B.w(a)
        if w>>16==0x3fc0: r=(w&0xffff)<<16
        if w>>16==0x3bde: r+=sx(w&0xffff); break
    s=[v['sym']['pst'] for k,v in names.items() if 'pst' in v['sym']]
    for q in s:
        q=int(q,16); hi=lo=None
        for a in range(q,q+40,4):
            w=B.w(a)
            if w>>16==0x3d60: hi=(w&0xffff)<<16
            if hi is not None and w>>16==0x816b: lo=sx(w&0xffff); break
        print('  pad_info keeps its list at %x, pst reads %x'%(r,hi+lo), 'SAME' if r==hi+lo else 'WRONG')
