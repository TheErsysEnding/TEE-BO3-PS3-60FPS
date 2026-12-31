#!/bin/sh
# 2026-12-30: version 18 (measuring) with the shorter pixel programs loaded into the running game: start, load switched off, switch on, count
export PYTHONIOENCODING=utf8 BUILD=bo3zm18m; L=../logs/chain20a.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 6; }
step python -u up.py "Zombies 18 Leicht"
step python -u autorun.py start 0
step python -u gscvar.py dump auto
step python -u fpospe.py load
step python -u remote.py "wait 2000; where" 10
step python -u fpospe.py on
step python -u remote.py "wait 3000; where" 10
step python -u fpospe.py stat 3000
step python -u remote.py "wait 1000; where" 10
echo "FERTIG $(date +%T)" >> $L
