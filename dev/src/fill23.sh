#!/bin/sh
# after phys23.sh: animation time inside of the waiting time of the physics (part fill), all scene parts on
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/fill23.txt; :> $L
for i in $(seq 1 400); do grep -q "FERTIG\|ABBRUCH" ../logs/phys23.txt && break; sleep 4; done
grep -q ABBRUCH ../logs/phys23.txt && { echo "ABBRUCH beim Physik-Test" >> $L; exit 1; }
step() { echo "== $(date +%T) $*" | cut -c1-260 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 5; }
P=2c98000; A=2c98080; T=2c98100; R=2c98180; C=2c98200; Z=2c98280; B=2c98300; F=2c98840
step python partlive.py ../build/live/fill.json upload
step python remote.py "w32 $P 1; w32 $A 1; w32 $T 1; w32 $R 1; w32 $C 1; w32 $Z 0; w32 $B 0; w32 2c98800 1; w32 $F 0; words 5; words 7; wait 1500; where" 14
step python -u statab.py 14 0 "alt=w32 $F 0" "fill=w32 $F 1"
step python remote.py "r32 2c98840 6; where" 10
step python -u statab.py 14 1 "alt=w32 $F 0" "fill=w32 $F 1"
echo "FERTIG $(date +%T)" >> $L
