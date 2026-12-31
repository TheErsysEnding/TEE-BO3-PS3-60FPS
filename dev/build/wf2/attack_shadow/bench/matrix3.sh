#!/bin/sh
# matrix3.sh version: second list of tests (valid ring positions, memory given away and back, moved lamps, wrong list healed)
N=$1; D=@BO3_WSL@/build/wf2/attack_shadow/bench
go() { P=$1; shift; echo "$N $P $*: $(sh $D/t.sh $N $P "$@" 2>&1 | grep 'RESULT\|VIOL\|NOT EQ\|OVERWR\|unknown\|bad transfer\|not yet\|WRITTEN' | tail -2 | cut -c1-560)"; }
go 170 PAR=1 LATE=1 SEED=61 LAP=ffefec00
go 170 PAR=1 LATE=1 SEED=62 LAP=5ec00 SNAP=fire
go 200 PAR=1 LATE=1 SEED=63 GIVE=80,95 SNAP=fire
go 200 PAR=1 LATE=1 SEED=64 GIVE=27,31 VIEWS=2 SKIP=30
for x in 101 102 103 104 105 106 107 108; do go 110 PAR=1 LATE=1 SEED=$x LMOVE=$x SCR=$x; done
for x in 111 112 113 114 115 116; do go 110 PAR=1 LATE=1 SEED=$x LMOVE=$x SNAP=fire; done
echo done $(date +%H:%M:%S)
