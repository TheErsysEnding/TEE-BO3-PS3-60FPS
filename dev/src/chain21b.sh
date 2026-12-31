#!/bin/sh
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/chain21b.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 10; }
step python -u zkill.py
step python -u crowdbase.py 3
step python -u layout/memq.py 2ca0000
echo "FERTIG $(date +%T)" >> $L
