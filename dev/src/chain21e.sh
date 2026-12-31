#!/bin/sh
# second dense layout (hot blocks only): switch between old and dense code in the same scene, then one snapshot of the whole memory for the tests at the PC
export PYTHONIOENCODING=utf8 BUILD=bo3zm20a; L=../logs/chain21e.txt; echo "== neu ab hier" >> $L
true
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 10; }
true
export BUILD=bo3zm20b
true
step python -u layout/switch.py ../build/bo3zm20b.elf ../build/bo3zm20b.map.json upload
step python -u autorun.py start 0
step python -u autorun.py clock 700
step python -u zkill.py
step python -u statab.py 16 0 "alt=words 0" "neu=words 1"
step python -u statab.py 16 1 "alt=words 0" "neu=words 1"
step python -u crowdbase.py 2
step python -u ppc/snaptake.py r20
echo "FERTIG $(date +%T)" >> $L
