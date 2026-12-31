#!/bin/sh
# first test of the hints (data fetched before it is needed), switched in the same scene
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/chain22b.txt; :> $L
for i in $(seq 1 200); do grep -q "FERTIG\|ABBRUCH" ../logs/chain22a.txt && break; sleep 5; done
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 8; }
grep -q "ABBRUCH" ../logs/chain22a.txt && { echo "ABBRUCH Vorlauf" >> $L; exit 1; }
step python -u layout/hintload.py a
step python -u statab.py 16 0 "alt=words 0" "neu=words 1"
step python -u statab.py 16 1 "alt=words 0" "neu=words 1"
echo "FERTIG $(date +%T)" >> $L
