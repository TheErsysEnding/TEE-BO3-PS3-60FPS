#!/bin/sh
# 2026-12-30: anti-aliasing with TEX instead of TXL (texture without smaller levels, same filter), finer register rules
export PYTHONIOENCODING=utf8 BUILD=bo3zm18m; L=../logs/chain20g.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 5; }
v() { echo "w32 2c96418 $1,w32 2c9641c $2"; }
step python -u pausab.py 2 6 "TXL=$(sed -n 1p ../build/fxaa_cmd.txt)" "TEX=$(sed -n 2p ../build/fxaa_cmd.txt)"
step python -u pausab.py 3 4 "r0=$(v 0 0)" "min8=$(v 8 1)" "min8tex6=$(v 8 61)" "min8tex9=$(v 8 91)" "min10tex9=$(v a 91)" "min12tex9=$(v c 91)" "min9=$(v 9 1)" "min10=$(v a 1)"
echo "FERTIG $(date +%T)" >> $L
