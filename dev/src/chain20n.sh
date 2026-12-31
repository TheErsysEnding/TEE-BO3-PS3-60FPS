#!/bin/sh
# 2026-12-30: the clean version 19 on the console: does it start, are all changed places in memory, then quit
export PYTHONIOENCODING=utf8 BUILD=bo3zm19m; L=../logs/chain20n.txt; :>> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 10; }
sleep 1
step python -u playtest.py hooks
step python -u autorun.py quit
echo "FERTIG $(date +%T)" >> $L
