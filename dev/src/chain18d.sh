#!/bin/sh
# 2026-12-30: single zombie with the better aiming (hitab.py, nothing switched): version 18 at both clocks in the running match, then the original in the same way; the clean version 18 stays on the console
# long pauses between the steps on purpose (TEE: do not switch too fast)
export PYTHONIOENCODING=utf8; L=../logs/chain18d.txt; :> $L
step() { echo "== $(date +%T) $*" >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" >> $L; exit $r; }; sleep 12; }
export BUILD=bo3zm18m
step python -u autorun.py clock 700
step python -u hitab.py 8 n18_700 none
step python -u autorun.py clock 500
step python -u hitab.py 8 n18_500 none
step python -u autorun.py quit
export BUILD=bo3zm0l
step python -u up.py "Zombies 0 Original Leicht"
step python -u autorun.py start 0
step python -u gscvar.py dump auto
step python -u onehit.py weapon ar_standard
step python -u hitab.py 8 n0_500 none
step python -u autorun.py clock 700
step python -u hitab.py 8 n0_700 none
step python -u autorun.py quit
step python -u up.py "Zombies 18 Zum Spielen"
echo "FERTIG $(date +%T)" >> $L
