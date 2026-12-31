#!/bin/sh
# full.sh snap rounds [ENV...]: the job of the complete build (work/final) with the new program, compared with the same job without my part (OFF=1 -> run/out/fref_*)
cd @BO3_SH@/build/wf2/shadow/mesh; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; S=$1; K=$2; shift 2; E=$((K-1)); L=${L:-23,24,25,26,27,28,29,30}
MSYS_NO_PATHCONV=1 wsl -e sh -c "cd @BO3_WSL@/build/wf2/shadow/mesh/run; env BLOB=../work/final/prog.bin@0xd3bb00 OFF=1 KEEP=0 /tmp/shadow/mesh/full @BO3_WSL@/logs/snap/$S/mem.bin out/fref_ $L 1; env BLOB=../work/final/prog.bin@0xd3bb00 KEEP=$E $* timeout 580 /tmp/shadow/mesh/full @BO3_WSL@/logs/snap/$S/mem.bin out/full_ $L $K" </dev/null 2>&1 | sort | uniq -c | cut -c1-330
SNAP=$S python - $E $L <<'PY'
import sys; B=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/mesh'); import cmpmesh as M, cmpcut as K, io, contextlib
o='@BO3@/build/wf2/shadow/mesh/run/out/'; bad=0
for t in B[1].split(','):
    f=io.StringIO()
    with contextlib.redirect_stdout(f): ok=(M if t in ('23','24') else K).compare(o+'fref_%s_0.bin'%t,o+'full_%s_%s.bin'%(t,B[0]),int(t))
    bad+=not ok; print('ok ' if ok else 'BAD',f.getvalue().strip()[:460])
print('ALL RIGHT' if not bad else '%d WRONG'%bad)
PY
