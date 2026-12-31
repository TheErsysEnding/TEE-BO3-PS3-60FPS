#!/bin/sh
# 2026-12-30: does the console take the program with the third segment (SPE programs moved)?  start, look at the memory, round 20, time per picture
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/chain21a.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 10; }
step python -u up.py "Zombies 19 Abschnitt"
step python -u autorun.py start 0
step python -u layout/memq.py 10000 800000 d20000 dd0000 2c90000 2ca0000 2d00000 30000000 32000000 40000000 d0010000
step python -u autorun.py clock 700
step python -u autorun.py r20
step python -u crowdbase.py 2
echo "FERTIG $(date +%T)" >> $L
