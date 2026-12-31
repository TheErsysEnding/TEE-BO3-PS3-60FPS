#!/bin/sh
# t.sh version snap rounds [ENV...]: runs all lists, compares first with middle and last round
cd @BO3_SH@/build/wf2/attack_world/m; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; N=$1; S=$2; K=$3; shift 3; E=$((K-1)); L=${L:-23,24,25,26,27,28,29,30}; R=${R:-$E}
B=std.bin; [ -f $N.bin ] && B=$N.bin
MSYS_NO_PATHCONV=1 wsl -e sh -c "sed 's#cut.bin@#$B@#' @BO3_WSL@/build/wf2/attack_world/m/run.sh > /tmp/attack_world/m/r_$N.sh; sh /tmp/attack_world/m/r_$N.sh $N $L $K KEEP=0,$R SNAP=$S $*" </dev/null 2>&1 | grep -v "^round 0 " | sort | uniq -c | cut -c1-${W:-420}
SNAP=$S python - $N $R $L <<'PY'
import sys, io, contextlib, re; B=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/attack_world/m'); import cmpmesh as M, cmpcut as K
o='@BO3@/build/wf2/attack_world/m/run/out/'; bad=0
for r in B[1].split(','):
    for t in B[2].split(','):
        f=io.StringIO()
        with contextlib.redirect_stdout(f): ok=(M if t in ('23','24') else K).compare(o+'%s_%s_0.bin'%(B[0],t),o+'%s_%s_%s.bin'%(B[0],t,r),int(t))
        x=f.getvalue().strip(); m=re.search(r'draws .*?(?=; words)',x); print('ok ' if ok else 'BAD','round',r,'list',t,m.group(0)[:260] if m else x[:200] if ok else x[:900]); bad+=not ok
print('ALL RIGHT' if not bad else '%d WRONG'%bad)
PY
