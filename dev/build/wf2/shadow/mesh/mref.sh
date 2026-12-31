#!/bin/sh
# mref.sh name snap rounds [ENV...]: like mtests.sh, but the reference is the same round of the same input without the part (OFF=1): for moving windows, moving lights, switch, pause ...  R=rounds to compare, L=lists
cd @BO3_SH@/build/wf2/shadow/mesh; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; N=$1; S=$2; K=$3; shift 3; E=$((K-1)); L=${L:-23,24,25,26,27,28}; R=${R:-$E}; X=$(echo "$*" | sed "s/SWITCH=[0-9,]*//; s/WIPE=[0-9]*//")      # the reference knows no switch
MSYS_NO_PATHCONV=1 wsl -e sh -c "sh @BO3_WSL@/build/wf2/shadow/mesh/run.sh $N $L $K KEEP=$R SNAP=$S $X OFF=1 >/dev/null 2>&1; cd @BO3_WSL@/build/wf2/shadow/mesh/run/out; for f in ${N}_*.bin; do mv -f \$f ref_\${f#${N}_}; done; sh @BO3_WSL@/build/wf2/shadow/mesh/run.sh $N $L $K KEEP=$R SNAP=$S $*" </dev/null 2>&1 | sort | uniq -c | grep "CHECK\|WRITTEN\|EARLY\|OUTSIDE\|stack\|WRONG\|list 24:" | cut -c1-360
SNAP=$S python - $N $R $L <<'PY'
import sys, io, contextlib, re; B=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/mesh'); import cmpmesh as M, cmpcut as K
o='@BO3@/build/wf2/shadow/mesh/run/out/'; bad=0
for r in B[1].split(','):
    for t in B[2].split(','):
        f=io.StringIO()
        with contextlib.redirect_stdout(f): ok=(M if t in ('23','24') else K).compare(o+'ref_%s_%s.bin'%(t,r),o+'%s_%s_%s.bin'%(B[0],t,r),int(t))
        x=f.getvalue().strip(); m=re.search(r'draws .*?(?=; words)',x); print('ok ' if ok else 'BAD','round',r,'list',t,m.group(0)[:200] if m else x[:200] if ok else x[:600]); bad+=not ok
print('ALL RIGHT' if not bad else '%d WRONG'%bad)
PY
