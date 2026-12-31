"""bugs.py srcfolder: the same program with one deliberate mistake each; the tester has to find every one"""
import sys, os, shutil, subprocess
B='@BO3@/build/wf2/attack_shadow/'; src=sys.argv[1]; only=sys.argv[2:]
BUG={
 'bug_nowait': [("+ ((u32)w - LS_TAB), 16, PUTF); done();", "+ ((u32)w - LS_TAB), 16, PUTF);")],
 'bug_nofence': [("16, PUTF); done();       /* first the list", "16, PUT); done();       /* first the list")],
 'bug_margin0': [("dd = spu_madd(e, KK, spu_splats(1.f / 128));", "dd = spu_splats(-1.f / 64);")],
 'bug_cull': [("away = cull ?", "away = 1 ?")],
 'bug_wind': [("spu_cmpgt(spu_sub(ZERO, e), ar), keep)", "spu_cmpgt(ar, e), keep)")],
 'bug_key': [("MIX(rows[3], 3)", "")],
 'bug_safe': [("#define SAFE 24576", "#define SAFE 0")],
 'bug_w8': [("spu_splats(8.f), wl", "spu_splats(-1e9f), wl")],
 'bug_box': [("e = spu_add(dd, HALF_); i0", "e = spu_add(dd, spu_splats(.45f)); i0")],
}
for n,L in BUG.items():
    if only and n not in only: continue
    d=B+'work/'+n; os.makedirs(d,exist_ok=True)
    for f in ('cut.c','cut.h','start.S','stub.S','cut.ld'): shutil.copyfile(src+'/'+f,d+'/'+f)
    s=open(d+'/cut.c',encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(n,a,s.count(a)); s=s.replace(a,b)
    open(d+'/cut.c','w',encoding='utf8',newline='\n').write(s)
    r=subprocess.run([sys.executable,B+'bench/mk.py',n,d],capture_output=True,text=True,env=dict(os.environ)); 
    if '/tmp/attack_shadow/'+n not in r.stdout: print(n,'not built',r.stdout[-800:],r.stderr[-300:]); continue
    env=['PAR=1','LATE=1','SEED=5']; k='90'
    r=subprocess.run(['wsl','-e','sh','@BO3_WSL@/build/wf2/attack_shadow/bench/t.sh',n,k]+env,stdin=subprocess.DEVNULL,capture_output=True,text=True,env=dict(os.environ,MSYS_NO_PATHCONV='1')); o=r.stdout.strip().split('\n'); print('==',n,'|',next((l for l in o if 'VIOL' in l or 'NOT' in l or 'OVERWR' in l),'-')[:200]); print('    ',o[-1][:330])
