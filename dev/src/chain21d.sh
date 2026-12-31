#!/bin/sh
# first dense layout (whole functions): start, switch between old and dense code in the same scene
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/chain21d.txt; :> $L
for i in $(seq 1 60); do grep -q "FERTIG\|ABBRUCH" ../logs/chain21c.txt && break; sleep 5; done
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 10; }
step python -u autorun.py quit
export BUILD=bo3zm20a
step python -u up.py "Zombies 20 Anordnung A"
step python -u layout/switch.py ../build/bo3zm20a.elf ../build/bo3zm20a.map.json upload
step python -u autorun.py start 0
step python -u autorun.py clock 700
step python -u zkill.py
step python -u crowdbase.py 2
step python -u statab.py 16 0 "alt=words 0" "neu=words 1"
step python -u statab.py 16 1 "alt=words 0" "neu=words 1"
echo "FERTIG $(date +%T)" >> $L
