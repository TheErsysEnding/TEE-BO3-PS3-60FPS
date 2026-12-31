#!/bin/sh
# all scene parts together with constant fire, and together with the sound parts; then the dense layout C
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/scene22b.txt; :> $L
for i in $(seq 1 60); do grep -q "FERTIG\|ABBRUCH" ../logs/scene22.txt && break; sleep 4; done
step() { echo "== $(date +%T) $*" | cut -c1-260 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 4; }
P=2c98000; A=2c98080; T=2c98100; R=2c98180; C=2c98200; Z=2c98280; B=2c98300
all() { echo "w32 $P $1,w32 $A $2,w32 $T $3,w32 $R $4,w32 $C $5,w32 $Z $6,w32 $B $7"; }
step python -u statab.py 21 1 "alt=$(all 0 0 0 0 0 0 0)" "alle=$(all 1 1 1 1 1 200 1)"
echo "FERTIG $(date +%T)" >> $L
sh chain23a.sh
