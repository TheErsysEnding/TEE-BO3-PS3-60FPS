#!/bin/sh
# mk.sh name : name.c (translated job program) + jobsim.c -> /tmp/aobc_name (in WSL)
cd @BO3_WSL@/build/wf2/attack_order_b/chain/sim || exit 1
gcc -${OPT:-O1} -w -I. -c -o /tmp/aobc_$1.o $1.c && gcc -O1 -w -I. -o /tmp/aobc_$1 jobsim.c /tmp/aobc_$1.o -lm && ls -l /tmp/aobc_$1
