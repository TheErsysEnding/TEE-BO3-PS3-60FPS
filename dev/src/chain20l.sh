#!/bin/sh
# 2026-12-30: version 19 at 700/850: do the new parts cost anything where the processor is the limit? Switched in the same match: under constant fire, then the four phases of the benchmark
export PYTHONIOENCODING=utf8 BUILD=bo3zm19m; L=../logs/chain20l.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 6; }
step python -u autorun.py clock 700
step python -u statab.py 9 1 "aus=code dc8404 0,code dc8418 0" "an=code dc8404 1,code dc8418 8" "reg=code dc8404 0,code dc8418 8"
step python -u benchab.py 6 "aus=code dc8404 0,code dc8418 0" "an=code dc8404 1,code dc8418 8"
echo "FERTIG $(date +%T)" >> $L
