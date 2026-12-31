#!/bin/sh
# tests.sh: the new job under different conditions, every result compared with the job without the part (same input)
cd @BO3_SH@/build/wf2/shadow/world; L=23,24,25,26,27,28; N=${N:-new}
r() { MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/shadow/world/run.sh $N $L "$@" </dev/null | grep -v "^round" | sort | uniq -c | head -5; }
c() { PYTHONIOENCODING=utf8 python - "$@" <<'PY'
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/world'); import cmpcut
N,ro,rn=A[0],int(A[1]),[int(x) for x in A[2].split(',')]; P='@BO3@/build/wf2/shadow/world/run/out/'; bad=0
for r in rn:
    for t in range(23,29):
        import io,contextlib; f=io.StringIO()
        with contextlib.redirect_stdout(f): ok=cmpcut.compare(P+'%s_%d_%d.bin'%('ref',t,ro if ro>=0 else r),P+'%s_%d_%d.bin'%(N,t,r),t)
        o=f.getvalue().strip(); 
        if not ok: bad+=1
        import re; m=re.search(r'triangles (\d+) -> (\d+)',o); v=re.search(r'(\d+) VIOLATIONS',o); print('  round %d list %d: %s %s violations %s'%(r,t,'same up to useless triangles' if ok else 'WRONG '+o[:200],m.group(0) if m else '?',v.group(1) if v else '?'))
print('RESULT:','all right' if not bad else '%d WRONG'%bad)
PY
}
ref() { r "$@" OFF=1; (cd run/out; for f in ${N}_*.bin; do mv -f $f ref_${f#${N}_}; done); }
