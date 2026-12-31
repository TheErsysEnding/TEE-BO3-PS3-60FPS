#!/bin/sh
# mk.sh name : name.c (translated job program) + jobsim.c -> /tmp/models2_name (in WSL)
cd @BO3_WSL@/build/wf2/models/v2/spu || exit 1
gcc -${OPT:-O1} -w -I. -c -o /tmp/models2_$1.o $1.c && gcc -O1 -w -I. -o /tmp/models2_$1 jobsim.c /tmp/models2_$1.o -lm && ls -l /tmp/models2_$1
