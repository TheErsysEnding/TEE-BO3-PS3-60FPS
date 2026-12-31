#!/bin/sh
# mtests.sh name snap rounds [ENV...]: runs the version and compares the lists of the first and of the last rounds (sun maps: exact check of the common draw; the others: cmpcut)
cd @BO3_SH@/build/wf2/shadow/mesh; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; N=$1; S=$2; K=$3; shift 3; P=$((K/2)); E=$((K-1)); L=${L:-23,24,25,26,27,28,29,30}
MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/shadow/mesh/run.sh $N $L $K KEEP=0,$P,$E SNAP=$S "$@" </dev/null 2>&1 | grep -v "^round 0 " | sort | uniq -c | cut -c1-420
SNAP=$S python - $N $P $E $L <<'PY'
import sys; B=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/mesh'); import cmpmesh as M, cmpcut as K, os
o='@BO3@/build/wf2/shadow/mesh/run/out/'; bad=0
for t in B[3].split(','):
    for r in B[1:3]:
        a,b=o+'%s_%s_0.bin'%(B[0],t),o+'%s_%s_%s.bin'%(B[0],t,r); ok=(M if t in ('23','24') else K).compare(a,b,int(t)); bad+=not ok
print('ALL RIGHT' if not bad else '%d WRONG'%bad)
PY
