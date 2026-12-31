#!/bin/sh
# fresh profiles of version 19 in the full crowd (for the layout work): with constant fire and without
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/chain21c.txt; :> $L
for i in $(seq 1 40); do grep -q "FERTIG\|ABBRUCH" ../logs/chain21b.txt && break; sleep 5; done
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 10; }
step python -u mgprof.py k1 40000 800 1
step python -u mgprof.py k0 40000 800 0
echo "FERTIG $(date +%T)" >> $L
