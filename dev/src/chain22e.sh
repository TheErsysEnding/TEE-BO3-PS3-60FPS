#!/bin/sh
# the three finished sound parts in the running game (round 20): awake time per thread, exact mixer time, picture time
export PYTHONIOENCODING=utf8 BUILD=bo3zm19s; L=../logs/chain22e.txt; :> $L
until grep -q "FERTIG\|ABBRUCH" ../logs/chain22d.txt; do sleep 4; done; grep -q FERTIG ../logs/chain22d.txt || { echo "ABBRUCH davor" >> $L; exit 1; }
step() { echo "== $(date +%T) $*" | cut -c1-200 >> $L; "$@" >> $L 2>&1; r=$?; [ $r = 0 ] || { echo "ABBRUCH $r bei: $*" | cut -c1-200 >> $L; exit $r; }; sleep 6; }
OFF="w32 2c96700 0,w32 2c96680 0"
step python -u cmd.py 1 "words 0"
step python -u partlive.py ../build/live/sound.json upload
step python -u cmd.py 2 "words 3; w32 2c96604 3f; wait 500; where"
step python -u awab.py sn 4 5 1 "alt=$OFF" "snd=w32 2c96700 1f,w32 2c96680 0" "mset=w32 2c96700 0,w32 2c96680 180"
step python -u cmd.py 1 "r32 2c96600 32; r32 2c96700 16"
step python -u statab.py 14 1 "alt=$OFF,w32 2c96604 0,w32 2c96600 0" "alle=w32 2c96700 1f,w32 2c96680 180,w32 2c96600 3f"
step python -u statab.py 14 0 "alt=$OFF,w32 2c96604 0,w32 2c96600 0" "alle=w32 2c96700 1f,w32 2c96680 180,w32 2c96600 3f"
echo "FERTIG $(date +%T)" >> $L
