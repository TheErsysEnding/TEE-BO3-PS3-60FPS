#!/bin/sh
# sp.sh : the whole job sprite_geo on the lists of the memory copies: old, new without tables, new with tables
J=@BO3_WSL@/build/wf2/attack_sprite; W=/tmp/atksprite/job; cd $J/job/run
A="16b0890 16b0ab0 16ac790 36cfaf80 b70cf 16b4890"; B="16b0ac0 16b0b60 16ac790 36cfaf80 b70cf 16b4890"; C="16b0890 16b09b0 16ac790 36cfaf80 88f4d 16b4890"
r() { INL="$1" $W/$2 @BO3_WSL@/logs/snap/$3/mem.bin $W/$4.out 0 | tail -1 | cut -c1-200; }
r "$A" spold fire oA; r "$B" spold fire oB; r "$C" spold r20 oC
r "$A" spnew fire nA; r "$B" spnew fire nB; r "$C" spnew r20 nC
for k in A B C; do cmp $W/o$k.out $W/n$k.out && echo "$k: without tables the same bytes"; done
export MEMF=$J/x/mem_${1:-new}_fire.bin
r "$A" spnew fire tA; r "$B" spnew fire tB; r "$C" spnew r20 tC; r "$A" spold fire uA; cmp $W/oA.out $W/uA.out && echo "old job with tables: the same bytes"
cp $W/[ont][ABC].out $J/x/
