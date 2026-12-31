#!/bin/sh
# 2026-12-30: shorter pixel programs on/off in the full horde at 500/650: time per picture without and with fire, chip time per step, pictures compared
export PYTHONIOENCODING=utf8 BUILD=bo3zm18m; L=../logs/chain20b.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 6; }
step python -u zkill.py
step python -u autorun.py clock 500
step python -u statab.py 10 0 "lang=w32 2c96404 0" "kurz=w32 2c96404 1"
step python -u statab.py 10 1 "lang=w32 2c96404 0" "kurz=w32 2c96404 1"
step python -u crowdgpu.py 2 none,none+,fire,fire+
step python -u fpopic.py fp20 4
echo "FERTIG $(date +%T)" >> $L
