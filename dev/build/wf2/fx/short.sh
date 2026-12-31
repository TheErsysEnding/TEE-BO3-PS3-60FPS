#!/bin/sh
# short.sh build | in.blob out.blob : the shortener of version 19 (machine code of the SPE, translated to C) over the programs of a blob; runs in WSL.  Paths relative to build/wf2/fx
F=@BO3_WSL@/build/wf2/fx; S=@BO3_WSL@/src/spe; W=/tmp/fxspe; mkdir -p $W; cd $F || exit 1
if [ "$1" = build ]; then gcc -O1 -w -I$S -c -o $W/sim.o spe/sim.c && gcc -O1 -w -I$S -o $W/simtest $S/simtest.c $W/sim.o -lm && gcc -O2 -w -o $W/fpotest $S/fpotest.c $S/fpo.c -lm && echo built; exit; fi
cd @BO3_WSL@/build; D=wf2/fx/spe $W/simtest $F/$1 $F/$2 | tail -${T:-6}; [ -n "$CMP" ] && $W/fpotest cmp $F/$1 $F/$2 | tail -14; exit 0
