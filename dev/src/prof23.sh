#!/bin/sh
# after live_start.sh: sampling profile old/new in turns for the scene parts (what each function costs), then all finished parts together against version 19
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/prof23.txt; :> $L
for i in $(seq 1 120); do grep -q "FERTIG\|ABBRUCH" ../logs/live23.txt && break; sleep 4; done
grep -q ABBRUCH ../logs/live23.txt && { echo "ABBRUCH beim Start" >> $L; exit 1; }
step() { echo "== $(date +%T) $*" | cut -c1-260 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 5; }
P=2c98000; A=2c98080; T=2c98100; R=2c98180; C=2c98200; Z=2c98280; B=2c98300
all() { echo "w32 $P $1; w32 $A $2; w32 $T $3; w32 $R $4; w32 $C $5; w32 $Z $6; w32 $B $7"; }
step python remote.py "words 5; wait 1500; where" 12
step python -u layout/abprof.py sc 9 9 0 "$(all 0 0 0 0 0 0 0)" "$(all 1 1 1 1 1 0 0)"
echo "FERTIG $(date +%T)" >> $L
