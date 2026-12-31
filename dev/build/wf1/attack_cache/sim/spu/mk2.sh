#!/bin/sh
# builds nuge2.so (figures program with switchable places)
cd @BO3_WSL@/build/wf1/attack_cache/sim/spu || exit 1
[ ofp.o -nt ofp.c ] || gcc -O1 -w -fPIC -I. -Drun=ofp_run -c -o ofp.o ofp.c || exit 1
[ exp.o -nt exp.c ] || gcc -O1 -w -fPIC -I. -Drun=exp_run -c -o exp.o exp.c || exit 1
gcc -O1 -w -fPIC -I. -c -o drv.o drv.c && gcc -O1 -w -fPIC -I. -c -o spustate.o spustate.c && gcc -O2 -march=x86-64-v3 -fno-strict-aliasing -w -fPIC -DPLUGIN -I@BO3_WSL@/src/ppc -c -o nuge2.o nuge2.c && gcc -shared -o nuge2.so nuge2.o phys.o coll.o ofp.o exp.o drv.o spustate.o -lm && ls -l nuge2.so
