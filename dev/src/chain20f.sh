#!/bin/sh
# 2026-12-30: which register count is best (frozen scenes) and which drawing steps gain
export PYTHONIOENCODING=utf8 BUILD=bo3zm18m; L=../logs/chain20f.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 5; }
v() { echo "w32 2c96418 $1,w32 2c9641c $2"; }
step python -u fpospe.py out
step python -u fpospe.py load
step python -u fpospe.py on
step python -u pausab.py 3 4 "r0=$(v 0 0)" "plus4=$(v 4 0)" "plus8=$(v 8 0)" "plus12=$(v c 0)" "min8=$(v 8 1)" "min12=$(v c 1)" "min16=$(v 10 1)"
step python -u pausgpu.py 0 3 "r0=$(v 0 0)" "plus4=$(v 4 0)" "plus8=$(v 8 0)" "min12=$(v c 1)"
echo "FERTIG $(date +%T)" >> $L
