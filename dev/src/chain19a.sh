#!/bin/sh
# 2026-12-30: version 18 in the running round 20: shorter display code in the horde under fire, one recorded picture with and without fire, then the same horde at 500/650, then quit
export PYTHONIOENCODING=utf8 BUILD=bo3zm18m; L=../logs/chain19a.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-150 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 5; }
step python -u statab.py 14 1 "$(sed -n 1p ../logs/hud_args.txt)" "$(sed -n 2p ../logs/hud_args.txt)"
step python -u snapfire.py hf1 1
step python -u snapfire.py hf0 0
step python -u autorun.py clock 500
step python -u crowdbase.py 4
step python -u crowdgpu.py 1
step python -u autorun.py clock 700
echo "FERTIG $(date +%T)" >> $L
