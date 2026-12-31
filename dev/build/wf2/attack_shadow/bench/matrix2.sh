#!/bin/sh
# matrix2.sh: the job of the complete build, then the crowded table
D=@BO3_WSL@/build/wf2/attack_shadow/bench
go() { N=$1; P=$2; shift 2; echo "$N $P $*: $(sh $D/t.sh $N $P "$@" 2>&1 | grep 'RESULT\|VIOL\|NOT EQ\|OVERWR\|unknown\|bad transfer\|not yet' | tail -2 | cut -c1-420)"; }
go full 180 PAR=1 LATE=1 SEED=41
go full 180 PAR=1 LATE=1 SEED=42 SNAP=fire
go full 150 PAR=1 LATE=1 SEED=43 SCR=43 LMOVE=43 FAIL=5
go full 150 PAR=1 LATE=1 SEED=44 VIEWS=2 SKIP=40 SNAP=fire
echo done $(date +%H:%M:%S)
