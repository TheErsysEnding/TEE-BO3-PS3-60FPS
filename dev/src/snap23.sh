#!/bin/sh
# after prof23.sh: second full memory recording in the middle of constant fire (all new parts switched off)
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/snap23.txt; :> $L
for i in $(seq 1 200); do grep -q "FERTIG\|ABBRUCH" ../logs/prof23.txt && break; sleep 4; done
grep -q ABBRUCH ../logs/prof23.txt && { echo "ABBRUCH im Profil" >> $L; exit 1; }
step() { echo "== $(date +%T) $*" | cut -c1-260 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 5; }
step python remote.py "words 4; words 2; wait 800; where" 12
step python -u ppc/snaptake.py fire fire
echo "FERTIG $(date +%T)" >> $L
