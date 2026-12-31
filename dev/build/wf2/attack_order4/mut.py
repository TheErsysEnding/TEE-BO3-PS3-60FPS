"""mut.py [numbers]: deliberate mistakes in my form; every one must be found by t4.py (random pictures on several processors) or t3.py (random words)"""
import os,sys,subprocess,shutil,struct,re; os.environ['OPENBLAS_NUM_THREADS']='1'; H='@BO3@/build/wf2/attack_order4/'; M=H+'run/mut/'; os.makedirs(M+'part',exist_ok=True); os.makedirs(M+'cull',exist_ok=True)
rd=lambda p: open(p,encoding='utf8').read()
def wr(p,t): open(p,'w',encoding='utf8',newline='\n').write(t)
for f in os.listdir(H+'src/part'):
    if f.endswith('.S') or f=='build2.py': wr(M+'part/'+f,rd(H+'src/part/'+f).replace('attack_order4/src/','attack_order4/run/mut/'))
wr(M+'cull/cull.ld',rd(H+'src/cull/cull.ld')); wr(M+'cull/build.sh',rd(H+'src/cull/build.sh').replace('attack_order4/src/','attack_order4/run/mut/')); C0,D0=rd(H+'src/cull/cull.c'),rd(H+'src/part/draw.S'); sys.path.insert(0,M+'part'); import build2
MUT=[('nothing changed',None,None,None),
 ('words of the table without barrier','c','a = PUTB; k < last','a = PUT; k < last'),
 ('words of the table before the lists','c',"    if (ok) { for (a = 0; a < n; a += 16384) dma(out + a, base + IO + a, n - a > 16384 ? 16384 : n - a, 3, PUT); }\n",'    for (k = first; k < last; k++) dma((u8 *)&word[k] + (sf[k].slot & 12), sf[k].slot, 4, 3, PUT);\n    if (ok) { for (a = 0; a < n; a += 16384) dma(out + a, base + IO + a, n - a > 16384 ? 16384 : n - a, 3, 0x22); }\n'),
 ('table is not emptied by the first job','c','dma((void *)ARENA, base0 + TABLE, 16384, 1, PUT); dma((void *)ARENA, base0 + TABLE + 16384, 16384, 1, PUT);',''),
 ('table: the second half is not emptied','c','dma((void *)ARENA, base0 + TABLE + 16384, 16384, 1, PUT);','dma((void *)ARENA, base0 + TABLE + 0x7f80, 128, 1, PUT);'),
 ('matrices not waited for before the note is finished','c','32, 1, PUT); done(~0u);','32, 1, PUT); done(2);'),
 ('one triangle too few in the number','c','list ? n / 3 : 0','list ? n / 3 - 1 : 0'),
 ('list address one entry too far','c','if (s->list) c[5] = base + s->list - (u32)out;','if (s->list) c[5] = base + s->list - (u32)out + 2;'),
 ('location bit missing','d','        ilhu    $8,0x8000\n','        ilhu    $8,0x0000\n'),
 ('first index not set to 0','d','        cdd     $9,0($5)\n        shufb   $8,$6,$8,$9 ','        cwd     $9,0($5)\n        shufb   $8,$6,$8,$9 '),
 ('drawing job does not look at the picture of the finished camera','d','        rotqbyi $22,$20,4\n        ceq     $22,$22,$21\n        and     $7,$7,$22\n','        nop\n        nop\n        nop\n'),
 ('drawing job does not look at the picture of the list','d','        ceq     $22,$20,$21\n        and     $7,$7,$22\n        rotqbyi $22,$20,4\n','        nop\n        nop\n        rotqbyi $22,$20,4\n'),
 ('drawing job does not look at the state (table is just being emptied)','d','        ceqi    $23,$23,0\n        and     $7,$7,$23\n','        nop\n        nop\n'),
 ('camera is not compared','d','first2: ceqi    $30,$30,15\n        and     $7,$7,$30\n','first2: nop\n        nop\n'),
 ('last word of the table is not a return','c','#define NONE (TABLE + 0x7ffc)','#define NONE (LIMIT + 0x7c)'),
 ('the word of a surface is taken for the next one, too','d','2:      stqr    $9,word\n        br      DRAW','2:      brz     $9,DRAW\n        stqr    $9,word\n        br      DRAW'),
 ('material that shows its back sides is not looked at','d','        brz     $12,2f                          /* this material','        nop                                     /* this material'),
 ('matrices not waited for at all','c','done(~0u);','done(2);'),
 ('free note taken although its job is still writing it','c','if (!(h[8 + (i >> 5)] << (i & 31) >> 31)) continue;','')]
def build(k):
    n,w,a,b=MUT[k]; c,d=C0,D0
    if w=='c': assert c.count(a)==(2 if 'at all' in n else 1),(n,c.count(a)); c=c.replace(a,b)
    if w=='d': assert d.count(a)==1,(n,d.count(a)); d=d.replace(a,b)
    same=os.path.exists(M+'cull/cull.bin') and rd(M+'cull/cull.c')==c; wr(M+'cull/cull.c',c); wr(M+'part/draw.S',d)
    if not same:
        r=subprocess.run(['wsl','-e','sh',M.replace('C:/','/mnt/c/')+'cull/build.sh'],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')); assert not r.returncode,r.stdout+r.stderr
    o=sys.stdout; sys.stdout=open(os.devnull,'w')
    try: R=build2.build(0xd66000)
    finally: sys.stdout=o
    import json; L=bytearray(open(H+'bin/lit0.bin','rb').read()); ch=json.load(open(M+'part/out/changes.json'))
    for x,old,w_ in ch['r_draw_lit']: assert struct.unpack_from('>I',L,x)[0]==old; struct.pack_into('>I',L,x,w_)
    struct.pack_into('>I',L,0xb975ac-0xb81e80,0x41001b3c); struct.pack_into('>I',L,0xb975b4-0xb81e80,0x60fd803c); T=M+'%02d'%k; open(T+'lit.bin','wb').write(L); open(T+'cull.bin','wb').write(R['cull']); return T
w_both=lambda k: 'both' in os.environ or 'back sides' in MUT[k][0] or 'next one' in MUT[k][0]
if __name__=='__main__':
    X=[int(x) for x in sys.argv[1:]] or range(len(MUT)); N=int(os.environ.get('N','24'))
    for k in X:
        T=build(k); f=[]
        for scene in (['r20','seed=5'],['fire','cur','seed=6']):
            r=subprocess.run([sys.executable,H+'t4.py',*scene,'v=5','n=%d'%N,*(['both=12'] if w_both(k) else []),'cullbin='+T+'cull.bin','litbin='+T+'lit.bin','tag=m'],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,PYTHONIOENCODING='utf8')); o=[l for l in (r.stdout+r.stderr).split('\n') if l.strip()]; z=[l for l in o if 'DIFFERENT' in l or 'WRONG' in l or 'trial' in l and 'slot' in l or 'Assertion' in l or 'SIMULATOR' in l]; f.append((r.returncode,(z or ['-'])[0][:150]))
        print('%2d %-68s %s'%(k,MUT[k][0],'FOUND' if any(x for x,_ in f) else 'nothing seen'),f,flush=True)
