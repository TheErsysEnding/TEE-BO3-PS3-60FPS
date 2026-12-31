#!/bin/sh
# matrix.sh version: the long list of tests, one line per run (background)
N=$1; D=@BO3_WSL@/build/wf2/attack_shadow/bench
go() { P=$1; shift; echo "$N $P $*: $(sh $D/t.sh $N $P "$@" 2>&1 | grep 'RESULT\|VIOL\|NOT EQ\|OVERWR\|unknown\|bad transfer\|not yet' | tail -2 | cut -c1-420)"; }
go 240 PAR=1 LATE=1 SEED=21
go 240 PAR=1 LATE=1 SEED=22 SNAP=fire
go 150 PAR=1 LATE=1 SEED=23 FAIL=3
go 150 PAR=1 LATE=1 SEED=24 FAIL=2 SNAP=fire
go 200 TWICE=1 SEED=25
go 200 PAR=1 LATE=1 SEED=26 VIEWS=2
go 200 PAR=1 LATE=1 SEED=27 VIEWS=2 SKIP=30 SNAP=fire
go 160 PAR=1 LATE=1 SEED=28 SHIFT=1 SHIFTAT=60,75,90,91,92,110
go 200 PAR=1 LATE=1 SEED=29 SWITCH=70,75,90,120 GAPAT=130
go 120 PAR=1 LATE=1 SEED=30 WIPE=80
go 200 PAR=1 LATE=1 SEED=31 LAP=ffeff000
go 200 PAR=1 LATE=1 SEED=32 LAP=5effe
go 200 PAR=1 LATE=1 SEED=33 LAP=fff00001
go 160 PAR=1 LATE=1 SEED=34 SCR=34 LMOVE=34 VIEWS=2 SKIP=40
go 160 PAR=1 LATE=1 SEED=35 SCR=35 LMOVE=35 SNAP=fire FAIL=4
go 140 SEED=36 RECIP=-0.0002
go 140 SEED=37 RECIP=0.0002 SNAP=fire
echo done $(date +%H:%M:%S)
