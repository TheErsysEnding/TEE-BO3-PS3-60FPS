#!/bin/sh
# after snap23.sh: physics jobs: how many SPE jobs per step (game: up to 6) and which queue
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/phys23.txt; :> $L
for i in $(seq 1 300); do grep -q "FERTIG\|ABBRUCH" ../logs/snap23.txt && break; sleep 4; done
grep -q ABBRUCH ../logs/snap23.txt && { echo "ABBRUCH bei der Aufnahme" >> $L; exit 1; }
step() { echo "== $(date +%T) $*" | cut -c1-260 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 5; }
v() { echo "code 254a0 38e0000$1,code 254a4 38c0000$1,w32 e13894 $2,w32 e138c4 $2"; }
step python remote.py "r32 e13880 6; r32 e138b0 6; r32 254a0 2; where" 10
step python -u statab.py 10 0 "alt=$(v 6 0)" "n3=$(v 3 0)" "n2=$(v 2 0)" "n1=$(v 1 0)" "vorn=$(v 6 e46850)" "n2v=$(v 2 e46850)"
step python remote.py "$(v 6 0 | tr ',' ';'); where" 10
echo "FERTIG $(date +%T)" >> $L
