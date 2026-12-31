#!/bin/sh
# ln.sh name...: only jobsim.c again (the translated program stays)
cd @BO3_WSL@/build/wf2/attack_order_b/chain/sim || exit 1
for n in "$@"; do gcc -O1 -w -I. -o /tmp/aobc_$n jobsim.c /tmp/aobc_$n.o -lm || exit 1; done
