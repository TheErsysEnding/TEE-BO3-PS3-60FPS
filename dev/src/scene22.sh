#!/bin/sh
# scene parts in the running game: load, words 5 = all places hooked, switches one by one
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/scene22.txt; :> $L
step() { echo "== $(date +%T) $*" | cut -c1-260 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 4; }
P=2c98000; A=2c98080; T=2c98100; R=2c98180; C=2c98200; Z=2c98280; B=2c98300
all() { echo "w32 $P $1,w32 $A $2,w32 $T $3,w32 $R $4,w32 $C $5,w32 $Z $6,w32 $B $7"; }
step python partlive.py ../build/live/scene.json upload
step python remote.py "words 5; wait 1500; where" 12
step python -u statab.py 10 0 "alt=$(all 0 0 0 0 0 0 0)" "post=$(all 1 0 0 0 0 0 0)" "anim=$(all 0 1 0 0 0 0 0)" "texr=$(all 0 0 1 0 0 0 0)" "area=$(all 0 0 0 1 0 0 0)" "alle=$(all 1 1 1 1 1 200 1)"
step python -u statab.py 10 0 "alt=$(all 0 0 0 0 0 0 0)" "copy=$(all 0 0 0 0 1 0 0)" "clr200=$(all 0 0 0 0 0 200 0)" "clr2000=$(all 0 0 0 0 0 2000 0)" "body=$(all 0 0 0 0 0 0 1)" "alle=$(all 1 1 1 1 1 200 1)"
echo "FERTIG $(date +%T)" >> $L
