#!/bin/sh
# proof.sh [quick] : builds the filter and does every check of this PC, one behind the other (about 12 minutes); writes run/proof.txt. Only after "ALL RIGHT" the part files may be made (part/mkpart.py)
cd @BO3_SH@/build/wf2/models/v2 || exit 1; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; T=run/proof.txt; rm -f run/proof_ok
{
DEF="-fsched-pressure" sh mk.sh || exit 1
for r in frame2 frame3; do mv -f spu/$r.patch spu/$r.before; python tfilt.py $r 11 12 16 17 18 19 patch=@BO3@/build/wf2/models/v2/spu/$r.patch | grep -v "left out by" | cut -c1-200; [ -s spu/$r.patch ] || { echo "failed: no new changes for $r"; exit 1; }
 if cmp -s spu/$r.patch spu/$r.before && grep -q "RESULT: all picture memories are the same" spu/sim6_$r.txt; then echo "$r: the same changes as in the last simulator run (sim6_$r.txt)"; else MSYS_NO_PATHCONV=1 wsl -e sh -c "cd @BO3_WSL@/build/wf2/models/v2/sim && ./run.sh ../../../../logs/snap/$r/frame.cmd -patch ../spu/$r.patch > ../spu/sim6_$r.txt 2>&1" </dev/null; fi
 grep -q "RESULT: all picture memories are the same" spu/sim6_$r.txt || { echo "PICTURE DIFFERS $r"; exit 1; }; grep "^  1[126789]" spu/sim6_$r.txt | cut -c1-190; done
python jobrun.py build depth sm bsp || exit 1; BASE=33 python jobrun.py build depth bsp || exit 1
python swtest.py || exit 1
if [ "$1" != quick ]; then for j in "depth 29 30 25" "sm 1 8" "bsp 0 7"; do for m in r20 fire; do python jobrun.py $m $j | cut -c1-420 || exit 1; done; done; for m in r20 fire; do BASE=33 python jobrun.py $m depth 29 30 | cut -c1-420; BASE=33 python jobrun.py $m bsp 0 7 | cut -c1-420; done; python rnd.py 12 $(date +%M%S) | tail -14; fi
echo done
} > $T 2>&1
if tail -1 $T | grep -q done && ! grep -q "Traceback\|other command\|does not run\|failed" $T && ! grep "'wrong': " $T | grep -qv "'wrong': 0" ; then echo ALL RIGHT; touch run/proof_ok; else echo NOT RIGHT; tail -5 $T; fi
