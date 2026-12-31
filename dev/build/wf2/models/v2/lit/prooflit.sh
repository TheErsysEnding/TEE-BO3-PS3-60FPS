#!/bin/sh
# prooflit.sh : builds the second part (rigid draws of r_draw_lit) and does every check of this PC (about 8 minutes); writes run/prooflit.txt. The first part must have been proved before (proof.sh). Only after "ALL RIGHT" lit/mkpart2.py may be run
cd @BO3_SH@/build/wf2/models/v2/lit || exit 1; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; T=../run/prooflit.txt; rm -f ../run/prooflit_ok
{
MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/models/v2/lit/build.sh </dev/null || exit 1
python recrun.py build || exit 1
for r in frame2 frame3; do mv -f ../spu/${r}_all.patch ../spu/${r}_all.before; python recrun.py $r || exit 1; [ -s ../spu/${r}_all.patch ] || { echo "failed: no new changes for $r"; exit 1; }
 if cmp -s ../spu/${r}_all.patch ../spu/${r}_all.before && grep -q "RESULT: all picture memories are the same" ../spu/sim7_$r.txt; then echo "$r: the same changes as in the last simulator run (sim7_$r.txt)"; else MSYS_NO_PATHCONV=1 wsl -e sh -c "cd @BO3_WSL@/build/wf2/models/v2/sim && ./run.sh ../../../../logs/snap/$r/frame.cmd -patch ../spu/${r}_all.patch > ../spu/sim7_$r.txt 2>&1" </dev/null; fi
 grep -q "RESULT: all picture memories are the same" ../spu/sim7_$r.txt || { echo "PICTURE DIFFERS $r"; exit 1; }; grep "^  1[1-9]" ../spu/sim7_$r.txt | cut -c1-190; done
python litrun.py build || exit 1; BASE=33 python litrun.py build || exit 1
for m in r20 fire; do python litrun.py $m 2 13 sw=0 sw=61 || exit 1; BASE=33 python litrun.py $m 2 13 sw=0 sw=61 || exit 1; done
python swlit.py || exit 1
for m in r20 fire; do POISON=1 python seqlit.py $m 2,2 13,2 2,13 13,13 || exit 1; BASE=33 python seqlit.py $m 2,2 13,2 2,13 || exit 1; done
python ../strict/mk.py || exit 1
MSYS_NO_PATHCONV=1 wsl -e sh -c "cd @BO3_WSL@/build/wf2/models/v2/strict && gcc -O2 -msse4.1 -w -o spe spe.c -lm && CAP=1 sh seq.sh 20 > run/seq.txt 2>&1 && sh full.sh 20 > run/full.txt 2>&1" </dev/null || exit 1
python ../strict/check.py ../strict/run/seq.txt ../strict/run/full.txt || exit 1
echo done
} > $T 2>&1
if tail -1 $T | grep -q done && ! grep -q "Traceback\|other command\|does not run\|failed" $T && ! grep "'wrong': " $T | grep -qv "'wrong': 0" ; then echo ALL RIGHT; touch ../run/prooflit_ok; else echo NOT RIGHT; tail -5 $T; fi
