#!/bin/sh
# runs on the console one after the other: original with the single zombie, clean version 18 (start test), five starts of the measuring version 18
export PYTHONIOENCODING=utf8; L=../logs/chain18.txt; : > $L
step() { echo "== $(date +%T) $*" >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" >> $L; exit $r; }; sleep 4; }
export BUILD=bo3zm0l
step python -u up.py "Zombies 0 Original Leicht"
step python -u autorun.py start 0
step python -u autorun.py clock 700
step python -u gscvar.py dump auto
step python -u onehit.py weapon ar_standard
step python -u hitpair.py 8 orig700
step python -u autorun.py clock 500
step python -u hitpair.py 8 orig500
step python -u autorun.py quit
export BUILD=bo3zm18m
step python -u up.py "Zombies 18 Zum Spielen"
step python -u playtest.py start
sleep 60
step python -u playtest.py hooks
step python -u autorun.py quit
step python -u up.py "Zombies 18 Leicht"
step python -u autorun.py start 0
step python -u autorun.py clock 500
step python -u gscvar.py dump auto
step python -u onehit.py weapon ar_standard
step python -u hitpair.py 8 v18_500
step python -u autorun.py quit
step python -u startloop.py 4 45
echo "FERTIG $(date +%T)" >> $L
