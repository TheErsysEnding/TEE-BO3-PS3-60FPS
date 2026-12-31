#!/bin/sh
# builds nuge.so out of the translated programs (one compiler at a time, little memory)
cd @BO3_WSL@/build/wf1/r2_waitscene/spu || exit 1
for p in phys coll ofl; do [ $p.o -nt $p.c ] || /usr/bin/env gcc -O1 -w -fPIC -I. -Drun=${p}_run -c -o $p.o $p.c || exit 1; done
gcc -O1 -w -fPIC -I. -c -o spustate.o spustate.c && gcc -O2 -march=x86-64-v3 -fno-strict-aliasing -w -fPIC -DPLUGIN -I@BO3_WSL@/src/ppc -c -o nuge.o nuge.c && gcc -shared -o nuge.so nuge.o phys.o coll.o ofl.o spustate.o -lm && ls -l nuge.so
