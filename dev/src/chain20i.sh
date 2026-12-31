#!/bin/sh
# 2026-12-30: version 19 (measuring) from a fresh start: does it run, is the SPE code at work, horde at 500/650 and 700/850, new part on/off in the same scene
export PYTHONIOENCODING=utf8 BUILD=bo3zm18m; L=../logs/chain20i.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 8; }
A="an=code dc8404 1,code dc8418 8"; B="aus=code dc8404 0,code dc8418 0"
step python -u autorun.py quit
step python -u up.py "Zombies 19 Leicht"
export BUILD=bo3zm19m
step python -u autorun.py start 0
step python -u gscvar.py dump auto
step python -u remote.py "r32 dc8400 8; r32 2c96100 64; where" 8
step python -u autorun.py clock 500
step python -u pausab.py 3 4 "$B" "$A"
step python -u zkill.py
step python -u crowdbase.py 5
step python -u statab.py 9 1 "$B" "$A"
step python -u autorun.py clock 700
step python -u crowdbase.py 5
step python -u statab.py 9 0 "$B" "$A"
step python -u autorun.py clock 500
echo "FERTIG $(date +%T)" >> $L
