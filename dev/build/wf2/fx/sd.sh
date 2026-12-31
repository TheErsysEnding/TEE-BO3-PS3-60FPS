#!/bin/sh
# sd.sh job from to : prints a part of a job as three columns
awk -v a=$((16#$2)) -v b=$((16#$3)) '{x=$1; sub(":","",x); v=strtonum("0x" x); if (v>=a && v<b) {n=""; for(i=6;i<=NF;i++) n=n" "$i; print $1 n}}' @BO3_SH@/build/wf2/fx/spj/$1.txt | paste - - - - | expand -t 44 | cut -c1-176
