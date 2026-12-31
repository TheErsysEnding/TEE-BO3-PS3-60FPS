#!/bin/sh
# 2026-12-30: version 19: usual round 20 benchmark for the README, then the start loop, then the clean version onto the console
export PYTHONIOENCODING=utf8 BUILD=bo3zm19m; L=../logs/chain20k.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 10; }
step python -u autorun.py clock 500
step python -u fpopic.py fp24 2 0,1,1,0
step python -u autorun.py clock 700
step python -u pausab.py 3 4 "aus=code dc8404 0,code dc8418 0" "an=code dc8404 1,code dc8418 8"
step python -u remote.py "code dc8404 1; code dc8418 8; r32 dc8400 8; where" 8
step python -u bench.py v19 2
step python -u autorun.py clock 500
step python -u autorun.py quit
step python -u startloop.py 3 40
step python -u up.py "Zombies 19 Zum Spielen"
echo "FERTIG $(date +%T)" >> $L
