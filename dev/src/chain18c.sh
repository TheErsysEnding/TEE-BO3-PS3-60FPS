#!/bin/sh
# 2026-12-30, second try: version 18 several starts and 500/650 with the single zombie, then the original with the single zombie; the clean version 18 stays on the console
# long pauses between the steps on purpose (TEE: do not switch too fast)
export PYTHONIOENCODING=utf8; L=../logs/chain18c.txt; :> $L
step() { echo "== $(date +%T) $*" >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" >> $L; exit $r; }; sleep 14; }
export BUILD=bo3zm18m
step python -u nomatch.py                      # somebody may be playing: then nothing is touched
step python -u autorun.py quit
step python -u up.py "Zombies 18 Leicht"
step python -u startloop.py 3 45
step python -u autorun.py start 0
step python -u gscvar.py dump auto
step python -u onehit.py weapon ar_standard
step python -u hitpair.py 8 v18_500b
step python -u autorun.py quit
export BUILD=bo3zm0l
step python -u up.py "Zombies 0 Original Leicht"
step python -u autorun.py start 0
step python -u gscvar.py dump auto
step python -u onehit.py weapon ar_standard
step python -u hitpair.py 8 orig500
step python -u autorun.py clock 700
step python -u hitpair.py 8 orig700
step python -u autorun.py quit
step python -u up.py "Zombies 18 Zum Spielen"
echo "FERTIG $(date +%T)" >> $L
