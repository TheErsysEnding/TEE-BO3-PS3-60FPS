#!/bin/sh
# 2026-12-30: number of registers per program in frozen scenes (chip time only), short programs on
export PYTHONIOENCODING=utf8 BUILD=bo3zm18m; L=../logs/chain20e.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 5; }
step python -u pausab.py 4 5 "r0=w32 2c96404 1,w32 2c96418 0" "r1=w32 2c96404 1,w32 2c96418 1" "r2=w32 2c96404 1,w32 2c96418 2" "r3=w32 2c96404 1,w32 2c96418 3" "r4=w32 2c96404 1,w32 2c96418 4" "lang=w32 2c96418 0,w32 2c96404 0" 
echo "FERTIG $(date +%T)" >> $L
