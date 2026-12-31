#!/bin/sh
# 2026-12-30: the full comparison original / version 18, one match each: single zombie under fire at 500/650 and 700/850, then round 20 with the full horde at both clocks.
# Version 18 has its horde numbers already (cb18_700.txt, chain19a.txt). At the end the clean version 18 is on the console. Long pauses between the steps on purpose (TEE: do not switch too fast)
export PYTHONIOENCODING=utf8; L=../logs/chain19b.txt; :> $L
step() { echo "== $(date +%T) $*" >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" >> $L; exit $r; }; sleep 10; }
single() { step python -u autorun.py start 0; step python -u gscvar.py dump auto; step python -u onehit.py weapon ar_standard; step python -u autorun.py clock 500; step python -u hitab.py 8 $1_500 none; step python -u autorun.py clock 700; step python -u hitab.py 8 $1_700 none; }
export BUILD=bo3zm18m
step python -u autorun.py quit
single n18
step python -u autorun.py quit
export BUILD=bo3zm0l
step python -u up.py "Zombies 0 Original Leicht"
single n0
step python -u zkill.py
step python -u crowdbase.py 5
step python -u autorun.py clock 500
step python -u crowdbase.py 5
step python -u autorun.py quit
step python -u up.py "Zombies 18 Zum Spielen"
echo "FERTIG $(date +%T)" >> $L
