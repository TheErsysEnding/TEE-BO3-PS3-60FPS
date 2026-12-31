cd @BO3_WSL@/build/wf2/attack_cond/run; W=/tmp/ac; O=../out/b
for s in "r20 1b7e510 39d7000c" "fire 1b7ef40 39d4000c"; do set -- $s; M=@BO3_WSL@/logs/snap/$1/mem.bin
for x in Dm Dab; do VIEW=$2 $W/$x $M $O/${x}_$1_$2_29.bin 29 | tail -1; done; for x in Lm Lab; do VIEW=$2 POKE=$3=1 $W/$x $M $O/${x}_$1_$2_2.bin 2 | tail -1; done; cmp $O/Lm_$1_$2_2.bin $O/Lab_$1_$2_2.bin && echo "$1 list 2 with A: the same with and without B"; done
