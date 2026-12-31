#!/bin/sh
export PYTHONIOENCODING=utf8 BUILD=bo3zm20b; L=../logs/chain21f.txt; :> $L
for i in $(seq 1 200); do grep -q "FERTIG\|ABBRUCH" ../logs/chain21e.txt && tail -1 ../logs/chain21e.txt | grep -q "FERTIG\|ABBRUCH" && break; sleep 5; done
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 10; }
step python -u layout/abprof.py b1 4 8 1
step python -u layout/abprof.py b0 4 8 0
echo "FERTIG $(date +%T)" >> $L
