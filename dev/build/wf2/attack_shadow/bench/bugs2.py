"""bugs2.py [names]: the corrected program (src_fix) with one deliberate mistake each; the tester has to find every one. ok_* = the same conditions without the mistake (must be all right)"""
import sys, os, shutil, subprocess
B='@BO3@/build/wf2/attack_shadow/'; src=B+'src_fix'; only=sys.argv[1:]; PL=['PAR=1','LATE=1']; RING='-DSTART=0x20000 -DSAFE=3000'
SMALL=("sets = sel ? 256 : 512;","sets = sel ? 32 : 64;")
BUG={
 'nowait':  ([("ch((u32)w, tab + (u32)w, 16, PUTF); done();","ch((u32)w, tab + (u32)w, 16, PUTF);")],PL+['SEED=5'],90,''),
 'nofence': ([("ch((u32)w, tab + (u32)w, 16, PUTF); done();","ch((u32)w, tab + (u32)w, 16, PUT); done();")],PL+['SEED=5'],90,''),
 'margin0': ([("dd = spu_madd(e, KK, spu_splats(1.f / 128));","dd = spu_splats(-1.f / 64);")],PL+['SEED=5'],90,''),
 'cull':    ([("away = cull ?","away = 1 ?")],PL+['SEED=5'],90,''),
 'wind':    ([("spu_cmpgt(spu_sub(ZERO, e), ar), keep)","spu_cmpgt(ar, e), keep)")],PL+['SEED=5'],90,''),
 'key':     ([("MIX(rows[3], 3)","")],PL+['SEED=5'],90,''),
 'box':     ([("e = spu_add(dd, HALF_); i0","e = spu_add(dd, spu_splats(.45f)); i0")],PL+['SEED=5'],90,''),
 'w8':      ([("spu_splats(8.f), wl","spu_splats(-1e9f), wl")],PL+['SEED=7','LMOVE=7'],90,''),
 'w8s':     ([("spu_splats(8.f), wl","spu_splats(-1e9f), wl")],PL+['SEED=6','SCR=6','LMOVE=6'],90,''),
 'behind':  ([("spu_cmpgt(ZERO, wh)","spu_cmpgt(ZERO, wl)")],PL+['SEED=7','LMOVE=7'],90,''),
 'behinds': ([("spu_cmpgt(ZERO, wh)","spu_cmpgt(ZERO, wl)")],PL+['SEED=6','SCR=6','LMOVE=6'],90,''),
 'budget2': ([("if (h[27] > SAFE / 2) return 0;","if (h[27] > 3 * SAFE) return 0;")],PL+['SEED=5','VIEWS=2','SKIP=40'],160,RING),
 'limits':  ([("i1 = spu_sel(i1, LIM1, spu_cmpgt(i1, LIM1));","i1 = spu_sel(i1, spu_splats(400), spu_cmpgt(i1, spu_splats(400)));")],PL+['SEED=5'],90,''),
 'marks':   ([("    if (spu_extract(spu_orx(spu_or(spu_xor(mark[0], w), spu_xor(mark[1], w))), 0)) { do { h = getl(); h[2] = 9; } while (!putl()); return; }","    w = w; h = 0;")],PL+['SEED=5','WIPE=60'],110,''),
 'start':   ([("if (h[1] != START || h[2] == 2 || h[2] > 3) return;","if (h[2] == 2 || h[2] > 3) return;")],PL+['SEED=5','GIVE=60,75'],110,''),
 'or':      ([("e = spu_sel(spu_sel(spu_sel(e0, e1, m1), e2, m2), e3, m3);","e = spu_or(spu_or(spu_and(e0, m0), spu_and(e1, m1)), spu_or(spu_and(e2, m2), spu_and(e3, m3)));"),SMALL],PL+['SEED=2','VIEWS=2','SKIP=40'],90,''),
 'ok_ring': ([],PL+['SEED=5','VIEWS=2','SKIP=40'],160,RING),
 'tail':    ([("tail = i + SAFE < R ? l - 0x10000 + i + SAFE : l + i + SAFE - R;","tail = l - 0x10000 + i;")],PL+['SEED=5','VIEWS=2','SKIP=40'],160,RING),
 'budget':  ([("if (h[27] > SAFE / 2) return 0;","")],PL+['SEED=5','VIEWS=2','SKIP=40'],160,RING),
 'count':   ([("h[27] += (l | i) + n - p;","h[27] += 1;")],PL+['SEED=5','VIEWS=2','SKIP=40'],160,RING),
 'early':   ([("        *noff = off + 0x50000000; }\n    *w = ","        *noff = off + 0x50000000; }\n    *w = "),("if (r) ch(LS_OUT, off + nfl * 6 * FULL, 16 * r, PUT);",""),("ch((u32)w, tab + (u32)w, 16, PUTF); done();       /* first","ch((u32)w, tab + (u32)w, 16, PUTF); done(); if (t != KEEP && t) { ch(LS_OUT, (*noff - 0x50000000) + nfl * 6 * FULL, 6 * (t - nfl * FULL) + 15 & ~15, PUT); done(); }      /* first")],PL+['SEED=5','VIEWS=2'],120,''),
}
for n,(L,env,k,DEF) in BUG.items():
    if only and n not in only: continue
    d=B+'work/bug_'+n; os.makedirs(d,exist_ok=True)
    for f in ('cut.c','cut.h','start.S','stub.S','cut.ld'): shutil.copyfile(src+'/'+f,d+'/'+f)
    s=open(d+'/cut.c',encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(n,a,s.count(a)); s=s.replace(a,b)
    open(d+'/cut.c','w',encoding='utf8',newline='\n').write(s)
    r=subprocess.run([sys.executable,B+'bench/mk.py','bug_'+n,d]+(['def='+DEF] if DEF else []),capture_output=True,text=True,env=dict(os.environ))
    if '/tmp/attack_shadow/bug_'+n not in r.stdout: print(n,'not built',r.stdout[-800:],r.stderr[-300:]); continue
    r=subprocess.run(['wsl','-e','sh','@BO3_WSL@/build/wf2/attack_shadow/bench/t.sh','bug_'+n,str(k)]+env,stdin=subprocess.DEVNULL,capture_output=True,text=True,env=dict(os.environ,MSYS_NO_PATHCONV='1')); o=r.stdout.strip().split('\n')
    print('==',n,' '.join(env),DEF,'|',next((l for l in o if 'VIOL' in l or 'NOT' in l or 'OVERWR' in l or 'not yet' in l or 'before' in l),'-')[:170]); print('    ',o[-1][:300]); sys.stdout.flush()
