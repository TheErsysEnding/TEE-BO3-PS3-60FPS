#!/bin/sh
# dense layout C (plan_tight + calls straight into the copy): start, switch between old and dense code in the same scene
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/chain23a.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 8; }
step python -u autorun.py quit
export BUILD=bo3zm20c
step python -u up.py "Zombies 20 Anordnung C"
step python -u layout/switch.py ../build/bo3zm20c.elf ../build/bo3zm20c.map.json upload
step python -u autorun.py start 0
step python -u autorun.py clock 700
step python -u zkill.py
step python -u statab.py 36 0 "alt=words 0" "neu=words 1"
step python -u statab.py 30 1 "alt=words 0" "neu=words 1"
step python -u statab.py 30 0 "alt=words 0" "neu=words 1"
echo "FERTIG $(date +%T)" >> $L
